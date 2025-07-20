# 模拟面试功能实现文档

## 一、 功能概述

模拟面试功能旨在为用户提供一个高度仿真的面试环境。它利用大语言模型（LLM）作为AI面试官，通过语音识别（STT）和语音合成（TTS）技术，实现与用户的实时语音对话。面试结束后，系统会自动生成一份包含多维度评估和改进建议的专业面试报告。

该功能主要包含以下几个核心部分：

1.  **两种面试模式**：
    *   **练习模式**：针对特定岗位和简历生成一组固定的面试题，用户可以逐题进行练习。
    *   **模拟模式**：模拟真实的面试流程，AI面试官会根据用户的回答进行连续、动态的追问。
2.  **语音交互**：用户通过麦克风录制回答，系统将语音转换为文本；AI面试官的回复则通过语音合成播放出来。
3.  **自动化报告**：面试结束后，系统会整合所有问答记录，调用大模型生成一份结构化的面试评估报告。
4.  **报告管理**：用户可以随时查看、管理自己所有的历史面试报告。

## 二、 技术架构

本功能采用前后端分离的架构。

*   **前端**：使用 Next.js 和 React 构建，负责用户界面的展示和交互逻辑。
*   **后端**：使用 FastAPI (Python) 构建，负责处理业务逻辑、数据库交互以及与第三方AI服务的集成。
*   **数据库**：使用 SQLAlchemy 操作关系型数据库，存储用户、岗位、面试会话和报告等数据。
*   **AI 服务**：
    *   **大语言模型 (LLM)**：用于生成面试问题、进行智能对话以及生成面试报告。
    *   **语音识别 (STT)**：将用户的语音回答转换为文本。
    *   **语音合成 (TTS)**：将AI面试官的文本回复转换为语音。

## 三、 核心流程详解

### 1. 面试准备阶段

**前端 (`MockInterviewDialog.tsx`)**

1.  用户在岗位详情页点击“模拟面试”，弹出 `MockInterviewDialog` 对话框。
2.  对话框初始化时，会调用 `getResumes()` API (`/api/v1/user/resumes/`) 获取当前用户的简历列表。
3.  用户选择一种面试模式（练习/模拟）和一份用于本次面试的简历。

**后端 (`interview.py`)**

*   `getResumes()` 背后是用户服务，从数据库中查询并返回该用户的简历信息。

### 2. 面试开始阶段

**前端 (`MockInterviewDialog.tsx`)**

1.  用户点击“开始面试”按钮。
2.  **如果选择练习模式**：
    *   调用 `getFixedQuestions(jobId, resumeId)` API (`/api/v1/interview/fixed-questions`)。
    *   获取到问题列表后，进入练习界面，逐题展示。
3.  **如果选择模拟模式**：
    *   调用 `startMockInterview(jobId, resumeId)` API (`/api/v1/interview/mock-interview/start`)。
    *   API成功返回后，会获得 `session_id` 和第一个问题（通常是“请做一下自我介绍”）的文本及音频URL。
    *   前端保存 `session_id`，播放第一个问题的音频，并进入模拟面试交互界面。

**后端 (`interview.py`)**

1.  **`GET /fixed-questions`**
    *   接收 `job_id` 和 `resume_id`。
    *   从数据库验证岗位信息。
    *   下载并提取简历中的文本内容。
    *   将简历文本和岗位描述（JD）组合成一个 prompt。
    *   调用LLM服务（`generate_interview_questions`），生成一系列面试问题并返回。

2.  **`POST /mock-interview/start`**
    *   接收 `job_id` 和 `resume_id`。
    *   验证岗位信息，提取简历文本，构建面试的初始上下文（Context），包含简历和JD的关键信息。
    *   在 `InterviewSession` 表中创建一条新的会话记录，状态为 `ongoing`，并生成一个唯一的 `session_id`。
    *   设置初始问题为“请做一下自我介绍”，并将其存入会话记录的 `last_question` 字段。
    *   调用TTS服务（`text_to_speech`），将初始问题文本转换为 `.mp3` 音频文件，保存在以 `session_id` 命名的专属目录下。
    *   返回 `session_id`、问题文本和该音频文件的URL。

### 3. 面试交互阶段 (仅模拟模式)

**前端 (`MockInterviewDialog.tsx`)**

