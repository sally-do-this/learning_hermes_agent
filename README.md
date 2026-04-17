# Hermes Agent 学习项目

> 目标：完全掌握 hermes-agent 核心实现，以及和其他 agent 核心差异；能够自己实现 hermes-agent

## 📚 项目结构

```
learning_hermes_agent/
├── notes/                          # 学习笔记
│   ├── 01_hermes_agent_overview.md     # 核心概述
│   ├── 02_agent_loop_internals.md      # Agent Loop 实现原理
│   ├── 03_tools_and_skills.md          # 工具系统与 Skills
│   ├── 04_memory_and_comparison.md     # 记忆系统与框架对比
│   └── quick_reference.md              # 快速参考卡
│
├── code/                           # 代码示例
│   ├── examples/
│   │   └── simple_agent.py             # 简化版 Hermes 实现
│   └── exercises/
│       └── exercises.py                # 练习题
│
├── practice/                       # 实践计划
│   └── practice_plan.md                # 10周学习计划
│
└── docs/                           # 扩展文档
```

## 🚀 快速开始

### 1. 阅读学习笔记

按顺序阅读 `notes/` 目录下的文档：

```bash
# 1. 核心概述
cat notes/01_hermes_agent_overview.md

# 2. Agent Loop 实现原理
cat notes/02_agent_loop_internals.md

# 3. 工具系统与 Skills
cat notes/03_tools_and_skills.md

# 4. 记忆系统与框架对比
cat notes/04_memory_and_comparison.md
```

### 2. 运行示例代码

```bash
# 运行简化版 Hermes Agent 演示
python code/examples/simple_agent.py
```

### 3. 完成练习

```bash
# 运行练习测试
python code/exercises/exercises.py
```

## 📋 学习计划

详细的 10 周学习计划见 [practice/practice_plan.md](practice/practice_plan.md)

### 阶段概览

| 阶段 | 时间 | 内容 |
|-----|------|------|
| 阶段1 | 第1-2周 | 理论学习：理解架构、核心概念 |
| 阶段2 | 第3-4周 | 代码阅读：深入阅读核心源码 |
| 阶段3 | 第5-6周 | 简化实现：实现简化版 Hermes |
| 阶段4 | 第7-8周 | 完整实现：实现完整功能 |
| 阶段5 | 第9-10周 | 扩展创新：添加自定义功能 |

## 🎯 学习目标

完成本项目后，你将能够：

1. ✅ 理解 Hermes Agent 的核心架构和设计理念
2. ✅ 掌握 Agent Loop、工具系统、记忆系统的实现原理
3. ✅ 理解 Hermes 与 Claude Code、OpenClaw 等框架的核心差异
4. ✅ 能够独立实现一个简化版 Hermes Agent
5. ✅ 能够扩展和定制 Hermes Agent

## 🔑 核心知识点

### Hermes Agent 核心特性

| 特性 | 说明 |
|-----|------|
| 🔄 自我改进循环 | 从经验创建 Skills，使用中持续改进 |
| 🧠 三层记忆系统 | MEMORY.md + USER.md + Session Search |
| 📚 自动 Skill 创建 | 完成复杂任务后自动保存为 Skill |
| 🔌 多平台支持 | 18 个消息平台 (Telegram, Discord, Slack...) |
| 🛠️ 47+ 工具 | 19 个工具集，覆盖终端、浏览器、文件、Web 等 |
| 🎯 Provider 无关 | 支持 OpenAI、Anthropic、OpenRouter 等 200+ 模型 |

### 与其他框架的核心差异

| 特性 | Hermes Agent | Claude Code | OpenClaw |
|-----|-------------|-------------|----------|
| 自我改进 | ✅ 自动创建/改进 Skills | ❌ 无 | ⚠️ 有限 |
| 记忆系统 | 三层 | 单层 | 双层 |
| 多平台 | ✅ 18 个 | ❌ CLI only | ⚠️ 部分 |
| 调度 | ✅ 内置 cron | ❌ 无 | ❌ 无 |

## 📖 参考资料

- [Hermes 官方文档](https://hermes-agent.nousresearch.com/docs/)
- [GitHub 仓库](https://github.com/NousResearch/hermes-agent)
- [中文橙皮书](https://github.com/alchaincyf/hermes-agent-orange-book)
- [Skills Hub](https://agentskills.io)
- [Discord 社区](https://discord.gg/NousResearch)

## 🛠️ 安装 Hermes Agent

```bash
# Linux, macOS, WSL2, Android (Termux)
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash

# 安装后
source ~/.bashrc
hermes              # 开始对话
hermes setup        # 运行设置向导
```

## 📝 学习进度跟踪

- [ ] 阶段1: 理论学习
- [ ] 阶段2: 代码阅读
- [ ] 阶段3: 简化实现
- [ ] 阶段4: 完整实现
- [ ] 阶段5: 扩展创新

---

**开始学习**: 从 [notes/01_hermes_agent_overview.md](notes/01_hermes_agent_overview.md) 开始