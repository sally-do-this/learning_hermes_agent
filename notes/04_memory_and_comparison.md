# 记忆系统与 Agent 框架对比

> 学习目标：深入理解 Hermes 的三层记忆系统，以及与其他 Agent 框架的核心差异

## 一、记忆系统概述

Hermes Agent 拥有**有界、精心策划的记忆**，跨会话持久化。让它记住你的偏好、项目、环境和学到的东西。

### 两个核心文件

| 文件 | 用途 | 字符限制 |
|-----|------|---------|
| **MEMORY.md** | Agent 个人笔记 — 环境事实、约定、学到的东西 | 2,200 字符 (~800 tokens) |
| **USER.md** | 用户档案 — 偏好、沟通风格、期望 | 1,375 字符 (~500 tokens) |

两个文件存储在 `~/.hermes/memories/`，在会话开始时作为冻结快照注入系统提示。

---

## 二、记忆在系统提示中的呈现

每个会话开始时，记忆条目从磁盘加载并渲染到系统提示：

```
══════════════════════════════════════════════
MEMORY (your personal notes) [67% — 1,474/2,200 chars]
══════════════════════════════════════════════
User's project is a Rust web service at ~/code/myapi using Axum + SQLx
§This machine runs Ubuntu 22.04, has Docker and Podman installed
§User prefers concise responses, dislikes verbose explanations
```

### 冻结快照模式

系统提示注入在会话开始时捕获一次，会话中不改变。这是有意为之 — 保持 LLM 的前缀缓存以提升性能。

当 Agent 在会话中添加/删除记忆条目时，变更立即持久化到磁盘，但不会在系统提示中出现直到下个会话开始。

---

## 三、记忆工具操作

Agent 使用 `memory` 工具执行以下操作：

| 操作 | 说明 |
|-----|------|
| **add** | 添加新记忆条目 |
| **replace** | 用更新内容替换现有条目（子串匹配） |
| **remove** | 删除不再相关的条目（子串匹配） |

没有 `read` 操作 — 记忆内容自动在会话开始时注入系统提示。

### 子串匹配

`replace` 和 `remove` 使用短唯一子串匹配：

```python
# 如果记忆包含 "User prefers dark mode in all editors"
memory(action="replace", target="memory",
       old_text="dark mode",
       content="User prefers light mode in VS Code, dark mode in terminal")
```

---

## 四、两个目标详解

### `memory` — Agent 个人笔记

存储 Agent 需要记住的环境、工作流和经验教训：

- 环境事实（OS、工具、项目结构）
- 项目约定和配置
- 工具怪癖和发现的变通方法
- 已完成任务日记条目
- 有效的技能和技术

### `user` — 用户档案

存储用户身份、偏好和沟通风格：

- 姓名、角色、时区
- 沟通偏好（简洁 vs 详细、格式偏好）
- 禁忌和要避免的事
- 工作流习惯
- 技术水平

---

## 五、什么该存 vs 不该存

### ✅ 应该存储的（主动存储）

| 类型 | 示例 |
|-----|------|
| 用户偏好 | "我更喜欢 TypeScript 而非 JavaScript" → `user` |
| 环境事实 | "此服务器运行 Debian 12 和 PostgreSQL 16" → `memory` |
| 纠正 | "Docker 命令不需要 sudo，用户在 docker 组" → `memory` |
| 约定 | "项目使用 tabs，120 字符行宽，Google 风格文档字符串" → `memory` |
| 已完成工作 | "2026-01-15 将数据库从 MySQL 迁移到 PostgreSQL" → `memory` |
| 显式请求 | "记住我的 API key 轮换每月进行" → `memory` |

### ❌ 不应该存储的

| 类型 | 原因 |
|-----|------|
| 琐碎/明显信息 | "用户问关于 Python" — 太模糊 |
| 易重新发现的事实 | "Python 3.12 支持 f-string 嵌套" — 可 web 搜索 |
| 原始数据转储 | 大代码块、日志文件、数据表 — 太大 |
| 会话特定临时信息 | 临时文件路径、一次性调试上下文 |
| 已在上下文文件中的信息 | SOUL.md 和 AGENTS.md 内容 |

---

## 六、容量管理

### 字符限制

