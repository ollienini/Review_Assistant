
def generate_prompt(system_msg, latest_input):
    prompt = f"""
        System Context (Current Topic):
        {system_msg[:500]}...

        User's latest input: "{latest_input}"

        Task: Determine if the user's latest input starts a NEW topic.
        
        CRITICAL RULES:
        1. If the user explicitly proposes a new subject (e.g., "Let's discuss X", "How about Y", "Change topic to Z"), Output 'YES'.
        2. If the user drastically changes the domain (e.g., from "User Analysis" to "Prompt Optimization"), Output 'YES'.
        3. If the user is simply answering the previous question or asking for clarification on the CURRENT context, Output 'NO'.
        4. When in doubt, if the input seems to start a fresh discussion, Output 'YES'.
        
        Output 'YES' if it is a NEW TOPIC.
        Output 'NO' if it is continuation.
        """
    return prompt

system_msg = "你是一个专业的复盘助手。..."
latest_input = "这个问题我有点难回答 我们讨论一下文档工具产品中对于结构化总结的提示词 优化的内容吧"

print(generate_prompt(system_msg, latest_input))
