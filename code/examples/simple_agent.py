"""
简化版 Hermes Agent 实现

这个示例展示了 Hermes Agent 的核心架构，包括：
1. 工具注册系统
2. Agent 循环
3. 消息历史管理
4. 简单的记忆系统

用于学习理解 Hermes Agent 的核心实现原理。
"""

import json
import os
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from abc import ABC, abstractmethod


# ============================================================
# 第一部分：工具注册系统
# ============================================================

@dataclass
class ToolEntry:
    """工具条目，存储工具的所有信息"""
    name: str
    toolset: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable
    check_fn: Optional[Callable[[], bool]] = None
    emoji: str = "🔧"
    is_async: bool = False
    
    def to_openai_schema(self) -> Dict[str, Any]:
        """转换为 OpenAI function-calling schema"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }


class ToolRegistry:
    """
    中央工具注册表 - 模仿 Hermes 的 tools/registry.py
    
    核心特性：
    - 单例模式，全局唯一
    - 工具自注册
    - 可用性检查缓存
    - 分发执行
    """
    _tools: Dict[str, ToolEntry] = {}
    _check_cache: Dict[Callable, bool] = {}
    
    @classmethod
    def register(cls, name: str, toolset: str, description: str,
                 parameters: Dict[str, Any], handler: Callable,
                 check_fn: Optional[Callable[[], bool]] = None,
                 emoji: str = "🔧", is_async: bool = False):
        """注册一个工具"""
        entry = ToolEntry(
            name=name,
            toolset=toolset,
            description=description,
            parameters=parameters,
            handler=handler,
            check_fn=check_fn,
            emoji=emoji,
            is_async=is_async
        )
        cls._tools[name] = entry
        print(f"✅ 已注册工具: {name} (工具集: {toolset})")
    
    @classmethod
    def get_definitions(cls, tool_names: Optional[List[str]] = None) -> List[Dict]:
        """获取所有可用工具的 schema"""
        schemas = []
        for name, entry in cls._tools.items():
            # 如果指定了工具名列表，只返回列表中的工具
            if tool_names and name not in tool_names:
                continue
            
            # 检查工具可用性
            if entry.check_fn:
                # 使用缓存
                if entry.check_fn not in cls._check_cache:
                    try:
                        cls._check_cache[entry.check_fn] = bool(entry.check_fn())
                    except Exception:
                        cls._check_cache[entry.check_fn] = False
                
                if not cls._check_cache[entry.check_fn]:
                    continue  # 工具不可用，跳过
            
            schemas.append(entry.to_openai_schema())
        
        return schemas
    
    @classmethod
    def dispatch(cls, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """分发执行工具"""
        entry = cls._tools.get(name)
        if not entry:
            return {"error": f"未知工具: {name}"}
        
        try:
            result = entry.handler(**args)
            return {"success": True, "result": result}
        except Exception as e:
            return {"error": f"工具执行失败: {type(e).__name__}: {e}"}
    
    @classmethod
    def list_tools(cls) -> List[str]:
        """列出所有已注册的工具"""
        return list(cls._tools.keys())


# ============================================================
# 第二部分：内置工具实现
# ============================================================

def handle_terminal(command: str, cwd: Optional[str] = None) -> str:
    """执行终端命令"""
    import subprocess
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            capture_output=True, 
            text=True,
            cwd=cwd or os.getcwd()
        )
        return result.stdout or result.stderr
    except Exception as e:
        return f"执行失败: {e}"


def handle_read_file(path: str) -> str:
    """读取文件内容"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"读取失败: {e}"


def handle_write_file(path: str, content: str) -> str:
    """写入文件"""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"成功写入 {len(content)} 字符到 {path}"
    except Exception as e:
        return f"写入失败: {e}"


def handle_web_search(query: str) -> str:
    """模拟网络搜索"""
    # 实际实现会调用搜索 API
    return f"搜索结果: '{query}' 的相关信息... (模拟)"


# 注册内置工具
ToolRegistry.register(
    name="terminal",
    toolset="terminal",
    description="执行终端命令",
    parameters={
        "type": "object",
        "properties": {
            "command": {"type": "string", "description": "要执行的命令"},
            "cwd": {"type": "string", "description": "工作目录"}
        },
        "required": ["command"]
    },
    handler=handle_terminal,
    emoji="💻"
)

ToolRegistry.register(
    name="read_file",
    toolset="file",
    description="读取文件内容",
    parameters={
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "文件路径"}
        },
        "required": ["path"]
    },
    handler=handle_read_file,
    emoji="📖"
)

ToolRegistry.register(
    name="write_file",
    toolset="file",
    description="写入文件",
    parameters={
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "文件路径"},
            "content": {"type": "string", "description": "文件内容"}
        },
        "required": ["path", "content"]
    },
    handler=handle_write_file,
    emoji="✏️"
)

