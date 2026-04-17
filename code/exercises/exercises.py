"""
Hermes Agent 学习练习

这些练习帮助你逐步掌握 Hermes Agent 的核心实现。
每个练习都有明确的目标和验证标准。

完成练习后，可以参考 simple_agent.py 中的实现。
"""

# ============================================================
# 练习1：工具注册系统
# ============================================================

"""
目标：实现一个简单的工具注册系统

要求：
1. 实现 ToolRegistry 类，支持工具注册和获取
2. 实现 ToolEntry 数据类
3. 支持 check_fn 可用性检查
4. 支持 OpenAI function-calling schema 生成

提示：
- 使用类变量存储工具（单例模式）
- check_fn 应该被缓存
"""

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional


@dataclass
class ToolEntry:
    """TODO: 实现工具条目数据类"""
    # name: str
    # toolset: str
    # description: str
    # parameters: Dict[str, Any]
    # handler: Callable
    # check_fn: Optional[Callable[[], bool]] = None
    pass
    
    def to_openai_schema(self) -> Dict[str, Any]:
        """TODO: 转换为 OpenAI function-calling schema"""
        pass


class ToolRegistry:
    """TODO: 实现工具注册表"""
    
    # TODO: 添加类变量存储工具
    # _tools: Dict[str, ToolEntry] = {}
    # _check_cache: Dict[Callable, bool] = {}
    
    @classmethod
    def register(cls, name: str, toolset: str, description: str,
                 parameters: Dict[str, Any], handler: Callable,
                 check_fn: Optional[Callable[[], bool]] = None):
        """注册一个工具"""
        pass
    
    @classmethod
    def get_definitions(cls, tool_names: Optional[List[str]] = None) -> List[Dict]:
        """获取所有可用工具的 schema"""
        pass
    
    @classmethod
    def dispatch(cls, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """分发执行工具"""
        pass


# 验证代码
def test_exercise_1():
    """测试练习1"""
    # 注册测试工具
    ToolRegistry.register(
        name="test_tool",
        toolset="test",
        description="A test tool",
        parameters={
            "type": "object",
            "properties": {
                "input": {"type": "string"}
            },
            "required": ["input"]
        },
        handler=lambda input: f"Processed: {input}"
    )
    
    # 验证注册
    assert "test_tool" in ToolRegistry._tools, "工具应该被注册"
    
    # 验证 schema
    schemas = ToolRegistry.get_definitions()
    assert len(schemas) == 1, "应该有1个工具"
    assert schemas[0]["function"]["name"] == "test_tool"
    
    # 验证分发
    result = ToolRegistry.dispatch("test_tool", {"input": "hello"})
    assert result["success"] == True
    assert "hello" in result["result"]
    
    print("✅ 练习1 测试通过!")


# ============================================================
# 练习2：记忆系统
# ============================================================

"""
目标：实现一个简单的记忆存储系统

要求：
1. 实现 MemoryStore 类
2. 支持 MEMORY.md 和 USER.md 两个存储
3. 支持字符限制
4. 支持条目添加和读取
"""


class MemoryStore:
    """TODO: 实现记忆存储"""
    
    MEMORY_LIMIT = 2200
    USER_LIMIT = 1375
    
    def __init__(self, storage_dir: str = "."):
        # TODO: 初始化存储路径
        pass
    
    def add_memory(self, content: str) -> Dict[str, Any]:
        """添加记忆条目"""
        pass
    
    def add_user_profile(self, content: str) -> Dict[str, Any]:
        """添加用户档案条目"""
        pass
    
    def get_memory_context(self) -> str:
        """获取记忆上下文（用于注入系统提示）"""
        pass


def test_exercise_2():
    """测试练习2"""
    import tempfile
    import os
    
    with tempfile.TemporaryDirectory() as tmpdir:
        store = MemoryStore(tmpdir)
        
        # 添加记忆
        result = store.add_memory("用户喜欢 Python")
        assert result["success"] == True
        
        # 获取上下文
        context = store.get_memory_context()
        assert "Python" in context
        
        print("✅ 练习2 测试通过!")


# ============================================================
# 练习3：迭代预算
# ============================================================

"""
目标：实现迭代预算管理

要求：
1. 实现 IterationBudget 数据类
2. 支持最大迭代次数设置
3. 支持剩余迭代次数查询
4. 支持预算耗尽检查
"""


@dataclass
class IterationBudget:
    """TODO: 实现迭代预算"""
    max_turns: int = 90
    current: int = 0
    
    @property
    def remaining(self) -> int:
        """返回剩余迭代次数"""
        pass
    
    def increment(self):
        """增加迭代计数"""
        pass
    
    def is_exhausted(self) -> bool:
        """检查是否耗尽"""
        pass


def test_exercise_3():
    """测试练习3"""
    budget = IterationBudget(max_turns=5)
    
    assert budget.remaining == 5
    assert not budget.is_exhausted()
    
    for _ in range(5):
        budget.increment()
    
    assert budget.is_exhausted()
    assert budget.remaining == 0
    
    print("✅ 练习3 测试通过!")


# ============================================================
# 练习4：Agent 消息历史
# ============================================================

"""
目标：实现 Agent 消息历史管理

要求：
1. 支持添加用户/助手消息
2. 支持消息格式验证
3. 实现消息交替规则
"""


class MessageHistory:
    """TODO: 实现消息历史管理"""
    
    def __init__(self):
        self.messages: List[Dict[str, Any]] = []
    
    def add_user_message(self, content: str):
        """添加用户消息"""
        pass
    
    def add_assistant_message(self, content: str, tool_calls: Optional[List] = None):
        """添加助手消息"""
        pass
    
    def add_tool_result(self, tool_call_id: str, content: str):
        """添加工具结果"""
        pass
    
    def validate(self) -> bool:
        """验证消息格式是否正确"""
        pass
    
    def to_api_messages(self, system_prompt: str) -> List[Dict[str, Any]]:
        """转换为 API 消息格式"""
        pass


def test_exercise_4():
    """测试练习4"""
    history = MessageHistory()
    
    # 添加消息
    history.add_user_message("Hello")
    history.add_assistant_message("Hi there!")
    
    assert len(history.messages) == 2
    assert history.validate() == True
    
    # 转换为 API 格式
    api_messages = history.to_api_messages("You are a helpful assistant.")
    assert api_messages[0]["role"] == "system"
    assert api_messages[1]["role"] == "user"
    
    print("✅ 练习4 测试通过!")


# ============================================================
# 练习5：简化版 Agent
# ============================================================

"""
目标：实现一个简化版 Agent

要求：
1. 整合工具注册、记忆系统、消息历史
2. 实现基本的对话循环
3. 支持工具调用
"""


class SimpleAgent:
    """TODO: 实现简化版 Agent"""
    
    def __init__(self, max_turns: int = 90):
        # TODO: 初始化组件
        # self.history = MessageHistory()
        # self.budget = IterationBudget(max_turns)
        # self.memory = MemoryStore()
        pass
    
    def chat(self, user_message: str) -> str:
        """简单对话接口"""
        pass
    
    def run_conversation(self, user_message: str) -> Dict[str, Any]:
        """完整对话接口"""
        pass
    
    def _build_system_prompt(self) -> str:
        """构建系统提示"""
        pass
    
    def _execute_tools(self, tool_calls: List[Dict]) -> List[Dict]:
        """执行工具调用"""
        pass


def test_exercise_5():
    """测试练习5"""
    agent = SimpleAgent(max_turns=5)
    
    # 测试对话
    response = agent.chat("Hello")
    assert response is not None
    
    # 测试完整对话
    result = agent.run_conversation("Test message")
    assert "messages" in result
    assert "iterations" in result
    
    print("✅ 练习5 测试通过!")


# ============================================================
# 运行所有测试
# ============================================================

def run_all_tests():
    """运行所有练习测试"""
    print("=" * 50)
    print("运行 Hermes Agent 学习练习测试")
    print("=" * 50)
    
    try:
        test_exercise_1()
        test_exercise_2()
        test_exercise_3()
        test_exercise_4()
        test_exercise_5()
        
        print("\n" + "=" * 50)
        print("🎉 所有测试通过！你已经掌握了 Hermes Agent 的核心实现。")
        print("=" * 50)
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
    except Exception as e:
        print(f"\n⚠️ 测试出错: {e}")
        print("请确保实现了所有 TODO 部分")


if __name__ == "__main__":
    # 提示用户先完成实现
    print("""
╔══════════════════════════════════════════════════════════════╗
║                    Hermes Agent 学习练习                      ║
╠══════════════════════════════════════════════════════════════╣
║  请先完成上述 TODO 部分，然后运行测试。                        ║
║                                                              ║
║  练习顺序：                                                   ║
║  1. ToolEntry 和 ToolRegistry                                ║
║  2. MemoryStore                                              ║
║  3. IterationBudget                                          ║
║  4. MessageHistory                                           ║
║  5. SimpleAgent                                              ║
║                                                              ║
║  参考：code/examples/simple_agent.py                         ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    # 运行测试
    run_all_tests()