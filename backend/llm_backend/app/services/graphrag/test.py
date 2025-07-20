import pandas as pd
# 使用绝对路径读取 Parquet 文件
df_documents = pd.read_parquet('E:/project/must-find-job/backend/llm_backend/app/services/graphrag/output/entities.parquet') # 替换为实际路径
df_text_units = pd.read_parquet('E:/project/must-find-job/backend/llm_backend/app/services/graphrag/output/relationships.parquet') # 替换为实际路径
df_commits = pd.read_parquet('E:/project/must-find-job/backend/llm_backend/app/services/graphrag/output/communities.parquet') # 替换为实际路径
# from tabulate import tabulate
# ''' 其中，headers='keys' 表示使用列名作为表头，tablefmt='pretty' 表示使用 pretty 格式化输出，
# showindex=False 表示不显示行索引，stralign='left' 表示左对齐，maxcolwidths=[20, 20, 20, 20,
# 20] 表示每列的最大宽度为20'''
# print(tabulate(df_documents, headers='keys', tablefmt='pretty', showindex=False,
# stralign='left', maxcolwidths=[20, 20, 20, 20, 20]))

df_documents.to_csv('entities_documents.csv', index=False, encoding='utf-8')
df_text_units.to_csv('relationships_text_units.csv', index=False, encoding='utf-8')
df_commits.to_csv('communities_commits.csv', index=False, encoding='utf-8')
