from typing import Any, Callable, Coroutine, Dict, List
import os
import requests
import asyncio
from dotenv import load_dotenv
load_dotenv() 
BOCHA_API_KEY = os.getenv("BOCHA_API_KEY")
from app.schemas.agent import AgentState
async def bocha_websearch_api(task: str, count: int = 10) -> Dict[str, Any]:
    url = 'https://api.bochaai.com/v1/web-search'
    headers = {
        'Authorization': f'Bearer {BOCHA_API_KEY}',
        'Content-Type': 'application/json'
    }
    data = {
        "query": task,
        "freshness": "noLimit",
        "summary": True,
        "count": count
    }
    loop = asyncio.get_event_loop()
    def sync_post():
        return requests.post(url, headers=headers, json=data)
    response = await loop.run_in_executor(None, sync_post)
    if response.status_code == 200:
        json_response = response.json()
        try:
            if json_response["code"] != 200 or not json_response["data"]:
                return {"error": f"搜索API请求失败，原因是: {json_response.get('msg', '未知错误')}", "raw_response": json_response}
            webpages = json_response["data"]["webPages"]["value"]
            if not webpages:
                return {"results": [], "raw_response": json_response}
            formatted_results = []
            for idx, page in enumerate(webpages, start=1):
                formatted_results.append({
                    "index": idx,
                    "title": page.get('name'),
                    "url": page.get('url'),
                    "summary": page.get('summary'),
                    "site_name": page.get('siteName'),
                    "site_icon": page.get('siteIcon'),
                    "date_last_crawled": page.get('dateLastCrawled')
                })
            return {"results": formatted_results, "raw_response": json_response}
        except Exception as e:
            return {"error": f"搜索API请求失败，原因是：搜索结果解析失败 {str(e)}", "raw_response": json_response}
    else:
        return {"error": f"搜索API请求失败，状态码: {response.status_code}, 错误信息: {response.text}", "raw_response": None}

def create_search_query_node() -> Callable[[Dict[str, Any]], Coroutine[Any, Any, Dict[str, Any]]]:
    """
    创建Bocha Web Search查询节点，用于LangGraph工作流。
    返回
    -------
    Callable[[Dict[str, Any]], Dict[str, Any]]
        名为`search_query`的LangGraph节点。
    """
    async def search_query(params: dict) -> dict:
        """
        执行Bocha Web Search查询并返回结果。
        """
        task = params.get("task", "")
        count = 5
        errors = []
        results = []
        if not task:
            errors.append("缺失查询query")
        else:
            try:
                api_result = await bocha_websearch_api(task, count)
                if "error" in api_result:
                    errors.append(api_result["error"])
                results = api_result.get("results", [])
            except Exception as e:
                errors.append(f"Bocha Web Search查询失败: {str(e)}")

        # 拼接index+title+summary，每个index用分隔符分开
        formatted = []
        for item in results:
            idx = item.get("index", "")
            url = item.get("url","")
            title = item.get("title", "")
            summary = item.get("summary", "")
            if summary:
                formatted.append(f"[{idx}] {title}\n{url}\n{summary}")
        joined = "\n---\n".join(formatted)
        if joined=="":
            errors.append("查询内容为空")
        return joined
    return search_query

