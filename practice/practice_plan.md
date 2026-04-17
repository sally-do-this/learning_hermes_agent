# Hermes Agent 学习实践计划

> 目标：完全掌握 hermes-agent 核心实现，能够自己实现 hermes-agent

## 学习阶段概览

```
阶段1: 理论学习 (第1-2周)
  └── 理解架构、核心概念、设计原则

阶段2: 代码阅读 (第3-4周)
  └── 深入阅读核心源码

阶段3: 简化实现 (第5-6周)
  └── 实现简化版 Hermes

阶段4: 完整实现 (第7-8周)
  └── 实现完整功能

阶段5: 扩展创新 (第9-10周)
  └── 添加自定义功能
```

---

## 阶段1: 理论学习 (第1-2周)

### 第1周：基础概念

**学习内容：**
- [ ] 阅读 `01_hermes_agent_overview.md`
- [ ] 理解 Hermes 的设计理念
- [ ] 了解核心架构和数据流
- [ ] 安装并试用 Hermes

**实践任务：**
1. 安装 Hermes Agent
   ```bash
   curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
   ```

2. 完成首次对话
   ```bash
   hermes
   # 尝试对话，观察行为
   ```

3. 探索配置目录
   ```bash
   ls -la ~/.hermes/
   cat ~/.hermes/config.yaml
   ```

**验证标准：**
- [ ] 成功安装并运行 Hermes
- [ ] 完成至少 3 次对话
- [ ] 理解 ~/.hermes 目录结构

### 第2周：核心机制

**学习内容：**
- [ ] 阅读 `02_agent_loop_internals.md`
- [ ] 理解 Agent 循环机制
- [ ] 学习消息格式和交替规则
- [ ] 了解工具执行流程

**实践任务：**
1. 观察工具调用
   ```
   # 在 Hermes 中执行需要工具的任务
   > 请帮我读取 /etc/hosts 文件
   # 观察工具调用过程
   ```

2. 理解迭代预算
   ```
   > 执行一个复杂任务，观察迭代次数
   ```

**验证标准：**
- [ ] 能解释 Agent 循环的每个步骤
- [ ] 理解工具调用的分发机制
- [ ] 知道迭代预算的作用

---

## 阶段2: 代码阅读 (第3-4周)

### 第3周：核心源码

**学习内容：**
- [ ] 克隆 Hermes 源码
- [ ] 阅读 `run_agent.py` 核心逻辑
- [ ] 阅读 `tools/registry.py` 工具注册
- [ ] 阅读 `agent/prompt_builder.py` 提示构建

**实践任务：**
1. 克隆并设置开发环境
   ```bash
   git clone https://github.com/NousResearch/hermes-agent.git
   cd hermes-agent
   uv venv venv --python 3.11
   source venv/bin/activate
   uv pip install -e ".[all,dev]"
   ```

2. 阅读关键函数
   - `AIAgent.run_conversation()`
   - `ToolRegistry.register()`
   - `ToolRegistry.dispatch()`
   - `PromptBuilder.build_system_prompt()`

**验证标准：**
- [ ] 能画出 run_conversation 的流程图
- [ ] 能解释工具注册和发现的完整流程
- [ ] 理解系统提示的组装过程

### 第4周：子系统源码

**学习内容：**
- [ ] 阅读 `tools/` 目录下的工具实现
- [ ] 阅读 `agent/memory_manager.py` 记忆管理
- [ ] 阅读 `gateway/run.py` 网关实现
- [ ] 阅读 `hermes_state.py` 会话存储

**实践任务：**
1. 选择 3 个工具深入阅读
   - `terminal_tool.py`
   - `file_tools.py`
   - `mcp_tool.py`

2. 理解记忆系统
   - 阅读 `MemoryStore` 实现
   - 理解字符限制和容量管理

**验证标准：**
- [ ] 能实现一个简单的自定义工具
- [ ] 理解记忆的存储和注入机制
- [ ] 知道会话如何持久化

---

## 阶段3: 简化实现 (第5-6周)

### 第5周：工具系统实现

**学习内容：**
- [ ] 阅读 `03_tools_and_skills.md`
- [ ] 理解工具注册模型
- [ ] 学习工具可用性检查

**实践任务：**
1. 实现工具注册表
   ```python
   # 参考 code/examples/simple_agent.py
   # 实现 ToolRegistry 类
   ```

2. 实现基础工具
   - terminal 工具
   - read_file 工具
   - write_file 工具

3. 实现工具分发
   ```python
   # 实现 dispatch 函数
   # 添加错误处理
   ```

**验证标准：**
- [ ] ToolRegistry 能正确注册和分发工具
- [ ] check_fn 能正确过滤不可用工具
- [ ] 错误能被正确捕获和返回

### 第6周：Agent 核心实现