ToolRegistry.register(
    name="web_search",
    toolset="web",
    description="搜索网络",
    parameters={
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "搜索查询"}
        },
        "required": ["query"]
    },
    handler=handle_web_search,
    check_fn=lambda: bool(os.environ.get("SEARCH_API_KEY")),  # 需要 API key
    emoji="🔍"
)


# ============================================================
# 第三部分：记忆系统
# ============================================================

class MemoryStore:
    """
    记忆存储 - 模仿 Hermes 的记忆系统
    
    包含两层：
    - MEMORY.md: Agent 个人笔记
    - USER.md: 用户档案
    """
    MEMORY_LIMIT = 2200  # 字符限制
    USER_LIMIT = 1375
    
    def __init__(self, hermes_home: str = ".hermes"):
        self.hermes_home = os.path.expanduser(f"~/{hermes_home}")
        self.memory_file = os.path.join(self.hermes_home, "memories", "MEMORY.md")
        self.user_file = os.path.join(self.hermes_home, "memories", "USER.md")
        self._ensure_dirs()
    
    def _ensure_dirs(self):
        """确保目录存在"""
        os.makedirs(os.path.dirname(self.memory_file), exist_ok=True)
    
    def _read_entries(self, filepath: str) -> List[str]:
        """读取记忆条目"""
        if not os.path.exists(filepath):
            return []
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        if not content:
            return []
        return [e.strip() for e in content.split('§') if e.strip()]
    
    def _write_entries(self, filepath: str, entries: List[str], limit: int):
        """写入记忆条目"""
        content = '§'.join(entries)
        if len(content) > limit:
            raise ValueError(f"内容超限: {len(content)}/{limit} 字符")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def add_memory(self, content: str) -> Dict[str, Any]:
        """添加记忆条目"""
        entries = self._read_entries(self.memory_file)
        entries.append(content)
        try:
            self._write_entries(self.memory_file, entries, self.MEMORY_LIMIT)
            return {"success": True, "message": "记忆已添加"}
        except ValueError as e:
            return {"success": False, "error": str(e)}
    
    def add_user_profile(self, content: str) -> Dict[str, Any]:
        """添加用户档案条目"""
        entries = self._read_entries(self.user_file)
        entries.append(content)
        try:
            self._write_entries(self.user_file, entries, self.USER_LIMIT)
            return {"success": True, "message": "用户档案已更新"}
        except ValueError as e:
            return {"success": False, "error": str(e)}
    
    def get_memory_context(self) -> str:
        """获取记忆上下文（注入系统提示）"""
        memory_entries = self._read_entries(self.memory_file)
        user_entries = self._read_entries(self.user_file)
        
        context_parts = []
        
        if memory_entries:
            usage = sum(len(e) for e in memory_entries)
            context_parts.append(
                f"══════════════════════════════════════════════\n"
                f"MEMORY [使用率: {usage}/{self.MEMORY_LIMIT}]\n"
                f"══════════════════════════════════════════════\n"
                f"{chr(167).join(memory_entries)}"
            )
        
        if user_entries:
            usage = sum(len(e) for e in user_entries)
            context_parts.append(
                f"══════════════════════════════════════════════\n"
                f"USER PROFILE [使用率: {usage}/{self.USER_LIMIT}]\n"
                f"══════════════════════════════════════════════\n"
                f"{chr(167).join(user_entries)}"
            )
        
        return "\n\n".join(context_parts)


# ============================================================
# 第四部分：Agent 核心
# ============================================================

@dataclass
class IterationBudget:
    """迭代预算管理"""
    max_turns: int = 90
    current: int = 0
    
    @property
    def remaining(self) -> int:
        return self.max_turns - self.current
    
    def increment(self):
        self.current += 1
    
    def is_exhausted(self) -> bool:
        return self.current >= self.max_turns


