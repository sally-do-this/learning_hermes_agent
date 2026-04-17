# Hermes Agent 核心概述

> 学习目标：理解 Hermes Agent 的设计理念、核心架构和与其他 Agent 框架的本质差异

## 一、Hermes Agent 是什么？

**Hermes Agent** 是由 [Nous Research](https://nousresearch.com) 开发的开源 AI Agent 框架，GitHub 上拥有 **95.4k stars**。

### 核心定位

> **"The agent that grows with you"** — 与你共同成长的 Agent

与传统 Agent 框架不同，Hermes 的核心理念是 **内置自我改进学习循环**：

```
传统 Agent：用户推动每一步 → 容易放弃
Hermes Agent：AI 主动构建完整学习系统 → 用户只需提供目标
```

### 核心特性一览

| 特性 | 说明 |
|-----|------|
| 🔄 **自我改进循环** | 从经验创建 Skills，使用中持续改进 |
| 🧠 **三层记忆系统** | MEMORY.md + USER.md + Session Search |
| 📚 **自动 Skill 创建** | 完成复杂任务后自动保存为 Skill |
| 🔌 **多平台支持** | Telegram、Discord、Slack、WhatsApp、Signal 等 |
| 🛠️ **47+ 工具** | 19 个工具集，覆盖终端、浏览器、文件、Web 等 |
| 🎯 **Provider 无关** | 支持 OpenAI、Anthropic、OpenRouter 等 200+ 模型 |

---

## 二、系统架构总览

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Entry Points                                  │
│                                                                      │
│  CLI (cli.py)    Gateway (gateway/run.py)    ACP (acp_adapter/)     │
│  Batch Runner    API Server                  Python Library          │
└──────────┬──────────────┬───────────────────────┬───────────────────┘
           │              │                       │
           ▼              ▼                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     AIAgent (run_agent.py)                          │
│                                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐               │
│  │ Prompt       │  │ Provider     │  │ Tool         │               │
│  │ Builder      │  │ Resolution   │  │ Dispatch     │               │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘               │
│         │                 │                 │                       │
│  ┌──────┴───────┐  ┌──────┴───────┐  ┌──────┴───────┐               │
│  │ Compression  │  │ 3 API Modes  │  │ Tool Registry│               │
│  │ & Caching    │  │ chat_compl.  │  │ 47 tools     │               │
│  │              │  │ codex_resp.  │  │ 19 toolsets  │               │
│  │              │  │ anthropic    │  │              │               │
│  └──────────────┘  └──────────────┘  └──────────────┘               │
└─────────────────────────────────────────────────────────────────────┘
           │                                    │
           ▼                                    ▼
┌───────────────────┐              ┌──────────────────────┐
│ Session Storage   │              │ Tool Backends         │
│ (SQLite + FTS5)   │              │ Terminal (6 backends) │
│ hermes_state.py   │              │ Browser (5 backends)  │
│ gateway/session.py│              │ Web (4 backends)      │
└───────────────────┘              │ MCP (dynamic)         │
                                   │ File, Vision, etc.    │
                                   └──────────────────────┘
```

---

## 三、核心目录结构

```
hermes-agent/
├── run_agent.py              # AIAgent — 核心对话循环 (~10,700 行)
├── cli.py                    # HermesCLI — 交互式终端 UI (~10,000 行)
├── model_tools.py            # 工具发现、schema 收集、分发
├── toolsets.py               # 工具分组和平台预设
├── hermes_state.py           # SQLite 会话/状态数据库 (FTS5)
├── hermes_constants.py       # HERMES_HOME, profile-aware 路径
├── batch_runner.py           # 批量轨迹生成
│
├── agent/                    # Agent 内部实现
│   ├── prompt_builder.py     # 系统提示组装
│   ├── context_engine.py     # ContextEngine ABC (可插拔)
│   ├── context_compressor.py # 默认引擎 — 有损摘要
│   ├── prompt_caching.py     # Anthropic 提示缓存
│   ├── auxiliary_client.py   # 辅助 LLM (视觉、摘要)
│   ├── memory_manager.py     # 记忆管理器编排
│   └── trajectory.py         # 轨迹保存辅助
│
├── hermes_cli/               # CLI 子命令和设置
│   ├── main.py               # 入口点 (~6,000 行)
│   ├── config.py             # DEFAULT_CONFIG, 迁移
│   ├── commands.py           # COMMAND_REGISTRY — 斜杠命令定义
│   ├── auth.py               # PROVIDER_REGISTRY, 凭证解析
│   ├── runtime_provider.py   # Provider → api_mode + credentials
│   └── setup.py              # 交互式设置向导 (~3,100 行)
│
├── tools/                    # 工具实现 (每个文件一个工具)
│   ├── registry.py           # 中央工具注册表
│   ├── approval.py           # 危险命令检测
│   ├── terminal_tool.py      # 终端编排
│   ├── file_tools.py         # read_file, write_file, patch, search
│   ├── web_tools.py          # web_search, web_extract
│   ├── browser_tool.py       # 10 个浏览器自动化工具
│   ├── mcp_tool.py           # MCP 客户端 (~2,200 行)
│   └── environments/         # 终端后端 (local, docker, ssh, modal, daytona, singularity)
│
├── gateway/                  # 消息平台网关
│   ├── run.py                # GatewayRunner — 消息分发 (~9,000 行)
│   ├── session.py            # SessionStore — 对话持久化
│   └── platforms/            # 18 个适配器
│
├── skills/                   # 内置 Skills (始终可用)
├── optional-skills/          # 官方可选 Skills
├── plugins/memory/           # 记忆提供者插件
└── tests/                    # Pytest 测试套件 (~3,000+ 测试)
```

---

## 四、核心设计原则

| 原则 | 实践意义 |
|-----|---------|
| **Prompt 稳定性** | 系统提示不会在对话中改变，除非用户显式操作 (`/model`) |
| **可观察执行** | 每个工具调用对用户可见，CLI spinner 和网关进度消息 |
| **可中断** | API 调用和工具执行可被用户输入或信号中断 |
| **平台无关核心** | 一个 AIAgent 类服务 CLI、gateway、ACP、batch、API server |
| **松耦合** | 可选子系统使用注册表模式和 check_fn 门控 |
| **Profile 隔离** | 每个 profile 有独立的 HERMES_HOME、config、memory、sessions |

---

## 五、三种 API 模式

Hermes 支持三种 API 执行模式：

| API 模式 | 用途 | 客户端类型 |
|---------|------|-----------|
| `chat_completions` | OpenAI 兼容端点 (OpenRouter, 大多数 provider) | `openai.OpenAI` |
| `codex_responses` | OpenAI Codex / Responses API | `openai.OpenAI` (Responses 格式) |
| `anthropic_messages` | 原生 Anthropic Messages API | `anthropic.Anthropic` (通过适配器) |

**模式解析顺序：**
1. 显式 `api_mode` 构造参数 (最高优先级)
2. Provider 特定检测 (如 `anthropic` provider → `anthropic_messages`)
3. Base URL 启发式 (如 `api.anthropic.com` → `anthropic_messages`)
4. 默认: `chat_completions`

---

## 六、数据流

### CLI 会话

```
User input 
  → HermesCLI.process_input()  
  → AIAgent.run_conversation()    
  → prompt_builder.build_system_prompt()    
  → runtime_provider.resolve_runtime_provider()    
  → API call (chat_completions / codex_responses / anthropic_messages)    
  → tool_calls? → model_tools.handle_function_call() → loop    
  → final response → display → save to SessionDB
```

### Gateway 消息

```
Platform event 
  → Adapter.on_message() 
  → MessageEvent  
  → GatewayRunner._handle_message()    
  → authorize user    
  → resolve session key    
  → create AIAgent with session history    
  → AIAgent.run_conversation()    
  → deliver response back through adapter
```

---

## 七、快速安装

```bash
# Linux, macOS, WSL2, Android (Termux)
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash

# 安装后
source ~/.bashrc    # 重载 shell
hermes              # 开始对话！
```

### 常用命令

```bash
hermes              # 交互式 CLI — 开始对话
hermes model        # 选择 LLM provider 和模型
hermes tools        # 配置启用的工具
hermes config set   # 设置单个配置值
hermes gateway      # 启动消息网关 (Telegram, Discord 等)
hermes setup        # 运行完整设置向导
hermes doctor       # 诊断问题
```

---

## 八、学习路径建议

按照以下顺序深入理解 Hermes Agent：

1. **本文档** — 建立整体认知
2. **Agent Loop 内部机制** — 理解 AIAgent 如何工作
3. **Prompt 组装** — 系统提示构建过程
4. **Provider 运行时解析** — Provider 选择机制
5. **工具运行时** — 工具注册表、分发、环境
6. **会话存储** — SQLite schema, FTS5, 会话血缘
7. **Gateway 内部机制** — 消息平台网关
8. **实践：自己实现简化版 Hermes**

---

## 参考资料

- 官方文档: https://hermes-agent.nousresearch.com/docs/
- GitHub: https://github.com/NousResearch/hermes-agent
- 中文橙皮书: https://github.com/alchaincyf/hermes-agent-orange-book
- Skills Hub: https://agentskills.io
- Discord: https://discord.gg/NousResearch