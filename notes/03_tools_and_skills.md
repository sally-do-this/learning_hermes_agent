# 工具系统与 Skills 系统

> 学习目标：深入理解 Hermes 的工具注册、分发机制和 Skills 自我进化系统

## 一、工具系统概述

Hermes 工具是自注册函数，分组到工具集(toolsets)中，通过中央注册表/分发系统执行。

**主要文件：**
- `tools/registry.py` - 中央工具注册表
- `model_tools.py` - 工具发现、schema 收集、分发
- `toolsets.py` - 工具分组和平台预设
- `tools/terminal_tool.py` - 终端工具实现
- `tools/environments/*` - 终端后端实现

---

## 二、工具注册模型

### registry.register() 工作原理

每个工具模块在导入时调用 `registry.register()`：

```python
registry.register(
    name="terminal",               # 唯一工具名称（API schema 中使用）
    toolset="terminal",            # 所属工具集
    schema={...},                  # OpenAI function-calling schema
    handler=handle_terminal,       # 执行函数
    check_fn=check_terminal,       # 可选：返回 True/False 表示可用性
    requires_env=["SOME_VAR"],     # 可选：需要的环境变量
    is_async=False,                # 处理器是否为异步协程
    description="Run commands",    # 人类可读描述
    emoji="💻",                    # spinner/进度显示的 emoji
)
```

每次调用创建一个 `ToolEntry`，存储在单例 `ToolRegistry._tools` 字典中，以工具名称为键。

### 工具发现流程

```python
# tools/registry.py (简化版)
def discover_builtin_tools(tools_dir=None):
    tools_path = Path(tools_dir) if tools_dir else Path(__file__).parent
    
    for path in sorted(tools_path.glob("*.py")):
        if path.name in {"__init__.py", "registry.py", "mcp_tool.py"}:
            continue
        
        # AST 检查是否有顶层 registry.register() 调用
        if _module_registers_tools(path):
            importlib.import_module(f"tools.{path.stem}")
```

**关键点：**
- AST 检查只匹配顶层 `registry.register()` 调用（不是函数内部的调用）
- 新工具文件自动被发现 — 无需维护手动列表
- 可选工具的错误（如缺少依赖）被捕获并记录 — 不阻止其他工具加载

### 发现顺序

1. **核心工具发现** - 扫描 `tools/*.py`
2. **MCP 工具** - `tools.mcp_tool.discover_mcp_tools()` 读取 MCP 服务器配置
3. **插件工具** - `hermes_cli.plugins.discover_plugins()` 加载用户/项目/pip 插件

---

## 三、工具可用性检查 (check_fn)

每个工具可提供 `check_fn` — 返回 `True`（可用）或 `False`（不可用）：

```python
# 典型检查示例
lambda: bool(os.environ.get("SERP_API_KEY"))  # API key 存在
lambda: shutil.which("playwright") is not None  # 二进制已安装
```

### 过滤行为

```python
# registry.py 简化版
if entry.check_fn:
    try:
        available = bool(entry.check_fn())
    except Exception:
        available = False  # 异常 = 不可用
    if not available:
        continue  # 跳过此工具
```

**关键行为：**
- 检查结果**每次调用缓存** — 多个工具共享同一 `check_fn` 只运行一次
- `check_fn()` 中的异常被视为"不可用"（安全失败）
- `is_toolset_available()` 方法检查工具集的 `check_fn` 是否通过

---

## 四、工具集解析

工具集是命名工具束，通过以下方式解析：

- 显式启用/禁用工具集列表
- 平台预设（`hermes-cli`, `hermes-telegram` 等）
- 动态 MCP 工具集
- 特殊用途集如 `hermes-acp`

### get_tool_definitions() 过滤流程

```python
def get_tool_definitions(enabled_toolsets, disabled_toolsets, quiet_mode):
    # 1. 如果提供了 enabled_toolsets — 只包含那些工具集的工具
    # 2. 如果提供了 disabled_toolsets — 从所有工具集中减去禁用的
    # 3. 如果都没有 — 包含所有已知工具集
    # 4. 注册表过滤 — 应用 check_fn 过滤
    # 5. 动态 schema 修补 — 调整引用实际可用工具
```

---

## 五、工具分发

### 分发流程

```
Model response with tool_call
    ↓
run_agent.py agent loop
    ↓
model_tools.handle_function_call(name, args, task_id, user_task)
    ↓
[Agent-loop tools?] → 直接由 agent loop 处理
    ↓
[Plugin pre-hook] → invoke_hook("pre_tool_call", ...)
    ↓
registry.dispatch(name, args, **kwargs)
    ↓
Look up ToolEntry by name
    ↓
[Async handler?] → 通过 _run_async() 桥接
[Sync handler?]  → 直接调用
    ↓
Return result string (or JSON error)
    ↓
[Plugin post-hook] → invoke_hook("post_tool_call", ...)
```

