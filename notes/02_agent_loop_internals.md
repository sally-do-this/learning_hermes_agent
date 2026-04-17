# Agent Loop 核心实现原理

> 学习目标：深入理解 AIAgent 类的核心机制，掌握 Agent 循环的关键实现细节

## 一、AIAgent 核心职责

`run_agent.py` 中的 `AIAgent` 类是整个系统的核心编排引擎（约 10,700 行代码）：

| 职责 | 说明 |
|-----|------|
| **Prompt 组装** | 通过 `prompt_builder.py` 构建有效的系统提示和工具 schema |
| **Provider 选择** | 选择正确的 provider/API 模式 (chat_completions, codex_responses, anthropic_messages) |
| **可中断 API 调用** | 支持取消的模型调用 |
| **工具执行** | 顺序或并发执行工具调用（线程池） |
| **对话历史管理** | 维护 OpenAI 消息格式的历史 |
| **压缩与重试** | 处理压缩、重试、回退模型切换 |
| **迭代预算** | 跟踪父子 Agent 的迭代预算 |

---

## 二、两个入口点

```python
# 简单接口 — 返回最终响应字符串
response = agent.chat("Fix the bug in main.py")

# 完整接口 — 返回包含消息、元数据、使用统计的字典
result = agent.run_conversation(
    user_message="Fix the bug in main.py",
    system_message=None,           # 省略则自动构建
    conversation_history=None,      # 省略则从 session 自动加载
    task_id="task_abc123"
)
```

`chat()` 是 `run_conversation()` 的薄包装，仅提取 `final_response` 字段。

---

## 三、Turn 生命周期

每次 Agent 循环迭代遵循以下序列：

```
run_conversation()
  1. 生成 task_id（如果未提供）
  2. 将用户消息追加到对话历史
  3. 构建或复用缓存的系统提示 (prompt_builder.py)
  4. 检查是否需要预压缩（>50% 上下文）
  5. 从对话历史构建 API 消息
     - chat_completions: OpenAI 格式原样
     - codex_responses: 转换为 Responses API 输入项
     - anthropic_messages: 通过 anthropic_adapter.py 转换
  6. 注入临时提示层（预算警告、上下文压力）
  7. 应用提示缓存标记（如果使用 Anthropic）
  8. 进行可中断 API 调用 (_api_call_with_interrupt)
  9. 解析响应:
     - 如果 tool_calls: 执行它们，追加结果，循环回步骤 5
     - 如果文本响应: 持久化 session，必要时刷新记忆，返回
```

---

## 四、消息格式

所有消息内部使用 OpenAI 兼容格式：

```python
{"role": "system", "content": "..."}
{"role": "user", "content": "..."}
{"role": "assistant", "content": "...", "tool_calls": [...]}
{"role": "tool", "tool_call_id": "...", "content": "..."}
```

### 消息交替规则

Agent 循环强制严格的消息角色交替：

- 系统消息之后: `User → Assistant → User → Assistant → ...`
- 工具调用期间: `Assistant (with tool_calls) → Tool → Tool → ... → Assistant`
- **绝不允许** 两个 assistant 消息连续出现
- **绝不允许** 两个 user 消息连续出现
- **只有** `tool` 角色可以有连续条目（并行工具结果）

---

## 五、可中断 API 调用

API 请求包装在 `_api_call_with_interrupt()` 中：

```
┌────────────────────────────────────────────────────┐
│  Main thread                  API thread           │
│                                                    │
│   wait on:                     HTTP POST           │
│    - response ready     ───▶   to provider         │
│    - interrupt event                               │
│    - timeout                                       │
└────────────────────────────────────────────────────┘
```

**中断时（用户发送新消息、`/stop` 命令或信号）：**

- API 线程被放弃（响应丢弃）
- Agent 可以处理新输入或干净关闭
- 不会有部分响应注入对话历史

---

## 六、工具执行

### 顺序 vs 并发

