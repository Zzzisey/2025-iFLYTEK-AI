创建环境
conda env create -f environment.yml
或 pip install -r requirements.txt
建议直接对着ASR-LLM-TTS\15_interview_simulation_HR.py安装缺少的库，我的requirements.txt里冗杂库有点多

------------------------------------------------------------------------------------------------------
读取简历、和大模型一问一答模拟面试👇
python 15_interview_simulation_HR.py

面试后的问答记录json保存在👇
interview_log

面试报告生成👇 保存在interview_report
generate_report.py

最近的测下来感觉有个问题可能需要优化
1. 现在的逻辑用是检测到新的有效音的时候（根据分贝、波形之类的判断），会打断大模型发声（一开始感觉一定要听完的话会有点坐牢）
所以有时候可能会被环境音打断
或许可以改成不会被打断，然后在“b”的一声之后再让用户说话？（挺多机考就是这样的逻辑）

------------------------------------------------------------------------------------------------------

大模型根据JD和简历一次性生成8个问题👇
python 15_fixed_questions.py


根据JD给出简历优化的建议👇
python 15_optimize_resume_by_jd.py

提取JD信息保存成结构化json👇
15_extract_job_info.py

这部分的记录都保存在
ASR-LLM-TTS\fixed_questions
    --JD(用户输入的)
    --job_info_json
    --questions
    --suggestions

------------------------------------------------------------------------------------------------------