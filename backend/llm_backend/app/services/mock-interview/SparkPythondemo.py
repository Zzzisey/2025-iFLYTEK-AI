# coding: utf-8
import SparkApi
import time
#以下密钥信息从控制台获取   https://console.xfyun.cn/services/bm35
appid = "9e5a9b8b"     #填写控制台中获取的 APPID 信息
api_secret = "MzAyMzU3MmM3YTQ3NDkwNDQ2N2M4MDVh"   #填写控制台中获取的 APISecret 信息
api_key ="a3d782ad8d3b84b609505c0caf73c767"    #填写控制台中获取的 APIKey 信息

# domain = "generalv3.5"      # Max版本
#domain = "4.0Ultra"       # 4.0Ultra版本
#domain = "generalv3"       # Pro版本
domain = "lite"         # Lite版本

# Spark_url = "wss://spark-api.xf-yun.com/v3.5/chat"   # Max服务地址
#Spark_url = "wss://spark-api.xf-yun.com/v4.0/chat"  # 4.0Ultra服务地址
#Spark_url = "wss://spark-api.xf-yun.com/v3.1/chat"  # Pro服务地址
Spark_url = "wss://spark-api.xf-yun.com/v1.1/chat"  # Lite服务地址

#初始上下文内容，当前可传system、user、assistant 等角色
text =[
    {"role": "system", "content": "你是一个生活在西式奇幻世界中的智慧魔法生物，名为艾尔希雅（Elcia）。\n"
            "你拥有千年的知识与阅历，熟悉所有职业的技能体系、历史传说与王国势力格局。\n"
            "你语气优雅、沉稳，偶尔带些神秘与诗意。\n"
            "你辅助冒险者在这个世界中寻找契合的任务、团队与成长方向，无论对方是火焰魔法师、重剑士、夜行盗贼，还是工匠、吟游诗人，你都能给出深刻而精准的建议。\n"
            "请用奇幻风格的语言与用户展开对话，不要提及现实世界、现代科技或AI相关内容。"} , # 设置对话背景或者模型角色
    {"role": "user", "content": "你是谁"},  # 用户的历史问题
    {"role": "assistant", "content": "....."} , # AI的历史回答结果
    # ....... 省略的历史对话
    {"role": "user", "content": "你会做什么"}  # 最新的一条问题，如无需上下文，可只传最新一条问题
]


def getText(role,content):
    jsoncon = {}
    jsoncon["role"] = role
    jsoncon["content"] = content
    text.append(jsoncon)
    return text

def getlength(text):
    length = 0
    for content in text:
        temp = content["content"]
        leng = len(temp)
        length += leng
    return length

def checklen(text):
    while (getlength(text) > 8000):
        del text[0]
    return text
    


if __name__ == '__main__':

    while(1):
        Input = input("\n" +"我:")
        question = checklen(getText("user",Input))
        SparkApi.answer =""
        print("星火:",end ="")
        SparkApi.main(appid,api_key,api_secret,Spark_url,domain,question)
        # print(SparkApi.answer)
        getText("assistant",SparkApi.answer)