当模型返回工具调用时：

- **单个工具调用** → 直接在主线程执行
- **多个工具调用** → 通过 `ThreadPoolExecutor` 并发执行
  - 例外：标记为交互式的工具（如 `clarify`）强制顺序执行
  - 结果按原始工具调用顺序重新插入，无论完成顺序

### 执行流程

```python
for each tool_call in response.tool_calls:
    1. 从 tools/registry.py 解析处理器
    2. 触发 pre_tool_call 插件钩子
    3. 检查是否危险命令 (tools/approval.py)
       - 如果危险: 调用 approval_callback，等待用户
    4. 使用 args + task_id 执行处理器
    5. 触发 post_tool_call 插件钩子
    6. 将 {"role": "tool", "content": result} 追加到历史
```

### Agent 级工具

某些工具在到达 `handle_function_call()` 之前被 `run_agent.py` 拦截：

| 工具 | 拦截原因 |
|-----|---------|
| `todo` | 读写 agent 本地任务状态 |
| `memory` | 写入持久记忆文件（有字符限制） |
| `session_search` | 通过 agent 的 session DB 查询会话历史 |
| `delegate_task` | 生成隔离上下文的子 agent |

这些工具直接修改 agent 状态，返回合成工具结果。

---

## 七、回调表面 (Callback Surfaces)

`AIAgent` 支持平台特定的回调，实现 CLI、gateway 和 ACP 集成的实时进度：

| 回调 | 触发时机 | 使用场景 |
|-----|---------|---------|
| `tool_progress_callback` | 每个工具执行前后 | CLI spinner, gateway 进度消息 |
| `thinking_callback` | 模型开始/停止思考 | CLI "thinking..." 指示器 |
| `reasoning_callback` | 模型返回推理内容 | CLI 推理显示, gateway 推理块 |
| `clarify_callback` | 调用 `clarify` 工具 | CLI 输入提示, gateway 交互消息 |
| `step_callback` | 每个 agent turn 完成后 | Gateway 步骤跟踪, ACP 进度 |
| `stream_delta_callback` | 每个流式 token（启用时） | CLI 流式显示 |
| `tool_gen_callback` | 从流中解析工具调用 | CLI spinner 中的工具预览 |
| `status_callback` | 状态变化（思考、执行等） | ACP 状态更新 |

---

## 八、预算与回退行为

### 迭代预算

Agent 通过 `IterationBudget` 跟踪迭代：

- 默认: 90 次迭代（可通过 `agent.max_turns` 配置）
- 每个 agent 有自己的预算
- 子 agent 获得独立预算，上限为 `delegation.max_iterations`（默认 50）
- 达到 100% 时，agent 停止并返回工作摘要

### 回退模型

当主模型失败时（429 限速、5xx 服务器错误、401/403 认证错误）：

1. 检查配置中的 `fallback_providers` 列表
2. 按顺序尝试每个回退
3. 成功后，使用新 provider 继续对话
4. 401/403 时，在失败前尝试凭证刷新

---

## 九、压缩与持久化

### 压缩触发时机

- **预压缩**（API 调用前）: 对话超过模型上下文窗口 50%
- **Gateway 自动压缩**: 对话超过 85%（更激进，在 turn 之间运行）

### 压缩过程

1. 首先将记忆刷新到磁盘（防止数据丢失）
2. 中间对话 turns 被摘要为紧凑摘要
3. 最后 N 条消息完整保留（`compression.protect_last_n`，默认: 20）
4. 工具调用/结果消息对保持在一起（永不拆分）
5. 生成新的 session 血缘 ID（压缩创建"子" session）

### Session 持久化

每个 turn 后：

- 消息保存到 session 存储（SQLite via `hermes_state.py`）
- 记忆变更刷新到 `MEMORY.md` / `USER.md`
- Session 可通过 `/resume` 或 `hermes chat --resume` 恢复

---

## 十、关键源文件

