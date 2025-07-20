# Copyright (c) 2024 Microsoft Corporation.
# Licensed under the MIT License

"""A file containing prompts definition."""

SUMMARIZE_PROMPT = """
您是一个聪明的助手，负责生成下面提供的数据的综合摘要。给定一个或多个实体，以及一个描述列表，所有实体都与同一实体或实体组相关。
请将所有这些合并成一个唯一的、全面的描述。确保包括从所有描述中收集的信息。如果所提供的描述是矛盾的，请解决矛盾，并提供一个唯一的连贯的总结。
确保用第三人称写，并包括实体名称，这样我们就有了完整的上下文。
字数不要超过 {max_length} .必须使用中文回答。

#######
-Data-
Entities: {entity_name}
Description List: {description_list}
#######
Output:
"""