class SimpleAgent:
    """
    简化版 Agent - 展示 Hermes 的核心架构
    
    核心特性：
    1. 消息历史管理
    2. 工具调用循环
    3. 迭代预算控制
    4. 记忆系统集成
    """
    
    def __init__(self, model: str = "gpt-4", max_turns: int = 90):
        self.model = model
        self.conversation_history: List[Dict[str, Any]] = []
        self.budget = IterationBudget(max_turns=max_turns)
        self.memory = MemoryStore()
        self.task_id: Optional[str] = None
    
    def _build_system_prompt(self) -> str:
        """构建系统提示"""
        base_prompt = """你是一个智能助手，可以使用工具帮助用户完成任务。
你可以使用以下工具：
- terminal: 执行终端命令
- read_file: 读取文件
- write_file: 写入文件
- web_search: 搜索网络（需要 API key）

当需要使用工具时，返回 JSON 格式的工具调用。"""
        
        # 注入记忆上下文
        memory_context = self.memory.get_memory_context()
        if memory_context:
            base_prompt = f"{base_prompt}\n\n{memory_context}"
        
        return base_prompt
    
    def _build_messages(self) -> List[Dict[str, Any]]:
        """构建发送给 LLM 的消息"""
        messages = [{"role": "system", "content": self._build_system_prompt()}]
        messages.extend(self.conversation_history)
        return messages
    
    def _parse_tool_calls(self, response: str) -> List[Dict[str, Any]]:
        """解析工具调用（简化版）"""
        # 实际实现会更复杂，处理 JSON 解析等
        import re
        tool_calls = []
        
        # 简单的正则匹配工具调用
        pattern = r'\{\s*"tool"\s*:\s*"(\w+)"\s*,\s*"args"\s*:\s*(\{[^}]+\})\s*\}'
        matches = re.findall(pattern, response)
        
        for tool_name, args_str in matches:
            try:
                args = json.loads(args_str)
                tool_calls.append({"name": tool_name, "args": args})
            except json.JSONDecodeError:
                continue
        
        return tool_calls
    
    def _execute_tools(self, tool_calls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """执行工具调用"""
        results = []
        for tc in tool_calls:
            name = tc["name"]
            args = tc["args"]
            
            print(f"  🔧 执行工具: {name}({args})")
            result = ToolRegistry.dispatch(name, args)
            results.append({
                "tool_name": name,
                "result": result
            })
            print(f"  📋 结果: {result}")
        
        return results
    
    def chat(self, user_message: str) -> str:
        """
        简单对话接口
        
        注意：这是一个简化示例，不包含实际的 LLM 调用。
        实际实现需要调用 OpenAI/Anthropic API。
        """
        # 添加用户消息
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # 获取可用工具
        tools = ToolRegistry.get_definitions()
        print(f"📋 可用工具: {[t['function']['name'] for t in tools]}")
        
        # 这里应该是 LLM API 调用
        # response = llm_api_call(self._build_messages(), tools)
        
        # 模拟响应
        response = "我理解你的请求。在实际实现中，这里会调用 LLM API。"
        
        # 添加助手响应
        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })
        
        return response
    
    def run_conversation(self, user_message: str) -> Dict[str, Any]:
        """
        完整对话接口 - 返回详细信息
        
        模仿 Hermes 的 run_conversation() 方法
        """
        import uuid
        
        # 1. 生成 task_id
        self.task_id = str(uuid.uuid4())[:8]
        print(f"🎯 Task ID: {self.task_id}")
        
        # 2. 添加用户消息
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # 3. 构建系统提示
        system_prompt = self._build_system_prompt()
        
        # 4. 主循环
        while not self.budget.is_exhausted():
            self.budget.increment()
            print(f"\n🔄 迭代 {self.budget.current}/{self.budget.max_turns}")
            
            # 构建 API 消息
            messages = self._build_messages()
            
            # 这里应该是可中断的 API 调用
            # response = self._api_call_with_interrupt(messages)
            
            # 模拟响应（实际实现会调用 LLM）
            # 检查是否有工具调用
            # tool_calls = self._parse_tool_calls(response)
            
            # 简化：直接返回
            break
        
        return {
            "task_id": self.task_id,
            "messages": self.conversation_history,
            "iterations": self.budget.current,
            "final_response": "对话完成"
        }


# ============================================================
# 第五部分：演示运行
# ============================================================

def demo():
    """演示简化版 Hermes Agent"""
    print("=" * 60)
    print("🚀 简化版 Hermes Agent 演示")
    print("=" * 60)
    
    # 1. 展示工具注册
    print("\n📦 已注册的工具:")
    for tool in ToolRegistry.list_tools():
        print(f"  - {tool}")
    
    # 2. 展示可用工具（会根据 check_fn 过滤）
    print("\n📋 当前可用的工具:")
    schemas = ToolRegistry.get_definitions()
    for schema in schemas:
        print(f"  - {schema['function']['name']}: {schema['function']['description']}")
    
    # 3. 测试工具执行
    print("\n🔧 测试工具执行:")
    result = ToolRegistry.dispatch("read_file", {"path": __file__})
    print(f"  read_file 结果: {result['success']}, 读取了 {len(result.get('result', ''))} 字符")
    
    # 4. 测试记忆系统
    print("\n🧠 测试记忆系统:")
    agent = SimpleAgent()
    
    # 添加记忆
    result = agent.memory.add_memory("用户偏好使用 Python 进行开发")
    print(f"  添加记忆: {result}")
    
    result = agent.memory.add_user_profile("用户是高级开发者，喜欢简洁的回答")
    print(f"  添加用户档案: {result}")
    
    # 获取记忆上下文
    context = agent.memory.get_memory_context()
    print(f"\n  记忆上下文:\n{context}")
    
    # 5. 测试 Agent 循环
    print("\n🤖 测试 Agent 循环:")
    result = agent.run_conversation("请帮我创建一个 Python 项目")
    print(f"\n📊 对话结果:")
    print(f"  Task ID: {result['task_id']}")
    print(f"  迭代次数: {result['iterations']}")
    print(f"  消息数: {len(result['messages'])}")


if __name__ == "__main__":
    demo()