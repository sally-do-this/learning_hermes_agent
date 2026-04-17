# Hermes Agent 快速参考卡

## 核心架构

```
Entry Points → AIAgent → Tools/Skills → Response
     ↓            ↓           ↓
  CLI/Gateway  Provider    Registry
```

## 关键文件

| 文件 | 职责 | 行数 |
|-----|------|------|
| `run_agent.py` | Agent 核心循环 | ~10,700 |
| `tools/registry.py` | 工具注册/分发 | ~500 |
| `agent/prompt_builder.py` | 系统提示构建 | ~1,500 |
| `model_tools.py` | 工具 schema/分发 | ~1,000 |
| `hermes_state.py` | 会话持久化 | ~800 |

## 三种 API 模式

| 模式 | 用途 |
|-----|------|
| `chat_completions` | OpenAI 兼容端点 |
| `codex_responses` | OpenAI Responses API |
| `anthropic_messages` | Anthropic 原生 API |

## 记忆系统

| 存储 | 限制 | 用途 |
|-----|------|------|
| MEMORY.md | 2,200 字符 | Agent 笔记 |
| USER.md | 1,375 字符 | 用户档案 |
| Session Search | 无限 | 历史搜索 |

## 工具注册模式

```python
registry.register(
    name="tool_name",
    toolset="category",
    description="描述",
    parameters={...},
    handler=func,
    check_fn=lambda: bool(API_KEY),  # 可选
)
```

## Agent 循环

```
1. 追加用户消息
2. 构建系统提示
3. 检查压缩需求
4. API 调用
5. 工具调用? → 执行 → 循环
6. 返回响应
```

## 消息格式

```python
{"role": "system", "content": "..."}
{"role": "user", "content": "..."}
{"role": "assistant", "content": "...", "tool_calls": [...]}
{"role": "tool", "tool_call_id": "...", "content": "..."}
```

## 常用命令

```bash
hermes              # 启动对话
hermes model        # 选择模型
hermes tools        # 配置工具
hermes gateway      # 消息网关
hermes setup        # 设置向导
hermes doctor       # 诊断问题
```

## Skills 结构

```
~/.hermes/skills/
├── category/
│   └── skill-name/
│       ├── SKILL.md      # 必需
│       ├── references/   # 可选
│       └── scripts/      # 可选
```

## 与其他框架对比

| 特性 | Hermes | Claude Code | OpenClaw |
|-----|--------|-------------|----------|
| 自我改进 | ✅ | ❌ | ⚠️ |
| 三层记忆 | ✅ | ❌ | ⚠️ |
| 多平台 | ✅ 18个 | ❌ | ⚠️ |
| 多 Provider | ✅ 200+ | ❌ | ✅ |
| 调度 | ✅ | ❌ | ❌ |

## 设计原则

1. **Prompt 稳定性** - 不在中途改变系统提示
2. **可观察执行** - 工具调用对用户可见
3. **可中断** - API/工具可被中断
4. **平台无关核心** - 一个 AIAgent 多入口
5. **松耦合** - 可选系统用注册表模式
6. **Profile 隔离** - 每个 profile 独立

## 快速开始

```bash
# 安装
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash

# 启动
hermes

# 配置
hermes setup
```

## 学习路径

1. 概述 → 2. Agent Loop → 3. 工具系统 → 4. 记忆系统 → 5. 实践实现