**学习内容：**
- [ ] 实现消息历史管理
- [ ] 实现迭代预算控制
- [ ] 实现基础 Agent 循环

**实践任务：**
1. 实现 IterationBudget
   ```python
   @dataclass
   class IterationBudget:
       max_turns: int = 90
       current: int = 0
       # ... 实现方法
   ```

2. 实现 SimpleAgent
   ```python
   class SimpleAgent:
       def run_conversation(self, user_message):
           # 实现核心循环
           pass
   ```

3. 集成记忆系统
   ```python
   # 实现 MemoryStore
   # 集成到 Agent
   ```

**验证标准：**
- [ ] Agent 能管理对话历史
- [ ] 迭代预算能正确控制循环
- [ ] 记忆能正确注入系统提示

---

## 阶段4: 完整实现 (第7-8周)

### 第7周：LLM 集成

**学习内容：**
- [ ] 实现 Provider 解析
- [ ] 实现多 API 模式支持
- [ ] 实现可中断 API 调用

**实践任务：**
1. 实现 Provider 系统
   ```python
   class Provider:
       def resolve(self, provider_name, model_name):
           # 返回 API 配置
           pass
   ```

2. 实现 API 调用
   ```python
   def api_call_with_interrupt(self, messages, tools):
       # 在后台线程执行
       # 支持中断
       pass
   ```

3. 实现工具调用解析
   ```python
   def parse_tool_calls(self, response):
       # 解析 LLM 返回的工具调用
       pass
   ```

**验证标准：**
- [ ] 能调用 OpenAI API 并获取响应
- [ ] 能正确解析工具调用
- [ ] 支持中断 API 调用

### 第8周：完整功能

**学习内容：**
- [ ] 实现上下文压缩
- [ ] 实现会话持久化
- [ ] 实现 Skills 系统

**实践任务：**
1. 实现会话存储
   ```python
   class SessionStore:
       def save(self, session_id, messages):
           pass
       def load(self, session_id):
           pass
   ```

2. 实现基础 Skills
   ```python
   class SkillManager:
       def create(self, name, content):
           pass
       def load(self, name):
           pass
   ```

3. 实现完整 Agent
   ```python
   class HermesAgent:
       # 整合所有组件
       pass
   ```

**验证标准：**
- [ ] 会话能正确保存和恢复
- [ ] Skills 能创建和加载
- [ ] 完整 Agent 能运行复杂任务

---

## 阶段5: 扩展创新 (第9-10周)

### 第9周：高级功能

**学习内容：**
- [ ] 实现多平台支持
- [ ] 实现子 Agent 委派
- [ ] 实现调度系统

**实践任务：**
1. 实现消息网关
   ```python
   class Gateway:
       def handle_message(self, platform, message):
           pass
   ```

2. 实现子 Agent
   ```python
   def delegate_task(self, task, subagent_config):
       # 创建隔离的子 Agent
       pass
   ```

### 第10周：项目实战

**实践任务：**
1. 使用自己实现的 Agent 完成实际任务
   - 代码重构
   - 文档生成
   - 项目初始化

2. 添加自定义功能
   - 自定义工具
   - 自定义 Skill
   - 自定义 Provider

**验证标准：**
- [ ] 能完成实际开发任务
- [ ] 自定义功能正常工作
- [ ] 整体系统稳定可靠

---

## 学习资源

### 必读文档
- [Hermes 官方文档](https://hermes-agent.nousresearch.com/docs/)
- [中文橙皮书](https://github.com/alchaincyf/hermes-agent-orange-book)
- [Architecture 文档](https://hermes-agent.nousresearch.com/docs/developer-guide/architecture)

### 源码重点文件
| 文件 | 行数 | 优先级 |
|-----|------|--------|
| `run_agent.py` | ~10,700 | ⭐⭐⭐ |
| `tools/registry.py` | ~500 | ⭐⭐⭐ |
| `agent/prompt_builder.py` | ~1,500 | ⭐⭐ |
| `model_tools.py` | ~1,000 | ⭐⭐ |
| `hermes_state.py` | ~800 | ⭐ |

### 练习代码
- `code/examples/simple_agent.py` - 简化版实现
- `code/exercises/` - 练习题

---

## 进度跟踪

| 阶段 | 开始日期 | 完成日期 | 状态 |
|-----|---------|---------|------|
| 阶段1: 理论学习 | - | - | ⬜ 未开始 |
| 阶段2: 代码阅读 | - | - | ⬜ 未开始 |
| 阶段3: 简化实现 | - | - | ⬜ 未开始 |
| 阶段4: 完整实现 | - | - | ⬜ 未开始 |
| 阶段5: 扩展创新 | - | - | ⬜ 未开始 |

**当前进度**: 0%
**目标**: 能够独立实现 Hermes Agent 核心功能