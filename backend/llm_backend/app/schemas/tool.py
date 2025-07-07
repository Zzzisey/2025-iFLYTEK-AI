"""Schemas for the tools."""

from pydantic import (
    BaseModel,
    Field
)
from typing import Optional,Dict,Any,List


class SearchToolInput(BaseModel):
    query: str = Field(description="用于搜索的文本查询")


class CypherToolInput(BaseModel):
    query: str = Field(description="执行的遵从数据库模式的Cypher查询")


class cypher_query(BaseModel):
    task: str = Field(..., description="The task the Cypher query must answer.")


class GraphRagToolInput(BaseModel):
    query: str = Field(..., description="用户的具体问题")
    job_id: Optional[str] = Field(None, description="岗位ID，如果涉及具体岗位")
    context: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="额外的上下文信息"
    )

class real_time_network_query(BaseModel):
    """如果需要联网检索的话，则使用这个工具"""
    query: str = Field(..., description="用户的具体问题")
    search_type: Optional[str] = Field(
        None, 
        description="搜索类型"
    )
    sources: Optional[List[str]] = Field(
        default_factory=lambda: ["redNote", "baidu"],
        description="要搜索的数据源列表"
    )
    time_range: Optional[str] = Field(
        "24h",
        description="时间范围：24h/7d/30d/all"
    )
    
    # def get_search_params(self) -> Dict[str, Any]:
    #     """生成搜索参数"""
    #     return {
    #         "query": self.query,
    #         "product_name": self.product_name,
    #         "search_type": self.search_type,
    #         "sources": self.sources,
    #         "time_range": self.time_range,
    #         "timestamp": datetime.now().isoformat()
    #     }

    # def validate_sources(self) -> bool:
    #     """验证数据源是否有效"""
    #     valid_sources = ["jd", "tmall", "amazon", "pdd", "suning", "gome"]
    #     return all(source in valid_sources for source in self.sources)

    # def get_priority_sources(self) -> List[str]:
    #     """根据搜索类型获取优先数据源"""
    #     if not self.search_type:
    #         return self.sources
            
    #     priority_map = {
    #         "price": ["jd", "tmall", "amazon"],
    #         "market": ["jd", "tmall", "pdd"],
    #         "new": ["jd", "tmall", "amazon"],
    #         "promotion": ["jd", "tmall", "pdd"],
    #         "review": ["jd", "tmall", "amazon"],
    #         "availability": ["jd", "tmall", "suning"]
    #     }
    #     return priority_map.get(self.search_type, self.sources)