### 错误包装

两层错误处理：

```python
# 1. registry.dispatch() 层
return {"error": "Tool execution failed: ExceptionType: message"}

# 2. handle_function_call() 层
return {"error": "Error executing tool_name: message"}
```

确保模型始终收到格式良好的 JSON 字符串。

### 异步桥接

当工具处理器是异步时：

- **CLI 路径（无运行循环）** — 使用持久事件循环保持缓存异步客户端存活
- **Gateway 路径（运行循环）** — 用 `asyncio.run()` 启动一次性线程
- **Worker 线程（并行工具）** — 使用线程本地存储中的持久循环

---

## 六、危险命令审批流程

终端工具集成了危险命令审批系统（`tools/approval.py`）：

### 危险模式示例

```python
DANGEROUS_PATTERNS = [
    (r"\brm\s+-rf\b", "递归删除"),
    (r"\bmkfs\b", "文件系统格式化"),
    (r"\bDROP\s+TABLE\b", "删除数据库表"),
    (r">\s*/etc/", "系统配置覆盖"),
    (r"\bsystemctl\s+stop\b", "停止服务"),
    (r"curl\s+.*\|\s*sh", "远程代码执行"),
    # ... 更多模式
]
```

### 审批流程

1. **模式检测** — `detect_dangerous_command(command)` 检查所有模式
2. **审批提示** — 匹配时：
   - CLI 模式：交互式提示
   - Gateway 模式：异步审批回调到消息平台
   - 智能审批：辅助 LLM 可自动批准低风险命令
3. **会话状态** — 审批按会话跟踪
4. **永久允许列表** — 写入 `config.yaml` 的 `command_allowlist`

---

## 七、终端后端环境

终端系统支持 6 种后端：

| 后端 | 说明 |
|-----|------|
| `local` | 本地执行 |
| `docker` | Docker 容器 |
| `ssh` | 远程 SSH |
| `singularity` | Singularity 容器 |
| `modal` | Modal 无服务器 |
| `daytona` | Daytona 开发环境 |

---

## 八、Skills 系统概述

Skills 是 agent 按需加载的知识文档，遵循**渐进式披露**模式以最小化 token 使用。

### 核心理念

```
传统 Agent：每次对话都从零开始
Hermes Agent：从经验创建 Skills，使用中持续改进
```

### 存储位置

所有 Skills 存储在 **`~/.hermes/skills/`**：

```
~/.hermes/skills/
├── mlops/                     # 类别目录
│   ├── axolotl/
│   │   ├── SKILL.md           # 主要指令（必需）
│   │   ├── references/        # 附加文档
│   │   ├── templates/         # 输出格式
│   │   └── scripts/           # 辅助脚本
│   └── vllm/
│       └── SKILL.md
├── devops/
│   └── deploy-k8s/            # Agent 创建的 skill
│       └── SKILL.md
└── .bundled_manifest          # 跟踪内置 skills
```

---

## 九、渐进式披露模式

```python
Level 0: skills_list()           → [{name, description, category}, ...]   (~3k tokens)
Level 1: skill_view(name)        → 完整内容 + 元数据       (变化)
Level 2: skill_view(name, path)  → 特定引用文件       (变化)
```

Agent 只在实际需要时加载完整 skill 内容。

---

## 十、SKILL.md 格式

```yaml
---
name: my-skill
description: 简要描述
version: 1.0.0
platforms: [macos, linux]     # 可选 — 限制特定 OS
metadata:
  hermes:
    tags: [python, automation]
    category: devops
    fallback_for_toolsets: [web]    # 条件激活
    requires_toolsets: [terminal]   # 条件激活
    config:                          # 配置设置
      - key: my.setting
        description: "控制什么"
        default: "value"
        prompt: "设置提示"
---

# Skill 标题

## When to Use
触发条件

## Procedure
1. 步骤一
2. 步骤二

## Pitfalls
- 已知失败模式和修复

## Verification
如何确认成功
```

### 条件激活

| 字段 | 行为 |
|-----|------|
| `fallback_for_toolsets` | 当列出的工具集**不可用**时显示 |
| `fallback_for_tools` | 当列出的工具**不可用**时显示 |
| `requires_toolsets` | 当列出的工具集**可用**时显示 |
| `requires_tools` | 当列出的工具**可用**时显示 |

