import os
import json
import uuid
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from models import Project
from chroma_client import add_project_vector, query_similar_projects, delete_project_vector, update_project_vector_id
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
# Format: [ {"role": "system", ...}, {"role": "user", ...} ]
# Format: [ {"role": "system", ...}, {"role": "user", ...} ]
# Format: [ {"role": "system", ...}, {"role": "user", ...} ]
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
        Quick Mode: Summarize and Save.
        """
        # 1. Call LLM to summarize
        summary_prompt = f"请将以下内容总结为结构化的复盘记录 (请使用中文回答):\n\n{text}"
        summary_response = self._call_llm(summary_prompt)
        print(f"DEBUG: Summary Response: {summary_response}", flush=True)
        
        # 2. Extract tags
        extraction_prompt = f"""
        分析以下文本并提取关键信息 (返回 JSON 格式):
        - title (标题)
        - summary (详细总结)
        - project_type (项目类型)
        - domain (领域)
        - methodology (方法论)
        - methodology_details (AI对 "methodology" 中的每一条的具体解释, 必须是字符串)
        
        文本: {summary_response}
        
        只返回合法的 JSON 对象。
        """
        structured_data_str = self._call_llm(extraction_prompt, json_mode=True)
        print(f"DEBUG: Structured Data String: {structured_data_str}", flush=True)
        
        try:
            data = json.loads(structured_data_str)
            print(f"DEBUG: Parsed Data: {data}", flush=True)
        except json.JSONDecodeError:
            print("DEBUG: JSON Decode Error, utilizing fallback", flush=True)
            # Fallback
            data = {
                "title": "快速复盘",
                "summary": summary_response,
                "project_type": "通用",
                "domain": "生活",
                "methodology": "快速回顾",
                "methodology_details": "无详细解释"
            }

        # Ensure methodology_details is a string to avoid DB errors
        details = data.get("methodology_details")
        if not isinstance(details, str):
            details = str(details) if details else ""

        # Ensure methodology is a string (it might be returned as a list)
        methodology = data.get("methodology")
        if isinstance(methodology, list):
            methodology = ",".join(str(x) for x in methodology)
        elif not isinstance(methodology, str) and methodology is not None:
             methodology = str(methodology)

        # 3. Save to DB
        try:
            new_project = Project(
                title=data.get("title", "Untitled"),
                summary=data.get("summary", ""),
                tags_project_type=data.get("project_type"),
                tags_domain=data.get("domain"),
                tags_methodology=methodology,
                tags_methodology_details=details
            )
            self.db.add(new_project)
            self.db.commit()
            self.db.refresh(new_project)
        except Exception as e:
            print(f"ERROR Saving to DB: {e}", flush=True)
            self.db.rollback()
            raise e

        # 4. Save to Vector DB
        add_project_vector(
            project_id=new_project.id,
            summary=new_project.summary,
            metadata={
                "type": new_project.tags_project_type or "",
                "domain": new_project.tags_domain or ""
            }
        )

        return {"status": "success", "mode": "quick", "project_id": new_project.id, "summary": new_project.summary}

    def _generate_topic_start_data(self, text: str) -> Dict[str, Any]:
        """
        Core logic to analyze input, retrieve context, and generate the system message + first question.
        Used by both _start_deep_mode (initial) and _switch_topic (subsequent).
        """
        # Optimized Flow: Unified Context Retrieval & Dynamic Intent Handling (No separate Intent LLM call)

        # Step A: Context Retrieval (Vector + Tags + Methodology) - Always execute
        context_str = ""
        # 1. Vector Search (Top 2) - Fallback / Specific History
        similar_results = query_similar_projects(text, n_results=2)
        if similar_results and similar_results['documents']:
            docs = [doc for sublist in similar_results['documents'] for doc in sublist]
            context_str = "\n---\n".join(docs)

        # 2. Tag-based Retrieval (Top 50) - Broader Context
        tag_related_project_ids = self._retrieve_projects_by_tags_llm(text)
        tag_context_str = ""
        if tag_related_project_ids:
            print(f"DEBUG: Found similar projects by tags: {len(tag_related_project_ids)} projects", flush=True)
            tag_projects = self.db.query(Project).filter(Project.id.in_(tag_related_project_ids)).all()
            if tag_projects:
                tag_context_str += "--- Top Related Projects (Based on Tags) ---\n"
                for p in tag_projects:
                    tag_context_str += f"\n[Project ID {p.id}]\nTitle: {p.title}\nSummary: {p.summary}\nMethodology: {p.tags_methodology}\n"

        # 3. All Methodology Details (Global Context)
        all_projects = self.db.query(Project).all()
        methodology_context_str = ""
        if all_projects:
            details_list = []
            for p in all_projects:
                if p.tags_methodology_details and p.tags_methodology_details.strip():
                    details_list.append(f"[{p.title}]: {p.tags_methodology_details}")
            
            if details_list:
                methodology_context_str = "--- All Methodology Details from Database ---\n" + "\n".join(details_list) + "\n"

        # Step B: Refine Context (Synthesize Data)
        refined_context = ""
        if tag_context_str or methodology_context_str:
            refined_context = self._refine_knowledge_base(text, tag_context_str, methodology_context_str)

        # Step C: Prepare System Message with Refined Context
        system_content = "你是一个专业的复盘助手。\n"
        
        if refined_context:
            system_content += f"【历史经验与方法论综合分析】\n{refined_context}\n"
            system_content += "请参考以上分析作为背景知识来引导本次对话。\n"
        elif context_str:
             system_content += f"相关的历史项目经验 (Vector Search Context):\n{context_str}\n"

        system_content += (
            "请一步步引导用户进行深度复盘。一次只问一个问题。保持简洁。\n"
            "重要: 你必须返回 JSON 格式。\n"
            "JSON 必须包含两个字段:\n"
            "- \"CoT\": 简短描述你的思考过程(请使用中文)，说明你如何利用历史经验引导复盘。可以提及相似项目的'标题'，但**绝对不要**包含项目ID，也不要出现任何数据库字段名(如'tags_methodology'等)。请用自然语言描述。\n"
            "- \"message\": 给用户的实际回复或问题 (请使用中文)。\n"
        )
        
        # Step D: Unified Intent Handling & Generation
        # We instruct the model to determine the style dynamically
        generation_prompt = f"""
        用户输入: "{text}"
        
        任务:
        1. 分析用户意图是 "复盘已有项目" 还是 "开启新项目/新话题"。
        2. 如果是 **复盘已有项目**: 
           - 风格: 严谨、数据驱动、追问细节。
           - 回复: 基于【历史经验与方法论综合分析】中的具体教训，针对用户的问题提出深入的反思性问题。
        3. 如果是 **开启新项目**:
           - 风格: 启发式、规划导向、鼓励创新。
           - 回复: 基于【历史经验】中的成功模式，为用户的新想法提供框架性的建议或启动问题。
        
        请直接输出 JSON 回复。
        """

        messages = [
            {"role": "system", "content": system_content},
            {"role": "user", "content": generation_prompt}
        ]
        
        # Call LLM with JSON mode
        response_json_str = self._call_llm_messages(messages, json_mode=True)
        
        try:
            response_data = json.loads(response_json_str)
            first_question = response_data.get("message", "Could not parse message.")
            cot_message = response_data.get("CoT", "")
        except json.JSONDecodeError:
            print(f"ERROR: Failed to parse JSON from DeepSeek: {response_json_str}", flush=True)
            first_question = response_json_str
            cot_message = "Error parsing CoT."

        return {
            "intent": "Dynamic", # Intent is now handled implicitly
            "system_message": system_content,
            "message": first_question,
            "CoT": cot_message,
            "context_used": bool(context_str or refined_context)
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
        GLOBAL_CONVERSATION_HISTORY.append({"role": "assistant", "content": data["message"]})
        
        GLOBAL_TOPIC_INDICES = [0]
        
        print(f"DEBUG: Global Session initialized. Indices: {GLOBAL_TOPIC_INDICES}", flush=True)

        return {
            "status": "continue",
            "mode": "deep",
            "intent": data["intent"],
            "message": data["message"],
            "CoT": data["CoT"],
            "system_message": data["system_message"], 
            "context_used": data["context_used"]
        }

    def _refine_knowledge_base(self, user_input: str, project_context: str, methodology_context: str) -> str:
        """
        Synthesize raw project/methodology data into a concise expert insight.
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
        # Update Cache with User Input
        GLOBAL_CONVERSATION_HISTORY.append({"role": "user", "content": content})
        
        # We must use ONLY the current topic history for the LLM to avoid confusion
        # Re-fetch history as we just appended
        current_topic_history = GLOBAL_CONVERSATION_HISTORY[current_start_idx:]

        # Call LLM
        response_json_str = self._call_llm_messages(current_topic_history, json_mode=True)
        
        try:
            response_data = json.loads(response_json_str)
            message_content = response_data.get("message", "Could not parse message.")
            cot_message = response_data.get("CoT", "")
        except json.JSONDecodeError:
             print(f"ERROR: Failed to parse JSON from DeepSeek (Turn): {response_json_str}", flush=True)
             message_content = response_json_str
             cot_message = "Error parsing CoT."
        
        # Update Cache with Assistant Response
        GLOBAL_CONVERSATION_HISTORY.append({"role": "assistant", "content": message_content})
        
        return {
            "status": "continue", 
            "mode": "deep", 
            "message": message_content,
            "CoT": cot_message
        }

    def _check_topic_change(self, history: List[Dict[str, str]], latest_input: str) -> bool:
        """
        Detect if the user is switching to a completely new topic.
        """
        # Simply checking the last few messages context vs new input
        # We extract the system prompts (topic definition) and last 2 exchanges
        
        system_msg = next((m['content'] for m in history if m['role'] == 'system'), "")
        
        prompt = f"""
        【系统背景 (当前话题)】:
        {system_msg[:500]}...

        【用户最新输入】: "{latest_input}"

        任务: 判断用户的最新输入是否开启了一个需要全新复盘/分析的【新话题】，还是对当前讨论的【延续/跟进】。
        
        关键判定规则:
        1. 如果用户明确提出新主题 (例如 "我们讨论一下 X", "关于 Y 怎么样", "换个话题聊聊 Z")，输出 'YES'。
        2. 如果用户大幅度切换了领域 (例如从 "用户分析" 跳到 "提示词优化")，输出 'YES'。
        3. 如果用户只是在回答上一个问题，或针对【当前】背景进行追问/澄清，输出 'NO'。
        4. 如有疑问，如果输入看起来像是一个新的讨论开端，输出 'YES'。

        示例:
        - 当前话题: 产品复盘 (用户数据)。输入: "数据不对。" -> NO (延续)
        - 当前话题: 产品复盘。输入: "通过文档工具优化提示词吧。" -> YES (新话题)
        - 当前话题: 编程。输入: "我想转而复盘我的假期。" -> YES (新话题)
        
        如果是新话题，输出 'YES'。
        如果是延续，输出 'NO'。
        """
        
        response = self._call_llm(prompt, system_prompt="请仅回答 YES 或 NO。")
        return "YES" in response.upper()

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
        GLOBAL_CONVERSATION_HISTORY.append({"role": "assistant", "content": data["message"]})
        
        print(f"DEBUG: Topic switched. New Indices: {GLOBAL_TOPIC_INDICES}", flush=True)
        
        return {
            "status": "continue",
            "mode": "deep", 
            "message": data["message"],
            "CoT": data["CoT"],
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
           - "summary": (字符串) 详细总结复盘的核心内容、发现的问题及后续计划。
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
        Retrieve top 2 project IDs based on tag similarity using DeepSeek.
        Tags considered: tags_project_type, tags_domain, tags_methodology.
        """
        projects = self.db.query(Project).all()
        if not projects:
            return []

        # Format projects for the prompt
        project_list_str = ""
        for p in projects:
            project_list_str += f"ID: {p.id}, Type: {p.tags_project_type}, Domain: {p.tags_domain}, Methodology: {p.tags_methodology}\n"

        prompt = f"""
        用户输入: "{user_input}"
        
        现有项目及其标签:
        {project_list_str}
        
        任务:
        从上述列表中识别出与【用户输入】在类型、领域和方法论标签上语义最相似的前 50 个项目。
        
        只返回包含前 50 个项目 ID 的 JSON 数组。例如: [1, 5, 8, ...]
        """
        
        try:
            response_str = self._call_llm(prompt, json_mode=True)
            print(f"DEBUG: Tag Retrieval Response: {response_str}", flush=True)
            project_ids = json.loads(response_str)
            if isinstance(project_ids, list):
                return [int(pid) for pid in project_ids if isinstance(pid, (int, str)) and str(pid).isdigit()][:50]
            return []
        except Exception as e:
            print(f"ERROR in Tag Retrieval: {e}", flush=True)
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
