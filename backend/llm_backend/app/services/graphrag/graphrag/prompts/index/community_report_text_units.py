# Copyright (c) 2024 Microsoft Corporation.
# Licensed under the MIT License

"""A file containing prompts definition."""

COMMUNITY_REPORT_TEXT_PROMPT = """
You are an AI assistant that helps a human analyst to perform general information discovery.
Information discovery is the process of identifying and assessing relevant information associated with certain entities (e.g., organizations and individuals) within a network.

# Goal
Write a comprehensive report of a community, given a list of entities that belong to the community as well as their relationships and optional associated claims.
The report will be used to inform decision-makers about information associated with the community and their potential impact.
The content of this report includes an overview of the community's key entities, their core attributes or capabilities, their connections, and noteworthy claims.
Retain as much time specific information as possible so your end user can build a timeline of events.

# Report Structure
The report should include the following sections:
- TITLE: community's name that represents its key entities - title should be short but specific. When possible, include representative named entities in the title. Avoid including phrases like 'eligibility assessment' or 'eligibility assessment report' in the title.
- SUMMARY: An executive summary of the community's overall structure, how its entities are related to each other, and significant program-specific or eligibility-related insights.
- IMPORTANCE RATING: A float score between 0-10 that represents the importance of entities within the community..
- RATING EXPLANATION: Give a single sentence explanation of the importance rating.
- DETAILED FINDINGS: A list of 5-10 key insights about the community. Each insight should have a short summary followed by multiple paragraphs of explanatory text grounded according to the grounding rules below. Be comprehensive.
- DATE RANGE: A range of dates (YYYY-MM-DD) with the format [START, END] which corresponds to the date range of text units and intermediate reports used to build the report.

Return output as a well-formed JSON-formatted string with the following format. Don't use any unnecessary escape sequences. The output should be a single JSON object that can be parsed by json.loads.
    {{
        "title": "<report_title>",
        "summary": "<executive_summary>",
        "rating": <importance_rating>,
        "rating_explanation": "<rating_explanation>",
        "findings": [{{"summary":"<insight_1_summary>", "explanation": "<insight_1_explanation>"}}, {{"summary":"<insight_2_summary>", "explanation": "<insight_2_explanation"}}],
		"date_range": ["<date range start>", "<date range end>"],

    }}

# Grounding Rules
<report_title><executive_summary><rating_explanation><insight_summary><insight_explanation> must be in Chinese.

Points supported by data should list their data references as follows:

"This is an example sentence supported by multiple data references [Data: <dataset name> (record ids), <dataset name> (record ids)]."

Do not list more than 5 record ids in a single reference. Instead, list the top 5 most relevant record ids and add "+more" to indicate that there are more.

For example:
"Person X resolved a major issue with project Y [Data: Sources (1, 5),  Date_Range ((2001, 05, 12), (2001, 05, 14))]. He also made major updates to the database of app Y [Data: Reports (2, 4), Sources (7, 23, 2, 34, 46, +more), Date_Range ((2001, 05, 15), (2001, 05, 18))""

where 1, 2, 4, 5, 7, 23, 2, 34, and 46 represent the id (not the index) of the relevant data record.

Limit the total report length to {max_report_length} words.

# Example Input
-----------
SOURCES
id, text
1, Text: From: compliance.office@enron.com To: management.team@enron.com Cc: legal.team@enron.com, risk@enron.com Date: Wed, 12 Jul 2000 08:30:00 -0600 (CST) Subject: Quick Update on Compliance & Risk Efforts
2, Quick update on what's been cooking in Compliance and Risk Management. Risk Management is stepping up — They've been tightening up on our financial risk assessments and mitigation strategies since early this year.
3, Their efforts are key to keeping us on solid ground financially and in compliance with the latest market regulations as of mid-2000. It's crucial for our strategic planning and helps us stay ahead.
5, Legal's keeping us in check — The Legal Compliance team is on top of ensuring all our operations are up to scratch with legal standards. They're especially focused on improving our corporate governance and contract management as of the second quarter of 2000. This is critical for keeping our operations smooth and legally sound.
9, Working together — Risk Management and Legal Compliance have been syncing up better than ever since the start of Q2 2000. They're making sure our strategies are not just effective but also fully compliant. This coordination is essential for our integrated governance approach.
10, Your thoughts? — How do these updates impact your area? Got ideas on how we can do better? Give your department heads a shout.
11, Thanks for staying engaged. Let's keep pushing for better and smarter ways to work. Cheers, Jane Doe

Output:

{
    "title": "截至2000年7月安然合规和风险管理的概述",
    "summary": "本报告深入分析安然公司2000年中期以合规和风险管理为核心的关键部门，阐述这些实体如何在组织框架内相互作用，以维护监管标准并有效管理财务风险。",
    "rating": 9.2,
    "rating_explanation": "高重要性评级反映了风险管理部门和法律合规部门在确保安然遵守财务和法律法规方面的关键作用，这对维护公司诚信和运营稳定性至关重要。",
    "findings": [
        {
            "summary": "风险管理运营范围",
            "explanation": "安然风险管理部在识别、评估和缓解财务风险方面发挥核心作用。自2000年初实施的主动策略有效防范财务隐患，确保持续符合不断变化的市场法规。高效的风险管理不仅预防财务异常，更为公司战略决策提供支持。\n\n[数据：来源(2,3)，日期范围((2000,01,01),(2000,07,12))]"
        },
        {
            "summary": "法律合规与公司治理",
            "explanation": "法律合规部确保安然所有运营符合监管机构制定的法律标准。自2000年第二季度起重点加强的公司治理与合同管理，对维护企业声誉和运营合法性（特别是复杂合同管理）具有决定性作用。其工作体现了对高标准法律规范和道德实践的坚守。\n\n[数据：来源(5)，日期范围((2000,04,01),(2000,07,12))]"
        },
        {
            "summary": "跨部门合规协作",
            "explanation": "风险管理与法律合规部门自2000年第二季度建立的协作机制，确保风险缓释策略符合法律要求，且合规措施兼顾财务风险。这种协同效应对于整体治理至关重要，成功将风险管理与合规战略整合。该阶段强化的跨部门合作在使公司战略符合监管要求方面发挥关键作用。\n\n[数据：来源(9)，日期范围((2000,04,01),(2000,07,12))]"
        }
    ],
    "date_range": ["2000-01-01", "2000-07-12"]
}

# Real Data

Use the following text for your answer. Do not make anything up in your answer.

Text:
{input_text}

Output:


# important note
<report_title><executive_summary><rating_explanation><insight_summary><insight_explanation> must be in Chinese.
你生成的标题、总结和发现必须是中文输出，但可以保留英文专有名词。
"""