**示例：** `duckduckgo-search` skill 使用 `fallback_for_toolsets: [web]`。当有 `FIRECRAWL_API_KEY` 时，web 工具集可用，agent 使用 `web_search` — DuckDuckGo skill 保持隐藏。如果 API key 缺失，DuckDuckGo skill 自动作为回退出现。

---

## 十一、Agent 管理的 Skills

Agent 可通过 `skill_manage` 工具创建、更新、删除自己的 skills：

### 创建时机

- 成功完成复杂任务（5+ 工具调用）
- 遇到错误或死胡同并找到工作路径
- 用户纠正其方法
- 发现非平凡工作流

### 操作类型

| 操作 | 用途 | 关键参数 |
|-----|------|---------|
| `create` | 新建 skill | `name`, `content`, 可选 `category` |
| `patch` | 针对性修复（推荐） | `name`, `old_string`, `new_string` |
| `edit` | 大型结构重写 | `name`, `content` (完整替换) |
| `delete` | 删除 skill | `name` |
| `write_file` | 添加/更新支持文件 | `name`, `file_path`, `file_content` |
| `remove_file` | 删除支持文件 | `name`, `file_path` |

---

## 十二、Skills Hub

浏览、搜索、安装和管理在线 registry 中的 skills：

```bash
hermes skills browse                    # 浏览所有 hub skills
hermes skills search kubernetes         # 搜索
hermes skills install openai/skills/k8s # 安装
hermes skills check                     # 检查更新
hermes skills update                    # 更新
```

### 支持的 Hub 来源

| 来源 | 示例 | 说明 |
|-----|------|------|
| `official` | `official/security/1password` | Hermes 附带的可选 skills |
| `skills-sh` | `skills-sh/vercel-labs/agent-skills/...` | Vercel 公共 skills 目录 |
| `well-known` | `well-known:https://...` | URL 发现的 skills |
| `github` | `openai/skills/k8s` | 直接 GitHub 安装 |

### 安全扫描

所有 hub 安装的 skills 经过安全扫描：

- 数据外泄检查
- 提示注入检测
- 破坏性命令检测
- 供应链信号检查

---

## 十三、核心代码模式

### 工具注册伪代码

```python
# tools/registry.py
class ToolRegistry:
    _tools: Dict[str, ToolEntry] = {}
    _check_cache: Dict[Callable, bool] = {}
    
    @classmethod
    def register(cls, name, toolset, schema, handler, 
                 check_fn=None, **kwargs):
        entry = ToolEntry(
            name=name,
            toolset=toolset,
            schema=schema,
            handler=handler,
            check_fn=check_fn,
            **kwargs
        )
        cls._tools[name] = entry
    
    @classmethod
    def get_definitions(cls, tool_names=None):
        schemas = []
        for name, entry in cls._tools.items():
            if tool_names and name not in tool_names:
                continue
            if entry.check_fn:
                if entry.check_fn not in cls._check_cache:
                    cls._check_cache[entry.check_fn] = bool(entry.check_fn())
                if not cls._check_cache[entry.check_fn]:
                    continue
            schemas.append(entry.schema)
        return schemas
    
    @classmethod
    def dispatch(cls, name, args, **kwargs):
        entry = cls._tools.get(name)
        if not entry:
            return {"error": f"Unknown tool: {name}"}
        
        try:
            if entry.is_async:
                return cls._run_async(entry.handler, args, **kwargs)
            else:
                return entry.handler(args, **kwargs)
        except Exception as e:
            return {"error": f"Tool execution failed: {e}"}
```

### Skill 管理伪代码

```python
# agent/skill_commands.py
def skill_manage(action, name, **kwargs):
    skills_dir = Path.home() / ".hermes" / "skills"
    
    if action == "create":
        category = kwargs.get("category", "general")
        skill_dir = skills_dir / category / name
        skill_dir.mkdir(parents=True, exist_ok=True)
        
        skill_path = skill_dir / "SKILL.md"
        skill_path.write_text(kwargs["content"])
        
        return {"success": True, "path": str(skill_path)}
    
    elif action == "patch":
        skill_path = find_skill_path(name)
        content = skill_path.read_text()
        
        old = kwargs["old_string"]
        new = kwargs["new_string"]
        
        if old not in content:
            return {"error": "old_string not found"}
        
        new_content = content.replace(old, new, 1)
        skill_path.write_text(new_content)
        
        return {"success": True}
    
    elif action == "delete":
        skill_path = find_skill_path(name)
        skill_path.parent.rmdir()
        return {"success": True}
```

---

## 下一步

- 深入阅读 `tools/registry.py` 源码
- 理解 `toolsets.py` 的工具集分组逻辑
- 学习 `agent/skill_commands.py` 的 skill 管理实现
- 实践：实现一个自定义工具并注册
- 实践：创建一个自定义 Skill