| 存储 | 限制 | 典型条目数 |
|-----|------|-----------|
| memory | 2,200 字符 | 8-15 条目 |
| user | 1,375 字符 | 5-10 条目 |

### 满时处理

尝试添加超限条目时返回错误：

```json
{
  "success": false,
  "error": "Memory at 2,100/2,200 chars. Adding this entry (250 chars) would exceed the limit.",
  "current_entries": ["..."],
  "usage": "2,100/2,200"
}
```

Agent 应该：
1. 读取当前条目（错误响应中显示）
2. 识别可删除或合并的条目
3. 使用 `replace` 合并相关条目为更短版本
4. 然后 `add` 新条目

---

## 七、会话搜索

除了 MEMORY.md 和 USER.md，Agent 可使用 `session_search` 工具搜索过去对话：

- 所有 CLI 和消息会话存储在 SQLite (`~/.hermes/state.db`)，带 FTS5 全文搜索
- 搜索查询返回相关过去对话，带 Gemini Flash 摘要
- Agent 可找到几周前讨论的内容

### session_search vs memory

| 特性 | 持久记忆 | 会话搜索 |
|-----|---------|---------|
| **容量** | ~1,300 tokens 总计 | 无限（所有会话） |
| **速度** | 即时（在系统提示中） | 需要搜索 + LLM 摘要 |
| **用例** | 始终可用的关键事实 | "我们上周讨论过 X 吗？" |
| **管理** | Agent 手动策划 | 自动 — 所有会话存储 |
| **Token 成本** | 每会话固定 (~1,300 tokens) | 按需（需要时搜索） |

---

## 八、外部记忆提供者

Hermes 附带 8 个外部记忆提供者插件：

| 提供者 | 特性 |
|--------|------|
| **Honcho** | 知识图谱、用户建模 |
| **OpenViking** | 语义搜索、自动事实提取 |
| **Mem0** | 跨会话记忆管理 |
| **Hindsight** | 对话分析、洞察提取 |
| **Holographic** | 向量嵌入、相似性搜索 |
| **RetainDB** | 结构化记忆存储 |
| **ByteRover** | 分布式记忆 |
| **Supermemory** | 云端记忆同步 |

外部提供者**与**内置记忆并存（永不替换），增加知识图谱、语义搜索、自动事实提取等能力。

```bash
hermes memory setup      # 选择并配置提供者
hermes memory status     # 检查激活状态
```

---

## 九、与其他 Agent 框架对比

### 核心差异总览

| 特性 | Hermes Agent | Claude Code | OpenClaw | AutoGPT |
|-----|-------------|-------------|----------|---------|
| **自我改进** | ✅ 自动创建/改进 Skills | ❌ 无 | ⚠️ 有限 | ❌ 无 |
| **记忆系统** | 三层 (Memory + User + Session) | 单层上下文 | 双层 | 单层 |
| **Skill 进化** | ✅ 从经验自动创建 | ❌ 手动配置 | ⚠️ 手动模板 | ❌ 无 |
| **Provider** | 200+ 模型，无锁定 | Anthropic only | 多 provider | 多 provider |
| **平台支持** | 18 消息平台 | CLI only | CLI + 部分 | CLI only |
| **终端后端** | 6 种 (local/docker/ssh/modal/daytona/singularity) | 本地 | 本地 + Docker | 本地 |
| **工具数量** | 47+ 工具，19 工具集 | ~20 工具 | ~30 工具 | ~10 工具 |
| **MCP 支持** | ✅ 完整 | ✅ 完整 | ⚠️ 有限 | ❌ 无 |
| **调度** | ✅ 内置 cron | ❌ 无 | ❌ 无 | ❌ 无 |
| **子 Agent** | ✅ delegate_task | ❌ 无 | ⚠️ 有限 | ✅ 有 |
| **Profile 隔离** | ✅ 完整 | ❌ 无 | ❌ 无 | ❌ 无 |

---

## 十、设计哲学对比

### Hermes Agent: "与你共同成长"