| 文件 | 用途 |
|-----|------|
| `run_agent.py` | AIAgent 类 — 完整 agent 循环 (~10,700 行) |
| `agent/prompt_builder.py` | 从记忆、技能、上下文文件、个性组装系统提示 |
| `agent/context_engine.py` | ContextEngine ABC — 可插拔上下文管理 |
| `agent/context_compressor.py` | 默认引擎 — 有损摘要算法 |
| `agent/prompt_caching.py` | Anthropic 提示缓存标记和缓存指标 |
| `agent/auxiliary_client.py` | 辅助 LLM 客户端（视觉、摘要等辅助任务） |
| `model_tools.py` | 工具 schema 收集, `handle_function_call()` 分发 |

---

## 十一、核心代码模式（简化版）

### AIAgent 核心循环伪代码

```python
class AIAgent:
    def run_conversation(self, user_message, system_message=None, 
                         conversation_history=None, task_id=None):
        # 1. 初始化
        task_id = task_id or generate_task_id()
        
        # 2. 追加用户消息
        self.conversation_history.append({
            "role": "user", 
            "content": user_message
        })
        
        # 3. 构建系统提示
        system_prompt = self.prompt_builder.build_system_prompt()
        
        # 4. 检查是否需要预压缩
        if self._needs_compression():
            self._compress_conversation()
        
        # 5. 主循环
        while self.iteration_budget.remaining > 0:
            # 构建 API 消息
            messages = self._build_api_messages(system_prompt)
            
            # 可中断 API 调用
            response = self._api_call_with_interrupt(messages)
            
            # 检查是否有工具调用
            if response.tool_calls:
                # 执行工具
                tool_results = self._execute_tools(response.tool_calls)
                
                # 追加 assistant 消息和 tool 结果
                self.conversation_history.append({
                    "role": "assistant",
                    "content": response.content,
                    "tool_calls": response.tool_calls
                })
                for result in tool_results:
                    self.conversation_history.append({
                        "role": "tool",
                        "tool_call_id": result.id,
                        "content": result.content
                    })
                continue
            
            # 没有工具调用，返回最终响应
            self._persist_session()
            self._flush_memory()
            
            return {
                "final_response": response.content,
                "messages": self.conversation_history,
                "usage": response.usage
            }
        
        # 预算耗尽
        return {"final_response": "达到最大迭代次数", ...}
```

### 工具执行伪代码

```python
def _execute_tools(self, tool_calls):
    results = []
    
    # 检查是否需要顺序执行
    needs_sequential = any(
        self._is_interactive_tool(tc.name) for tc in tool_calls
    )
    
    if len(tool_calls) == 1 or needs_sequential:
        # 顺序执行
        for tc in tool_calls:
            result = self._execute_single_tool(tc)
            results.append(result)
    else:
        # 并发执行
        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(self._execute_single_tool, tc)
                for tc in tool_calls
            ]
            results = [f.result() for f in futures]
    
    return results

def _execute_single_tool(self, tool_call):
    # 1. 从注册表获取处理器
    handler = registry.get_handler(tool_call.name)
    
    # 2. 触发 pre 钩子
    self._invoke_hook("pre_tool_call", tool_call)
    
    # 3. 检查危险命令
    if self._is_dangerous(tool_call):
        approved = self._request_approval(tool_call)
        if not approved:
            return ToolResult(id=tool_call.id, content="用户拒绝")
    
    # 4. 执行
    try:
        result = handler(tool_call.args, task_id=self.task_id)
    except Exception as e:
        result = f"错误: {e}"
    
    # 5. 触发 post 钩子
    self._invoke_hook("post_tool_call", tool_call, result)
    
    return ToolResult(id=tool_call.id, content=result)
```

---

## 下一步

- 深入阅读 `run_agent.py` 源码
- 理解 `prompt_builder.py` 如何组装系统提示
- 学习 `model_tools.py` 的工具分发机制
- 实践：实现一个简化版的 Agent 循环