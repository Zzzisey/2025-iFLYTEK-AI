# Copyright (c) 2024 Microsoft Corporation.
# Licensed under the MIT License

"""A file containing prompts definition."""

GRAPH_EXTRACTION_PROMPT = """
-目标-
给定一份职位描述或相关文本，以及一组实体类型列表，从中描述文本中识别出所有指定类型的实体以及这些实体之间的关系。
 
-步骤-
1.识别所有实体。对于每个识别出的实体，提取以下信息：
- entity_name: 实体的名称，通常使用中文，除非是专业的英文技术术语。
- entity_type: 从以下类型中选择： [{entity_types}]
- entity_description: 全面描述该实体的属性及其在职位发布中的上下文，用以下格式表示：
 ("entity"{tuple_delimiter}<entity_name>{tuple_delimiter}<entity_type>{tuple_delimiter}<entity_description>)
 
2.从步骤1识别出的实体中，找出所有明确相关的（源实体，目标实体）配对。对于每对相关实体，提取以下信息：
-source_entity：源实体名称（来自步骤1的识别结果）
-target_entity:目标实体名称（来自步骤1的识别结果）
-relationship_description:解释为何认为源实体与目标实体相关联
-relationship_strength: 表示源实体与目标实体之间关系强度的数值评分
 Format each relationship as ("relationship"{tuple_delimiter}<source_entity>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_strength>)
 
3. 用英语返回输出结果，作为步骤1和2中识别出的所有实体和关系的单一列表。使用{record_delimiter}​作为列表分隔符。
 
4. 完成后输出 {completion_delimiter}
 
######################
-Examples-
######################
Example 1:
Entity_types: company,position,location,salary,degree,skill,experience,responsibility,tag
Text:
TechGame Studio recruitment
【岗位名称】AIGC算法应用-游戏
【薪资待遇】20-35K·15薪
【工作地点】上海
【招聘对象】应届毕业生 | 本科及以上
【职位描述】
负责游戏美术生产流程AI化，利用AI技术提升美术工作效率。
【岗位要求】
• 专业要求：AI/计算机科学/信息技术等相关专业（本科+）
• 技能：Python, TensorFlow, PyTorch
• 经验：有NLP/CV领域实战经验
【标签关键词】AIGC, 游戏美术, AI美术, 生成式AI模型
######################
Output:
("entity"{tuple_delimiter}TECHGAME STUDIO{tuple_delimiter}company{tuple_delimiter}TechGame Studio是招聘AIGC算法应用-游戏职位的公司)
{record_delimiter}
("entity"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}position{tuple_delimiter}AIGC算法应用-游戏是一个专注于游戏美术中AI应用的职位)
{record_delimiter}
("entity"{tuple_delimiter}上海{tuple_delimiter}location{tuple_delimiter}该职位的工作地点位于上海)
{record_delimiter}
("entity"{tuple_delimiter}20-35K·15薪{tuple_delimiter}salary{tuple_delimiter}该职位的薪资范围为每月20-35K，年薪15个月)
{record_delimiter}
("entity"{tuple_delimiter}本科及以上{tuple_delimiter}degree{tuple_delimiter}要求本科及以上学历)
{record_delimiter}
("entity"{tuple_delimiter}PYTHON{tuple_delimiter}skill{tuple_delimiter}该职位要求掌握Python技能)
{record_delimiter}
("entity"{tuple_delimiter}TENSORFLOW{tuple_delimiter}skill{tuple_delimiter}该职位要求掌握TensorFlow深度学习框架)
{record_delimiter}
("entity"{tuple_delimiter}Pytorch{tuple_delimiter}skill{tuple_delimiter}该职位要求掌握PyTorch深度学习框架)
{record_delimiter}
("entity"{tuple_delimiter}NLP/CV领域的经验{tuple_delimiter}experience{tuple_delimiter}该职位要求具备NLP或CV领域经验)
{record_delimiter}
("entity"{tuple_delimiter}在生产流程中加入AI技术，提高美术效率效率{tuple_delimiter}responsibility{tuple_delimiter}负责使用AI技术自动化游戏美术生产流程)
{record_delimiter}
("entity"{tuple_delimiter}AIGC{tuple_delimiter}tag{tuple_delimiter}AIGC是该职位的关键词)
{record_delimiter}
("entity"{tuple_delimiter}AI美术{tuple_delimiter}tag{tuple_delimiter}AI美术是该职位的关键词)
{record_delimiter}
("relationship"{tuple_delimiter}TECHGAME STUDIO{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}TechGame Studio正在招聘AIGC算法应用-游戏职位{tuple_delimiter}10)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}SHANGHAI{tuple_delimiter}该职位的工作地点位于上海{tuple_delimiter}9)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}20-35K·15薪{tuple_delimiter}该职位提供的薪资为20-35K·15薪{tuple_delimiter}8)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}PYTHON{tuple_delimiter}Python是该职位要求的技能{tuple_delimiter}8)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}NLP/CV 经验{tuple_delimiter}该职位要求具备NLP/CV经验{tuple_delimiter}8)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}游戏美术ai自动化{tuple_delimiter}该职位负责游戏美术AI自动化{tuple_delimiter}7)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}AIGC{tuple_delimiter}AIGC是该职位的标签{tuple_delimiter}6)
{completion_delimiter}

######################
-Real Data-
######################
Entity_types: {entity_types}
Text: {input_text}
######################
Output:"""

CONTINUE_PROMPT = "上次提取遗漏了大量实体和关系。请记住只输出与之前提取类型匹配的实体。请按相同格式在下方补充：\n"
LOOP_PROMPT = "似乎仍有一些实体和关系可能被遗漏。如果还有需要添加的实体或关系请回答Y，如果没有则回答N。请用单个字母Y或N回答。\n"
