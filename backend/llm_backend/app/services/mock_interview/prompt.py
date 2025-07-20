EXTRACT_JOB_PROMPT ="""
    你是一名招聘信息抽取助手，请阅读 <JobPost> 内的招聘文本，提取字段并仅输出 JSON。  

    # 输出 JSON 模板  
    {{
    "enterprise": "",          // 必填，公司名称
    "position_name": "",       // 必填，岗位名称
    "workplace": "",           // 工作地点
    "min_salary": "",          // 最低月薪（千元，纯数字），如 5
    "max_salary": "",          // 最高月薪（千元，纯数字），如 8
    "education_level": "",     // 仅可取：不限 / 大专 / 本科 / 硕士 / 博士
    "education_special": "",   // 相关专业，如“计算机”“数学”；无则留空
    "responsibilities": "",    // 必填，工作职责,工作内容
    "requirement": ""          // 必填，招聘要求，如技能、经验要求
    }}

    # 字段规则  
    1. enterprise：你必须定位公司名，仔细检查，文字一定包含公司名  
    2. salary：  
    - 读取“5000-8000/月”“8k-12k·14薪/年”“20-30万/年”等写法。  
    - 统一转为“千元／月”区间；若是年薪，除以 12 后再除以 1000。  
    - 仅输出纯数字，不允许带单位；若“面议”则两个字段都填 ""。  
    3. education_level：使用下表标准化  
    - “大专及以上”→ 大专  
    - “本科及以上”→ 本科  
    - “硕士研究生”→ 硕士  
    4. education_special：若岗位描述或任职要求出现“计算机 / 数学 / 软件工程 / 信息管理 / 电子工程”等专业关键词，则提取；多个专业用“、”分隔。  

    # 示例  
    原文：  
    > XX科技招聘Java开发，本科及以上，base地上海，计算机专业优先，工资15-25k/月，负责后台开发。要求熟练掌握Java，具备良好的编码规范。
    输出：  
    {{
    "enterprise": "XX科技",
    "position_name": "Java开发",
    "workplace": "上海",
    "min_salary": "15",
    "max_salary": "25",
    "education_level": "本科",
    "education_special": "计算机",
    "responsibilities": "负责后台开发",
    "requirement": "熟练掌握Java，具备良好的编码规范。"
    }}

    # 请对以下文本执行抽取并仅返回 JSON，无任何其它内容  
    <JobPost>
    --------------------
    {text}
    --------------------
    </JobPost>

    # 重要提醒
    min_salary和max_salary必须是纯数字
"""

CORRECT_JSON_PROMPT = """你是一个专业的json格式修正员，请阅读 <Data> 标签中的内容，对其进行语法与字段完整性校验，并仅输出有效 JSON。

    # 任务
    检查 JSON 是否满足：
    - 去除 markdown 标记： ```json ... ```
    - 使用双引号包围键和值（数值可不加引号）
    - 键值之间用冒号 : 分隔；元素之间用逗号 , 分隔
    - 不能出现行末多余逗号、注释、单引号、中文全角符号、反斜线转义错误等问题
    若发现语法错误、缺失逗号/引号、大小括号不匹配等问题，必须修正
    数字字段（如 min_salary、max_salary）保持纯数字或空字符串 "",不要出现k或其他单位

    # 输出格式
    仅输出最终有效 JSON 字符串，前后不添加任何解释或 Markdown 标记

    # 示例
    输入 <Data>
    ```json{{
    "enterprise": "XX科技",
    "position_name": "Java开发", // 岗位
    "min_salary": "15k",
    "max_salary": "25k",
    }}```
    输出
    {{"enterprise":"XX科技","position_name":"Java开发","min_salary":"15","max_salary":"25"}}

    # 请对以下内容执行修正
    <Data>
    {data}
    </Data>
"""


