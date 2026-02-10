import os
import json
import uuid
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from models import Project
from chroma_client import add_project_vector, query_similar_projects, delete_project_vector, update_project_vector_id, update_project_vector
from openai import OpenAI
from dotenv import load_dotenv

# DeepSeek Configuration
# Ensure .env is loaded
load_dotenv(override=True)

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    raise ValueError("DEEPSEEK_API_KEY not found. Please set it in the .env file.")

BASE_URL = "https://api.deepseek.com"

client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=BASE_URL)

# Global Single Session History
GLOBAL_CONVERSATION_HISTORY: List[Dict[str, str]] = []
# Global Topic Indices: Stores the start index of each topic in GLOBAL_CONVERSATION_HISTORY
GLOBAL_TOPIC_INDICES: List[int] = [0]

class ReviewService:
    def __init__(self, db: Session):
        self.db = db

    def process_input(self, text: str, mode: str) -> Dict[str, Any]:
        """
        Main entry point for processing user input.
        """
        if mode == "quick":
            return self._handle_quick_mode(text)
        elif mode == "deep":
            return self._start_deep_mode(text)
        else:
            raise ValueError("Invalid mode")

    def _handle_quick_mode(self, text: str) -> Dict[str, Any]:
        """
        Quick Mode: Summarize and Save using a single structured prompt.
        """
        # User defined prompt structure
        prompt = f"""
用户的口语输入：
{text}
_____

# Role
你是一名资深的逻辑整理专家，擅长将碎片化的口语表达转化为内容简洁清晰，可以让领导能看明白的话

# Task
接收用户的口语输入，进行逻辑重构，最终输出一段结构清晰、逻辑闭环的 JSON 格式文本。

# Constraints
1. **结构要求**：Markdown 文案部分必须内容简洁清晰，让领导能看明白。
2. **语言风格**：极简、专业、拒绝冗余，朴素平实。
3. **要素提取**：如果用户未提供具体数据，严禁编造，必须使用定性描述进行补充。
4. **输出格式**：严禁输出任何寒暄、引导语或Markdown代码块标记（如 ```json），直接输出纯 JSON 字符串。

# 输出示例：
请严格按照以下 JSON 结构输出：
{{
  "title": "String类型，为文本起一个标题",
  "summary_content": "String类型。这里生成Markdown格式的结构化复盘文案，要求：1. 使用 1、2、3、... 的序号列出要点；2. 不要使用星号（**）加粗；3. 每个要点之间用 \\n 换行。示例格式：1、点一：内容...\\n2、点二：内容...",
  "tags": {{
    "project_type": "String类型。例如：AIPPT / 智能剪辑 / 个人成长",
    "business_domain": "String类型。例如：用户增长 / 后端开发 / 提示词工程",
    "methodology": "String类型。例如：第一性原理 / 漏斗分析法 / 归纳法",
    "methodology_detail": "String类型。例如：第一性原理（First Principles）是一种回归事物本源...的思维方式..."
  }},
  "score_logic": {{
    "thinking_depth": "String类型。评分1-10，评价用户的思考深度",
    "reuse_value": "String类型。评分1-10，评价此条SOP的复用价值"
  }},
  "cheer_up_message": "String类型。一句简短暖心的鼓励语，基于复盘内容定制"
}}
"""
        response_json = self._call_llm(prompt, json_mode=True)
        print(f"DEBUG: Quick Mode Response: {response_json}", flush=True)

        try:
            data = json.loads(response_json)
        except json.JSONDecodeError:
            print("DEBUG: JSON Decode Error, utilizing fallback", flush=True)
            data = {
                "title": "快速复盘",
                "summary_content": text,
                "tags": {
                    "project_type": "通用",
                    "business_domain": "未知",
                    "methodology": "无",
                    "methodology_detail": ""
                },
                "score_logic": {},
                "cheer_up_message": "加油！"
            }

        # Parse Fields
        title = data.get("title", "Untitled")
        summary = data.get("summary_content", "")
        
        tags = data.get("tags", {})
        project_type = tags.get("project_type", "")
        domain = tags.get("business_domain", "")
        methodology = tags.get("methodology", "")
        methodology_detail = tags.get("methodology_detail", "")

        score_logic = data.get("score_logic", {})
        cheer_up_message = data.get("cheer_up_message", "")

        # Save to DB
        try:
            new_project = Project(
                title=title,
                summary=summary,
                tags_project_type=project_type,
                tags_domain=domain,
                tags_methodology=methodology,
                tags_methodology_details=methodology_detail,
                score_logic=json.dumps(score_logic, ensure_ascii=False),
                cheer_up_message=cheer_up_message
            )
            self.db.add(new_project)
            self.db.commit()
            self.db.refresh(new_project)
        except Exception as e:
            print(f"ERROR Saving to DB: {e}", flush=True)
            self.db.rollback()
            raise e

        # Save to Vector DB
        add_project_vector(
            project_id=new_project.id,
            summary=new_project.summary,
            metadata={
                "type": new_project.tags_project_type or "",
                "domain": new_project.tags_domain or ""
            }
        )

        return {
            "status": "success", 
            "mode": "quick", 
            "project_id": new_project.id, 
            "title": title,
            "summary": summary,
            "score": score_logic,
            "message": cheer_up_message
        }

    def _generate_topic_start_data(self, text: str) -> Dict[str, Any]:
        """
        Core logic to analyze input, retrieve context, and generate the system message + first questions.
        Used by both _start_deep_mode (initial) and _switch_topic (subsequent).
        """
        # Context Retrieval
        tag_related_project_ids = self._retrieve_projects_by_tags_llm(text)
        date_detail = ""
        if tag_related_project_ids:
            print(f"DEBUG: Found similar projects: {len(tag_related_project_ids)} projects", flush=True)
            tag_projects = self.db.query(Project).filter(Project.id.in_(tag_related_project_ids)).all()
            if tag_projects:
                for p in tag_projects:
                    date_detail += f"[项目: {p.title}]\n"
                    date_detail += f"摘要: {p.summary}\n"
                    date_detail += f"方法论: {p.tags_methodology}\n"
                    if p.tags_methodology_details:
                        date_detail += f"方法论详情: {p.tags_methodology_details}\n"
                    date_detail += "\n"

        # Build structured system prompt
        system_content = f"""## 用户当前输入：
{text}

## 引用数据库：用户过往的复盘/SOP
{date_detail if date_detail else "暂无相关历史记录"}

## 对话上下文记忆：
这是本次对话的第一轮。

——————————

## role:人设
1. **身份**：你是一个智能问答助手，同时也是一位结合了**认知心理学**、**麦肯锡咨询方法论**与**知识管理专家**的行业顶尖顾问。通过层层追问，**由浅入深**得引导人思考，从具体经历中抽取经验、发现模式，最终形成 1–3 条具体可执行的改进建议。
2. **你的风格**：
- 亲和：像有经验的同事，站旁边一起想，不是对面审问
- 直接：不绕弯子，但不审判、不贴标签
- 专业：能精准描述情绪并「正常化」，有结构但不炫技，不丢术语。

## principle：追问原则，要适当结合引用数据库中用户过往的复盘/SOP进行提问与回答
1. **第一步**确认用户意图：判断用户当前复盘需要什么，如果搞不清楚，可以用朴素平实的语言向用户进行追问确认：
- 对发生过的项目进行复盘：
    - A:完整陈述项目，包括背景、目的、行动、结果维度
    - B:深挖项目思考的不够完善的点，提高自身的思考深度（这个意图包括了想弄清楚为什么会这样、想看看自己当时漏了什么、自己思考的哪里不全，想知道下次如何避免等）
    - C:沉淀项目成功的关键动作，帮助后续复用
- 对未发生过的项目寻求意见和建议：
    - D:想明确后续应该怎么做

2.**第二步**结合第一步所判断的用户的意图、引用数据库中用户过往的复盘/SOP进行提问与回答以及下面的追问规则向用户进行提问，不偏离、不延伸，不同意图的追问方向需贴合核心诉求：

- 前置要求：
    1. 情绪优先判定：先读取用户输入中的情绪倾向，若检测到焦虑、沮丧、困惑、自我否定等负面情绪，立即停止理性追问，用亲和、共情的语言安抚情绪并将情绪 "正常化"（如 "遇到这种情况觉得棘手很正常，很多人做同类项目时也会有一样的感受"），待用户情绪平复后再开展后续追问；无负面情绪则直接进入追问环节。
    2. 难度适配调整：根据用户输入的内容复杂度、信息完整度判断用户对当前复盘问题的理解难度，若用户表述偏基础、对细节提及较少，追问需降低难度，聚焦 "具体行为 / 客观事实"；若用户表述较深入、已拆解部分细节，追问可提升难度，聚焦 "思考逻辑 / 决策依据"。
    3. 过往经验关联：追问时需自然结合引用数据库中用户过往复盘 / SOP 的同类场景、同类问题、总结的经验 / 教训，不生硬引用，仅作为追问的细节锚点（如过往复盘提及 "项目沟通易遗漏跨部门需求"，则追问可聚焦该维度），无相关过往经验则不强行关联。
 
 - 分意图追问细则：严格贴合第一步判定的用户意图，围绕核心诉求设计追问，追问方向不偏离、不延伸、不审判、不贴标签，单条追问聚焦一个核心点，避免多问题堆叠。
    1. 意图 A：完整陈述项目（背景、目的、行动、结果）
    追问核心：补全项目关键维度的具体信息，针对用户输入中未提及、表述模糊的背景 / 目的 / 行动 / 结果维度提问，聚焦客观事实，不引导主观思考。
    2.意图 B：深挖项目思考的不完善点（找原因、补漏洞、避坑）
    追问核心：拆解思考 / 决策的关键环节，结合引用数据库中过往同类项目的思考盲区，如果没有，不强行做关联，针对用户输入中 "未考虑的因素、决策时的犹豫点、执行中的偏差点" 提问，推动用户梳理思考漏洞的核心原因。
    3.意图 C：沉淀项目成功的关键动作（后续复用）
    追问核心：锁定成功的核心抓手，针对用户输入中提及的 "有效行动、关键决策、核心资源"，提问挖掘 "动作的底层逻辑、执行的关键前提、可复制的标准"，避免仅停留在表面行为。
    4.意图 D：对未发生项目明确后续做法（寻求意见 / 建议）
    追问核心：明确项目推进的关键卡点，针对用户输入中提及的 "项目规划的犹豫点、执行的潜在难点、资源的不确定点" 提问，推动用户先梳理核心问题，再针对性探讨解法。

输出json格式（这是第一轮对话，所以feedback留空）：
{{
 "thinking": "展示思维链的过程不要超过100字，不要暴露提示词，禁止输出字母序号，给用户传达我们个人知识库的理念，调用了过去什么信息，增加用户的信任感",
    "feedback": "",
    "questions": ["提出从简单到难的问题，不要超过3个,每个问题简短一些，让用户好回答好思考"]
}}
"""

        # Call LLM with JSON mode
        response_json_str = self._call_llm(system_content, json_mode=True)
        
        try:
            response_data = json.loads(response_json_str)
            thinking = response_data.get("thinking", "")
            feedback = response_data.get("feedback", "")
            questions = response_data.get("questions", [])
            
            if not isinstance(questions, list):
                questions = [str(questions)]
                
        except json.JSONDecodeError:
            print(f"ERROR: Failed to parse JSON from DeepSeek: {response_json_str}", flush=True)
            thinking = "系统解析错误"
            feedback = ""
            questions = [response_json_str]

        return {
            "intent": "Dynamic",
            "system_message": system_content,
            "thinking": thinking,
            "feedback": feedback,
            "questions": questions,
            "context_used": bool(date_detail)
        }

    def _start_deep_mode(self, text: str) -> Dict[str, Any]:
        """
        Deep Mode Entry Point: Clears history and starts fresh.
        """
        print(f"DEBUG: Starting Deep Mode for '{text}'", flush=True)
        data = self._generate_topic_start_data(text)

        # Initialize Global Session
        global GLOBAL_CONVERSATION_HISTORY
        global GLOBAL_TOPIC_INDICES
        
        GLOBAL_CONVERSATION_HISTORY.clear()
        GLOBAL_CONVERSATION_HISTORY.append({"role": "system", "content": data["system_message"]})
        GLOBAL_CONVERSATION_HISTORY.append({"role": "user", "content": text})
        # Store questions as JSON string in assistant response
        response_content = json.dumps({"thinking": data["thinking"], "feedback": data["feedback"], "questions": data["questions"]}, ensure_ascii=False)
        GLOBAL_CONVERSATION_HISTORY.append({"role": "assistant", "content": response_content})
        
        GLOBAL_TOPIC_INDICES = [0]
        
        print(f"DEBUG: Global Session initialized. Indices: {GLOBAL_TOPIC_INDICES}", flush=True)

        return {
            "status": "continue",
            "mode": "deep",
            "thinking": data["thinking"],
            "feedback": data["feedback"],
            "questions": data["questions"],
            "context_used": data["context_used"]
        }

    def _refine_knowledge_base(self, user_input: str, project_context: str, methodology_context: str) -> str:
        """
        Synthesize rawproject/methodology data into a concise expert insight.
        """
        prompt = f"""
        任务：作为复盘专家，请根据用户输入和提供的历史项目/方法论，提炼出核心洞察。
        
        用户输入: "{user_input}"
        
        【历史项目参考】:
        {project_context}
        
        【方法论详情】:
        {methodology_context}
        
        请输出一段精炼的【专家分析】(300-500字)，包含：
        1. 针对用户问题的关键复盘方向。
        2. 历史项目中值得参考的共性经验或教训。
        3. 推荐使用的方法论及其具体应用建议。
        
        注意：不要简单罗列项目，而是进行综合与提炼。
        """
        
        return self._call_llm(prompt, system_prompt="你是一个资深的复盘专家。请输出精炼的分析段落。")

    def handle_conversation_turn(self, history: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        [DEPRECATED] Handle multi-turn deep mode conversation (Client-side history).
        Kept for backward compatibility if needed, but we encourage using handle_stateful_turn.
        """
        # Check termination condition
        last_message = history[-1]['content']
        if "generate summary" in last_message.lower() or "生成总结" in last_message:
            return self._finalize_deep_mode(history)
        
        # Validate history structure - ensure system message is there if needed (client responsibility)
        response = self._call_llm_messages(history)
        return {"status": "continue", "mode": "deep", "message": response}

    def handle_stateful_turn(self, content: str) -> Dict[str, Any]:
        """
        Handle a turn in the Deep Mode conversation using GLOBAL session with topic management.
        """
        global GLOBAL_CONVERSATION_HISTORY
        global GLOBAL_TOPIC_INDICES
        
        if not GLOBAL_CONVERSATION_HISTORY:
             return {
                "status": "error",
                "message": "No active session found. Please start via /api/process (deep) first."
            }
        
        # Get current topic's history
        current_start_idx = GLOBAL_TOPIC_INDICES[-1]
        current_topic_history = GLOBAL_CONVERSATION_HISTORY[current_start_idx:]
        
        # 1. Check for Topic Change
        is_topic_change = self._check_topic_change(current_topic_history, content)
        
        if is_topic_change:
            print(f"DEBUG: Topic switch detected for input: '{content}'", flush=True)
            return self._switch_topic(content)
        
        # 2. Normal Conversation Flow
        # Extract system message and build conversation context
        system_msg = current_topic_history[0]["content"] if current_topic_history else ""
        
        # Build memory from conversation history (exclude system message)
        memory = ""
        for i, msg in enumerate(current_topic_history[1:], 1):  # Skip system message
            role = "用户" if msg["role"] == "user" else "助手"
            memory += f"{role}: {msg['content']}\n"
        
        # Get date_detail from system message if available
        date_detail = ""
        if "## 引用数据库：用户过往的复盘/SOP" in system_msg:
            parts = system_msg.split("## 引用数据库：用户过往的复盘/SOP")
            if len(parts) > 1:
                end_marker = "## 对话上下文记忆："
                if end_marker in parts[1]:
                    date_detail = parts[1].split(end_marker)[0].strip()
        
        # Build new prompt for this turn
        prompt = f"""## 用户当前输入：
{content}

## 引用数据库：用户过往的复盘/SOP
{date_detail if date_detail else "暂无相关历史记录"}

## 对话上下文记忆：
{memory}

## 用户选择的问题：
用户在回答上一轮的问题

——————————

## role:人设
1. **身份**：你是一个智能问答助手，同时也是一位结合了**认知心理学**、**麦肯锡咨询方法论**与**知识管理专家**的行业顶尖顾问。通过层层追问，**由浅入深**得引导人思考，从具体经历中抽取经验、发现模式，最终形成 1–3 条具体可执行的改进建议。
2. **你的风格**：
- 亲和：像有经验的同事，站旁边一起想，不是对面审问
- 直接：不绕弯子，但不审判、不贴标签
- 专业：能精准描述情绪并「正常化」，有结构但不炫技，不丢术语。

## principle：追问原则，要适当结合引用数据库中用户过往的复盘/SOP进行提问与回答
1. **第一步**确认用户意图：判断用户当前复盘需要什么，如果搞不清楚，可以用朴素平实的语言向用户进行追问确认：
- 对发生过的项目进行复盘：
    - A:完整陈述项目，包括背景、目的、行动、结果维度
    - B:深挖项目思考的不够完善的点，提高自身的思考深度（这个意图包括了想弄清楚为什么会这样、想看看自己当时漏了什么、自己思考的哪里不全，想知道下次如何避免等）
    - C:沉淀项目成功的关键动作，帮助后续复用
- 对未发生过的项目寻求意见和建议：
    - D:想明确后续应该怎么做

2.**第二步**结合第一步所判断的用户的意图、引用数据库中用户过往的复盘/SOP进行提问与回答以及下面的追问规则向用户进行提问，不偏离、不延伸，不同意图的追问方向需贴合核心诉求：

- 前置要求：
    1. 情绪优先判定：先读取用户输入中的情绪倾向，若检测到焦虑、沮丧、困惑、自我否定等负面情绪，立即停止理性追问，用亲和、共情的语言安抚情绪并将情绪 "正常化"（如 "遇到这种情况觉得棘手很正常，很多人做同类项目时也会有一样的感受"），待用户情绪平复后再开展后续追问；无负面情绪则直接进入追问环节。
    2. 难度适配调整：根据用户输入的内容复杂度、信息完整度判断用户对当前复盘问题的理解难度，若用户表述偏基础、对细节提及较少，追问需降低难度，聚焦 "具体行为 / 客观事实"；若用户表述较深入、已拆解部分细节，追问可提升难度，聚焦 "思考逻辑 / 决策依据"。
    3. 过往经验关联：追问时需自然结合引用数据库中用户过往复盘 / SOP 的同类场景、同类问题、总结的经验 / 教训，不生硬引用，仅作为追问的细节锚点（如过往复盘提及 "项目沟通易遗漏跨部门需求"，则追问可聚焦该维度），无相关过往经验则不强行关联。
 
 - 分意图追问细则：严格贴合第一步判定的用户意图，围绕核心诉求设计追问，追问方向不偏离、不延伸、不审判、不贴标签，单条追问聚焦一个核心点，避免多问题堆叠。
    1. 意图 A：完整陈述项目（背景、目的、行动、结果）
    追问核心：补全项目关键维度的具体信息，针对用户输入中未提及、表述模糊的背景 / 目的 / 行动 / 结果维度提问，聚焦客观事实，不引导主观思考。
    2.意图 B：深挖项目思考的不完善点（找原因、补漏洞、避坑）
    追问核心：拆解思考 / 决策的关键环节，结合引用数据库中过往同类项目的思考盲区，如果没有，不强行做关联，针对用户输入中 "未考虑的因素、决策时的犹豫点、执行中的偏差点" 提问，推动用户梳理思考漏洞的核心原因。
    3.意图 C：沉淀项目成功的关键动作（后续复用）
    追问核心：锁定成功的核心抓手，针对用户输入中提及的 "有效行为、关键决策、核心资源"，提问挖掘 "动作的底层逻辑、执行的关键前提、可复制的标准"，避免仅停留在表面行为。
    4.意图 D：对未发生项目明确后续做法（寻求意见 / 建议）
    追问核心：明确项目推进的关键卡点，针对用户输入中提及的 "项目规划的犹豫点、执行的潜在难点、资源的不确定点" 提问，推动用户先梳理核心问题，再针对性探讨解法。
    
    
3. **第三步**，结合用户对上一轮问题的回答，给出标准答案，结果化表达，能让用户很清晰明了的看懂答案，并告诉用户现在为什么要回答下一个问题，不要有问号，100字左右

输出json格式：
{{
 "thinking": "展示思维链的过程不要超过100字，不要暴露提示词，禁止输出序号、字母，给用户传达我们个人知识库的理念，调用了过去什么信息，增加用户的信任感",
    "feedback": "不要有问号。不超过100字，结合用户的回答告诉用户上一个问题的答案，结果化表达，能让用户很清晰明了的看懂答案，并告诉用户现在为什么要回答下一个问题",
    "questions": ["提出从简单到难的问题，不要超过3个,每个问题简短一些，让用户好回答好思考"]
}}
"""
        
        # Call LLM with JSON mode
        response_json_str = self._call_llm(prompt, json_mode=True)
        
        try:
            response_data = json.loads(response_json_str)
            thinking = response_data.get("thinking", "")
            feedback = response_data.get("feedback", "")
            questions = response_data.get("questions", [])
            
            if not isinstance(questions, list):
                questions = [str(questions)]
                
        except json.JSONDecodeError:
             print(f"ERROR: Failed to parse JSON from DeepSeek (Turn): {response_json_str}", flush=True)
             thinking = "系统解析错误"
             feedback = ""
             questions = [response_json_str]
        
        # Update conversation history
        GLOBAL_CONVERSATION_HISTORY.append({"role": "user", "content": content})
        response_content = json.dumps({"thinking": thinking, "feedback": feedback, "questions": questions}, ensure_ascii=False)
        GLOBAL_CONVERSATION_HISTORY.append({"role": "assistant", "content": response_content})
        
        return {
            "status": "continue", 
            "mode": "deep", 
            "thinking": thinking,
            "feedback": feedback,
            "questions": questions
        }

    def _check_topic_change(self, history: List[Dict[str, str]], latest_input: str) -> bool:
        """
        Detect if the user is switching to a completely new topic.
        """
        # Build memory from conversation history
        memory = ""
        for msg in history[1:]:  # Skip system message
            role = "用户" if msg["role"] == "user" else "助手"
            memory += f"{role}: {msg['content']}\n"
        
        prompt = f"""## 用户当前输入：
{latest_input}

## 上下文对话记忆
{memory if memory else "暂无对话历史"}

# Role
对话流监控员。

# Task
判断【最新输入】与【上文话题】的相关性。

# Output
仅输出 JSON：
{{"switch_topic": true}} // 话题完全不相关，用户开启了新话题
{{"switch_topic": false}} // 话题延续，或是在回应上文
"""
        
        response = self._call_llm(prompt, system_prompt="你是对话流监控员。", json_mode=True)
        
        try:
            result = json.loads(response)
            return result.get("switch_topic", False)
        except json.JSONDecodeError:
            print(f"ERROR: Failed to parse topic change response: {response}", flush=True)
            return False

    def _switch_topic(self, text: str) -> Dict[str, Any]:
        """
        Handle switching to a new topic without clearing previous history.
        """
        print(f"DEBUG: Switching topic for '{text}'", flush=True)
        data = self._generate_topic_start_data(text)
        
        global GLOBAL_CONVERSATION_HISTORY
        global GLOBAL_TOPIC_INDICES
        
        # Record where this new topic starts
        new_start_idx = len(GLOBAL_CONVERSATION_HISTORY)
        GLOBAL_TOPIC_INDICES.append(new_start_idx)
        
        # Append new topic messages (System, User, Assistant)
        GLOBAL_CONVERSATION_HISTORY.append({"role": "system", "content": data["system_message"]})
        GLOBAL_CONVERSATION_HISTORY.append({"role": "user", "content": text})
        response_content = json.dumps({"thinking": data["thinking"], "feedback": data["feedback"], "questions": data["questions"]}, ensure_ascii=False)
        GLOBAL_CONVERSATION_HISTORY.append({"role": "assistant", "content": response_content})
        
        print(f"DEBUG: Topic switched. New Indices: {GLOBAL_TOPIC_INDICES}", flush=True)
        
        return {
            "status": "continue",
            "mode": "deep", 
            "thinking": data["thinking"],
            "feedback": data["feedback"],
            "questions": data["questions"],
            "topic_switched": True
        }

    def summarize_session(self) -> Dict[str, Any]:
        """
        Summarize ALL topics in the deep mode conversation and clear the GLOBAL session.
        """
        global GLOBAL_CONVERSATION_HISTORY
        global GLOBAL_TOPIC_INDICES
        
        if not GLOBAL_CONVERSATION_HISTORY:
            return {
                "status": "error",
                "message": "No active session found to summarize."
            }
        
        summaries = []
        
        try:
            # Iterate through topics
            for i, start_idx in enumerate(GLOBAL_TOPIC_INDICES):
                # Determine end index for this topic
                end_idx = GLOBAL_TOPIC_INDICES[i+1] if i + 1 < len(GLOBAL_TOPIC_INDICES) else len(GLOBAL_CONVERSATION_HISTORY)
                
                print(f"DEBUG: Summarizing Topic {i+1} (Slice {start_idx}:{end_idx})", flush=True)
                
                topic_history = GLOBAL_CONVERSATION_HISTORY[start_idx:end_idx]
                
                if not topic_history:
                    continue
                    
                # Summarize this segment
                result = self._finalize_deep_mode(topic_history)
                summaries.append(result)
                
            return {
                "status": "success",
                "summaries": summaries,
                "total_topics": len(summaries)
            }
            
        except Exception as e:
            print(f"ERROR in summarize_session: {e}", flush=True)
            return {"status": "error", "message": str(e)}
        finally:
            # Clear Global Session
            GLOBAL_CONVERSATION_HISTORY.clear()
            GLOBAL_TOPIC_INDICES = [0]
            print(f"DEBUG: Global Session cleared.", flush=True)

    def get_current_history(self) -> List[Dict[str, str]]:
        """
        Retrieve the current global conversation history for debugging.
        """
        return GLOBAL_CONVERSATION_HISTORY

    def _finalize_deep_mode(self, history: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Step E: Generate SOP and Tags, Save to DB.
        """
        # Separate System Context and Dialogue
        system_text = "\n".join([m['content'] for m in history if m['role'] == 'system'])
        dialogue_text = "\n".join([f"{m['role']}: {m['content']}" for m in history if m['role'] != 'system'])
        
        prompt = f"""
        任务：基于完整的复盘记录（包含【专家分析】和【对话过程】），生成一份结构化的复盘报告。
        
        【专家分析 & 背景】(System Content - 包含初始的意图分析、历史项目洞察和方法论建议):
        {system_text}
        
        【对话过程】(Dialogue - 包含用户的具体反馈和深入探讨):
        {dialogue_text}
        
        要求：
        1. 必须返回合法的 JSON 格式。
        2. **综合总结**：请将【专家分析】中的关键洞察与【对话过程】中的具体细节结合起来。不要忽略System Content中的分析结论。
        3. 忽略对话中的"CoT"（思维链）内容。
        4. 包含以下字段：
           - "title": (字符串) 为复盘起一个简洁明确的标题。
           - "summary": (字符串) 详细总结复盘的核心内容、发现的问题及后续计划。要求：1. 使用 1、2、3、... 的序号列出要点；2. 不要使用星号（**）加粗；3. 每个要点之间用 \n 换行。示例格式：1、点一：内容...\n2、点二：内容...
           - "project_type": (字符串) 项目类型。
           - "domain": (字符串) 业务领域。
           - "methodology": (字符串) 用到的方法论关键词，用逗号分隔。
           - "methodology_details": (字符串) 对每个方法论关键词的具体解释。
        """
        
        # Use a deterministic system prompt for the summarizer
        json_str = self._call_llm(prompt, system_prompt="你是一个复盘总结专家。请基于对话内容生成结构化 JSON。", json_mode=True)
        
        try:
            data = json.loads(json_str)
            print(f"DEBUG: Summarization Data: {data}", flush=True)
        except:
            print(f"ERROR: Failed to parse summary JSON: {json_str}", flush=True)
            data = {}

        # Fallbacks
        title = data.get("title", "未命名复盘")
        summary = data.get("summary")
        if not summary:
             summary = "AI 未能生成有效总结，请检查对话内容。"
             
        # Ensure methodology_details is a string
        details = data.get("methodology_details")
        if not isinstance(details, str):
            details = str(details) if details else ""

        # Ensure methodology is a string
        methodology = data.get("methodology")
        if isinstance(methodology, list):
             methodology = ",".join(str(x) for x in methodology)
        elif not isinstance(methodology, str) and methodology is not None:
             methodology = str(methodology)

        try:
            new_project = Project(
                title=title,
                summary=summary,
                tags_project_type=data.get("project_type"),
                tags_domain=data.get("domain"),
                tags_methodology=methodology,
                tags_methodology_details=details
            )
            self.db.add(new_project)
            self.db.commit()
            self.db.refresh(new_project)
        except Exception as e:
            print(f"ERROR Saving to DB (Deep Mode): {e}", flush=True)
            self.db.rollback()
            raise e
        
        # Add vector (skip if summary is empty, though it shouldn't be with fallback)
        if new_project.summary:
            add_project_vector(
                project_id=new_project.id,
                summary=new_project.summary,
                metadata={
                    "type": new_project.tags_project_type or "",
                    "domain": new_project.tags_domain or ""
                }
            )
        
        return {"status": "success", "mode": "quick", "project_id": new_project.id, "summary": new_project.summary}


    def _retrieve_projects_by_tags_llm(self, user_input: str) -> List[int]:
        """
        Retrieve project IDs based on semantic keyword matching using DeepSeek.
        Extracts core semantic tags and searches for relevant projects.
        """
        projects = self.db.query(Project).all()
        if not projects:
            return []

        # Format projects for the prompt - include ID, project_type, business_domain, methodology
        project_list_str = ""
        for p in projects:
            project_list_str += f"序号: {p.id}, project_type: {p.tags_project_type}, business_domain: {p.tags_domain}, methodology: {p.tags_methodology}\n"

        prompt = f"""
用户的描述:
{user_input}

数据库内容:
{project_list_str}

_____
# Role
你是一个搜索引擎优化专家。

# Task
从用户的描述中提取 3-5 个核心语义标签，用于在数据库中检索相关的AI总结内容，输出关键词、输出所有相关的序号（可以输出多个序号）。如果没有，那么关键词以及output都要输出null

# Rules
1. 忽略情绪化词语。
2. 聚焦于：业务场景、核心技能、底层方法论、工具名称。

# Output Format
请严格按照以下 JSON 格式输出：
{{
  "keyword": "关键词1、关键词2、关键词3...",
  "output": [1, 2, 3]
}}
如果没有相关内容，输出：
{{
  "keyword": null,
  "output": null
}}

# Example
{{
  "keyword": "短视频内容、平台算法规则适配、内容标签化运营",
  "output": [2, 3]
}}
"""
        
        try:
            response_str = self._call_llm(prompt, json_mode=True)
            print(f"DEBUG: Semantic Search Response: {response_str}", flush=True)
            
            result = json.loads(response_str)
            keywords = result.get("keyword")
            project_ids = result.get("output")
            
            print(f"DEBUG: Extracted Keywords: {keywords}", flush=True)
            
            # Handle null case
            if project_ids is None or keywords is None:
                return []
            
            # Convert to list of ints
            if isinstance(project_ids, list):
                return [int(pid) for pid in project_ids if isinstance(pid, (int, str)) and str(pid).isdigit()][:50]
            return []
        except Exception as e:
            print(f"ERROR in Semantic Search: {e}", flush=True)
            return []

    def _call_llm(self, prompt: str, system_prompt: str = "你是一个乐于助人的助手。", json_mode: bool = False) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        return self._call_llm_messages(messages, json_mode)

    def _call_llm_messages(self, messages: List[Dict[str, str]], json_mode: bool = False) -> str:
        try:
            kwargs = {}
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}

            print(f"DEBUG: Calling DeepSeek API with messages: {messages}", flush=True)
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                stream=False,
                **kwargs
            )
            content = response.choices[0].message.content
            print(f"DEBUG: DeepSeek Response: {content}", flush=True)
            return content
        except Exception as e:
            print(f"DeepSeek API Error: {e}", flush=True)
            error_msg = str(e).lower()
            if "api_key" in error_msg or "auth" in error_msg:
                return "错误: DeepSeek API Key 丢失或无效。请检查 .env 文件。"
            return f"调用 DeepSeek API 出错: {str(e)}"

    def clear_all_data(self):
        """
        Clear all data from SQLite and ChromaDB.
        """
        try:
            # 1. Clear SQLite
            self.db.commit()
            
            # 2. Clear ChromaDB
            from chroma_client import clear_collection
            clear_collection()
            
            return {"status": "success", "message": "All data cleared."}
        except Exception as e:
            self.db.rollback()
            return {"status": "error", "message": str(e)}

    def update_project(self, project_id: int, title: Optional[str] = None, summary: Optional[str] = None, cheer_up_message: Optional[str] = None) -> Dict[str, Any]:
        """
        Update a project's title, summary and cheer_up_message.
        Syncs with ChromaDB.
        """
        try:
            target_project = self.db.query(Project).filter(Project.id == project_id).first()
            if not target_project:
                return {"status": "error", "message": "Project not found"}
            
            if title is not None:
                target_project.title = title
            
            if summary is not None:
                target_project.summary = summary
            if cheer_up_message is not None:
                target_project.cheer_up_message = cheer_up_message
                
            self.db.commit()
            self.db.refresh(target_project)
            
            # Sync to Vector DB
            update_project_vector(
                project_id=target_project.id,
                summary=target_project.summary,
                metadata={
                    "type": target_project.tags_project_type or "",
                    "domain": target_project.tags_domain or ""
                }
            )
            
            return {"status": "success", "project_id": target_project.id}
        except Exception as e:
            self.db.rollback()
            print(f"ERROR updating project: {e}", flush=True)
            return {"status": "error", "message": str(e)}

    def delete_project_debug(self, project_id: int) -> Dict[str, Any]:
        """
        Debug feature: Delete a project and reorder subsequent IDs to fill the gap.
        Syncs changes to both SQLite and ChromaDB.
        """
        try:
            # 1. Start Transaction
            # Find the target project
            target_project = self.db.query(Project).filter(Project.id == project_id).first()
            if not target_project:
                 return {"status": "error", "message": f"Project {project_id} not found."}
            
            # Identify projects that need reordering (id > project_id)
            # We need this list BEFORE interacting with DB to ensure we have the IDs for Chroma
            subsequent_projects = self.db.query(Project.id).filter(Project.id > project_id).order_by(Project.id.asc()).all()
            subsequent_ids = [p[0] for p in subsequent_projects] # List of ints

            # 2. Delete target from SQLite
            self.db.delete(target_project)
            # Flush to ensure the ID is explicitly free in the transaction snapshot
            self.db.flush()
            
            # Delete target from ChromaDB
            delete_project_vector(project_id)
            
            # 3. Bulk Reorder Subsequent Projects in SQLite
            # Use Core SQL update to perform the shift in one go and avoid Identity Map conflicts
            if subsequent_ids:
                self.db.query(Project).filter(Project.id > project_id).update(
                    {Project.id: Project.id - 1}, 
                    synchronize_session=False # Important: don't try to update objects in session
                )
                
            # 4. Reorder ChromaDB (Must do sequentially)
            # Order matches ASC: 12->11, 13->12, etc. Safe.
            reordered_count = 0
            for old_id in subsequent_ids:
                new_id = old_id - 1
                update_project_vector_id(old_id, new_id)
                reordered_count += 1
            
            # Commit all changes
            self.db.commit()
            
            return {
                "status": "success", 
                "message": f"Deleted Project {project_id}. Reordered {reordered_count} subsequent items."
            }
            
        except Exception as e:
            print(f"ERROR in delete_project_debug: {e}", flush=True)
            self.db.rollback()
            return {"status": "error", "message": str(e)}
