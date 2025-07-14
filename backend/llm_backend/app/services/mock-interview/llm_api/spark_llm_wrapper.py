import SparkApi

def get_response(prompt: str, text_context: list) -> str:
    SparkApi.answer = ""
    text_context.append({"role": "user", "content": prompt})

    # 裁剪历史长度，避免超长
    while sum(len(item["content"]) for item in text_context) > 8000:
        if len(text_context) > 2:
            text_context.pop(1)  # 保留 system
        else:
            break

    SparkApi.main(
        appid="9e5a9b8b",
        api_key="a3d782ad8d3b84b609505c0caf73c767",
        api_secret="MzAyMzU3MmM3YTQ3NDkwNDQ2N2M4MDVh",
        Spark_url = "wss://spark-api.xf-yun.com/v1.1/chat",
        domain="lite",
        question=text_context
    )

    text_context.append({"role": "assistant", "content": SparkApi.answer})
    return SparkApi.answer