1.  用户听完AI的问题后，点击“回答”按钮开始录音。
2.  前端使用 `MediaRecorder` API 捕获麦克风的音频流，并显示录音时长和动画效果。
3.  用户点击“停止”按钮结束录音。
4.  `MediaRecorder` 将录制的音频数据打包成一个 `Blob` 对象（格式通常为 `audio/webm`）。
5.  前端立即调用 `submitMockInterviewAnswer(sessionId, audioBlob)` API (`/api/v1/interview/mock-interview/answer`)，将 `session_id` 和音频文件一并提交。
6.  在等待后端响应时，界面会显示“正在识别您的回答...”等提示。
7.  收到后端响应后，更新对话界面：
    *   将用户回答的识别文本显示出来。
    *   显示AI面试官的新问题。
    *   自动播放AI新问题的音频。
8.  循环此过程，直到用户主动结束面试。

**后端 (`interview.py`)**

1.  **`POST /mock-interview/answer`**
    *   接收 `session_id` 和用户上传的音频文件。
    *   验证 `session_id` 对应的会话是否存在且状态为 `ongoing`。
    *   **音频处理**：
        *   将前端上传的 `webm` 格式音频保存为临时文件。
        *   使用 `pydub` 库将其转换为STT服务要求的特定格式（如16k采样率、16bit位深、单声道的 `.pcm` 原始音频）。
    *   **语音识别**：
        *   调用STT服务（`SparkSTTService`），将处理后的音频文件转换为文本，得到 `user_text`。
    *   **LLM交互**：
        *   从数据库加载当前会话的 `text_context` 和最近几轮的 `interview_log`。
        *   将 `user_text` 作为新的用户输入，与上下文和历史记录一同发送给LLM服务（`get_response`），获取AI面试官的回复 `output_text`。
    *   **数据库更新**：
        *   将上一轮的问题、用户的回答 `user_text` 和时间戳作为一个新的条目，追加到会话的 `interview_log` (JSON字段) 中。
        *   更新会话的 `last_question` 为AI的新回复 `output_text`。
        *   提交数据库事务。
    *   **语音合成**：
        *   调用TTS服务（`text_to_speech`），将 `output_text` 转换为 `.mp3` 音频文件。
    *   **返回响应**：
        *   将用户的识别文本 `user_text`、AI的回复文本 `output_text` 和新生成的音频URL返回给前端。

### 4. 面试结束与报告生成阶段

**前端 (`MockInterviewDialog.tsx`)**

1.  用户点击“结束面试”按钮。
2.  调用 `endMockInterview(sessionId)` API (`/api/v1/interview/mock-interview/end`)。
3.  显示面试完成的祝贺页面，并提示用户稍后可以在报告中心查看报告。

**后端 (`interview.py`)**

1.  **`POST /mock-interview/end`**
    *   接收 `session_id`。
    *   验证会话存在性。
    *   **生成报告**：
        *   调用 `generate_report_from_log` 函数，传入该会话完整的 `interview_log`。
    *   **保存报告**：
        *   在 `InterviewReport` 表中创建一条新记录，包含会话ID、问答日志（JSON）和生成的报告内容 `report_content`。
    *   **更新会话状态**：
        *   将 `InterviewSession` 表中对应会话的状态更新为 `finished`。
    *   **清理资源**：
        *   删除本次会话产生的所有临时音频文件和目录。
    *   提交数据库事务，并向前端返回成功消息。

**报告生成服务 (`generate_report.py`)**

1.  **`generate_report_from_log`**
    *   接收 `interview_log` (问答记录列表)。
    *   将问答记录格式化为一段清晰的文本。
    *   构造一个精心设计的 prompt，要求LLM扮演专业面试官的角色，从“总体表现”、“维度分析”（包含打分）、“对答拆解”和“综合建议”四个方面对问答内容进行分析，并生成一份中文报告。
    *   调用LLM服务（`get_response`）获取生成的报告内容。
    *   返回格式化后的报告字符串。

## 四、 数据模型

-   **`InterviewSession`**: 存储每一次面试会话的信息。
    -   `id`: 主键
    -   `session_id`: 唯一的会话标识符 (UUID)
    -   `user_id`, `job_id`, `resume_id`: 关联外键
    -   `status`: 会话状态 (`ongoing`, `finished`)
    -   `text_context`: 面试初始上下文 (JSON)
    -   `interview_log`: 完整的问答记录 (JSON)
    -   `last_question`: AI提出的最后一个问题
-   **`InterviewReport`**: 存储生成的面试报告。
    -   `id`: 主键
    -   `interview_id`: 关联到 `InterviewSession`
    -   `content`: Markdown格式的报告内容
    -   `qa_json`: 报告所基于的问答记录快照 (JSON)

## 五、 总结

该模拟面试功能通过前后端的紧密协作和对多种AI服务的智能编排，为用户提供了一个闭环的、富有价值的求职准备工具。整个流程设计清晰，状态管理明确，具有良好的可扩展性。