```
┌─────────────────────────────────────────────────────────┐
│                    Hermes 学习循环                        │
│                                                         │
│   用户请求 ──▶ 执行任务 ──▶ 发现模式 ──▶ 创建 Skill        │
│       ▲                                    │            │
│       │                                    ▼            │
│   改进响应 ◀── 应用 Skill ◀── 加载相关 Skill             │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**核心理念：**
- Agent 主动构建学习系统
- 从经验自动提取可复用知识
- 持续自我改进
- 用户只需提供目标

### Claude Code: "强大的执行者"

```
┌─────────────────────────────────────────────────────────┐
│                   Claude Code 模式                       │
│                                                         │
│   用户请求 ──▶ 理解意图 ──▶ 执行工具 ──▶ 返回结果         │
│                                                         │
│   (每次对话独立，无跨会话学习)                            │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**特点：**
- 强大的代码理解和生成能力
- 深度 IDE 集成
- 但无跨会话记忆或自我改进

### OpenClaw: "可扩展的框架"

```
┌─────────────────────────────────────────────────────────┐
│                   OpenClaw 模式                          │
│                                                         │
│   用户请求 ──▶ 加载 SOUL.md ──▶ 执行工具 ──▶ 返回结果     │
│                                                         │
│   (需要手动配置 persona 和模板)                          │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**特点：**
- 可自定义 persona (SOUL.md)
- 多 provider 支持
- 但 Skills 需要手动创建和维护

---

## 十一、Hermes 独特优势

### 1. 闭环学习系统

```python
# Hermes 自动执行的学习循环
while True:
    task = receive_user_request()
    result = execute_with_tools(task)
    
    if is_complex_task(result) and result.success:
        # 自动创建 Skill
        skill = extract_pattern(task, result)
        skill_manage("create", skill)
    
    if similar_future_task:
        # 自动加载相关 Skill
        relevant_skills = skills_search(task)
        apply_skills(relevant_skills)
```

### 2. 三层记忆架构

```
┌─────────────────────────────────────────────────────────┐
│                   记忆层次结构                            │
│                                                         │
│  Level 1: MEMORY.md (Agent 笔记)                        │
│           - 环境事实、约定、经验教训                      │
│           - 始终在上下文中                               │
│                                                         │
│  Level 2: USER.md (用户档案)                            │
│           - 偏好、沟通风格、期望                          │
│           - 始终在上下文中                               │
│                                                         │
│  Level 3: Session Search (会话搜索)                     │
│           - 所有过去对话                                 │
│           - 按需搜索                                     │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 3. Provider 无关设计

```python
# Hermes 的 provider 解析
def resolve_provider(provider_name, model_name):
    # 支持的 provider 类型
    providers = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "openrouter": OpenRouterProvider,  # 200+ 模型
        "nous-portal": NousPortalProvider,
        "xiaomi-mimo": XiaomiProvider,
        "kimi": KimiProvider,
        "minimax": MiniMaxProvider,
        "huggingface": HuggingFaceProvider,
        "custom": CustomProvider,  # 任意端点
    }
    
    return providers[provider_name](model_name)
```

### 4. 多平台统一

```python
# 一个 Agent，多个入口
entry_points = {
    "cli": HermesCLI,           # 终端 UI
    "gateway": GatewayRunner,   # 消息平台
    "acp": ACPAdapter,          # IDE 集成
    "api": APIServer,           # REST API
    "batch": BatchRunner,       # 批量处理
}

# 所有入口使用同一个 AIAgent 核心
for entry in entry_points.values():
    entry.agent = AIAgent(config)
```

---

## 十二、何时选择 Hermes

### ✅ 适合 Hermes 的场景

- 需要跨会话记忆和学习
- 多平台使用（CLI + Telegram + Discord）
- 复杂工作流需要自动提取为 Skills
- 需要使用多种 LLM provider
- 需要调度自动化任务
- 团队共享 Skills 和配置

### ⚠️ 可能更适合其他框架的场景

- **纯代码任务**：Claude Code 的代码理解更强
- **简单一次性任务**：无需记忆和学习
- **单一 provider**：不需要多 provider 支持
- **快速原型**：OpenClaw 配置更简单

---

## 下一步

- 实践：配置和使用记忆系统
- 实践：观察 Agent 自动创建 Skills
- 对比：在相同任务上对比 Hermes 和 Claude Code
- 深入：理解 Honcho 等外部记忆提供者