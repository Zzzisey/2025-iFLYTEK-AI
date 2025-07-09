from typing import Any, Callable, Coroutine, Dict, List
from datetime import datetime
from pydantic import BaseModel, Field

# 定义当前日期查询的输入状态类型
class CurrentDateQueryInputState(BaseModel):
    task: str
    steps: List[str]

# 定义当前日期查询的输出状态类型
class CurrentDateQueryOutputState(BaseModel):
    task: str
    current_date: str
    errors: List[str]
    steps: List[str]

# 定义获取当前日期的API
class SimpleDateAPI:
    @staticmethod
    async def get_current_date() -> str:
        """异步获取当前日期（YYYY-MM-DD）"""
        return datetime.now().strftime("%Y-%m-%d")

def create_current_date_query_node(
) -> Callable[
    [CurrentDateQueryInputState],
    Coroutine[Any, Any, Dict[str, List[CurrentDateQueryOutputState] | List[str]]],
]:
    """
    创建当前日期查询节点，用于LangGraph工作流。
    返回
    -------
    Callable[[CurrentDateQueryInputState], Dict[str, List[CurrentDateQueryOutputState] | List[str]]]
        名为`current_date_query`的LangGraph节点。
    """
    async def current_date_query(
        state: Dict[str, Any],
    ) -> Dict[str, List[CurrentDateQueryOutputState] | List[str]]:
        errors = list()
        current_date = ""
        try:
            current_date = await SimpleDateAPI.get_current_date()
        except Exception as e:
            errors.append(f"获取当前日期失败: {str(e)}")
        return {
            "dates": [
                CurrentDateQueryOutputState(
                    **{
                        "task": state.get("task", ""),
                        "current_date": current_date,
                        "errors": errors,
                        "steps": ["get_current_date"],
                    }
                )
            ],
            "steps": ["get_current_date"],
        }
    return current_date_query
