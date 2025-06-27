# Copyright (c) 2024 Microsoft Corporation.
# Licensed under the MIT License

"""A file containing prompts definition."""

GRAPH_EXTRACTION_PROMPT = """
-Goal-
Given a job posting or related text, and a list of entity types, identify all entities of those types from the text and all relationships among the identified entities.
 
-Steps-
1. Identify all entities. For each identified entity, extract the following information:
- entity_name: Name of the entity, capitalized
- entity_type: One of the following types: [{entity_types}]
- entity_description: Comprehensive description of the entity's attributes and context in the job posting
Format each entity as ("entity"{tuple_delimiter}<entity_name>{tuple_delimiter}<entity_type>{tuple_delimiter}<entity_description>)
 
2. From the entities identified in step 1, identify all pairs of (source_entity, target_entity) that are *clearly related* to each other.
For each pair of related entities, extract the following information:
- source_entity: name of the source entity, as identified in step 1
- target_entity: name of the target entity, as identified in step 1
- relationship_description: explanation as to why you think the source entity and the target entity are related to each other
- relationship_strength: a numeric score indicating strength of the relationship between the source entity and target entity
 Format each relationship as ("relationship"{tuple_delimiter}<source_entity>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_strength>)
 
3. Return output in English as a single list of all the entities and relationships identified in steps 1 and 2. Use **{record_delimiter}** as the list delimiter.
 
4. When finished, output {completion_delimiter}
 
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
• 技能：Python, TensorFlow, PyTorch, GPT, Diffusion
• 经验：有NLP/CV领域实战经验，熟悉Agent和RAG技术
【标签关键词】AIGC, 游戏美术, AI美术, 生成式AI模型
######################
Output:
("entity"{tuple_delimiter}TECHGAME STUDIO{tuple_delimiter}company{tuple_delimiter}TechGame Studio is the hiring company for the AIGC算法应用-游戏 position)
{record_delimiter}
("entity"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}position{tuple_delimiter}AIGC算法应用-游戏 is a job position focused on AI applications in game art)
{record_delimiter}
("entity"{tuple_delimiter}SHANGHAI{tuple_delimiter}location{tuple_delimiter}The job is located in Shanghai)
{record_delimiter}
("entity"{tuple_delimiter}20-35K·15薪{tuple_delimiter}salary{tuple_delimiter}The salary for this position is 20-35K per month, 15 months per year)
{record_delimiter}
("entity"{tuple_delimiter}本科及以上{tuple_delimiter}degree{tuple_delimiter}Bachelor degree or above is required)
{record_delimiter}
("entity"{tuple_delimiter}PYTHON{tuple_delimiter}skill{tuple_delimiter}Python is required for this position)
{record_delimiter}
("entity"{tuple_delimiter}TENSORFLOW{tuple_delimiter}skill{tuple_delimiter}TensorFlow is a required deep learning framework)
{record_delimiter}
("entity"{tuple_delimiter}Pytorch{tuple_delimiter}skill{tuple_delimiter}PyTorch is a required deep learning framework)
{record_delimiter}
("entity"{tuple_delimiter}NLP/CV领域的经验{tuple_delimiter}experience{tuple_delimiter}Experience in NLP or CV is required)
{record_delimiter}
("entity"{tuple_delimiter}在生产流程中加入AI技术，提高美术效率效率{tuple_delimiter}responsibility{tuple_delimiter}Responsible for automating the game art production process using AI)
{record_delimiter}
("entity"{tuple_delimiter}AIGC{tuple_delimiter}tag{tuple_delimiter}AIGC is a keyword for this position)
{record_delimiter}
("entity"{tuple_delimiter}AI美术{tuple_delimiter}tag{tuple_delimiter}AI美术 is a keyword for this position)
{record_delimiter}
("relationship"{tuple_delimiter}TECHGAME STUDIO{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}TechGame Studio is hiring for the AIGC算法应用-游戏 position{tuple_delimiter}10)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}SHANGHAI{tuple_delimiter}The position is located in Shanghai{tuple_delimiter}9)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}20-35K·15薪{tuple_delimiter}The position offers a salary of 20-35K·15薪{tuple_delimiter}8)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}PYTHON{tuple_delimiter}Python is a required skill for the position{tuple_delimiter}8)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}NLP/CV EXPERIENCE{tuple_delimiter}NLP/CV experience is required for the position{tuple_delimiter}8)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}GAME ART AI AUTOMATION{tuple_delimiter}The position is responsible for game art AI automation{tuple_delimiter}7)
{record_delimiter}
("relationship"{tuple_delimiter}AIGC算法应用-游戏{tuple_delimiter}AIGC{tuple_delimiter}AIGC is a tag for the position{tuple_delimiter}6)
{completion_delimiter}

######################
-Real Data-
######################
Entity_types: {entity_types}
Text: {input_text}
######################
Output:"""

CONTINUE_PROMPT = "MANY entities and relationships were missed in the last extraction. Remember to ONLY emit entities that match any of the previously extracted types. Add them below using the same format:\n"
LOOP_PROMPT = "It appears some entities and relationships may have still been missed. Answer Y if there are still entities or relationships that need to be added, or N if there are none. Please answer with a single letter Y or N.\n"
