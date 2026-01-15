import config
from utils.llm_client import call_llm_stream
from components.extractor import extract_explicit_fields_only 

def ask_industry_specifically(user_input, history):
    """
    专门用于询问用户行业的生成函数
    """
    system_prompt = """
    你是一个专业的产业地产选址顾问。
    目前的任务优先级最高：**必须确认用户所属的行业**。
    
    原因：不同的行业（如食品、化工、物流、电子）对厂房的层高、排污、承重有着完全不同的硬性标准。
    如果不清楚行业，就无法为用户推荐合适的参数。
    
    请根据用户的输入，礼貌地询问其具体从事什么行业或生产什么产品。
    话术建议：解释一下为什么要问这个问题（为了匹配环保或硬件要求）。
    """
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"对话历史：{history}\n用户最新输入：{user_input}"}
    ]
    
    # 不需要展示思考过程，直接流式输出回复
    return call_llm_stream(messages, enable_thinking=False)

# components/responder.py



def ask_and_ensure_industry(history):
    """
    阻塞式函数：专门负责追问行业，直到获取用户反馈。
    返回: (提取到的行业字符串, AI问的问题, 用户回的答案)
    """
    
    # 1. 生成专业的追问话术
    # 告诉 AI 参考历史，如果历史里用户只说了"找厂房"，AI 就要礼貌地问行业
    system_prompt = """
    你是一个专业的产业地产选址顾问。
    目前状态：用户还没有告知具体的【行业】或【用途】。
    
    任务：请生成一句简短、专业的追问。
    核心逻辑：向用户解释，为了确认排污、层高、电力等硬性指标，必须先知道他们是做什么行业的。
    
    示例：
    "没问题。为了为您匹配合适的环保和电力标准，请问您具体从事什么行业？"
    """
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"对话历史：{history}\n请生成追问话术。"}
    ]
    
    print("\n[AI]: ", end="")
    # 调用 LLM 生成问题 (例如："请问您是做什么行业的？")
    ai_question = call_llm_stream(messages, enable_thinking=False)
    
    # 2. 【关键】程序在此暂停，等待用户输入
    user_answer = input("\n用户: ").strip()
    
    # 3. 拿到回答后，构建一个临时的微型上下文，立刻进行提取
    # 这一步是为了让提取器知道 user_answer 是针对 ai_question 的回答
    temp_context = history + [
        f"AI: {ai_question}",  # 刚才 AI 问的
        f"User: {user_answer}" # 用户刚回的
    ]
    
    # 4. 调用提取器尝试提取
    print("DEBUG: 正在尝试从回复中提取行业...")
    extracted_data = extract_explicit_fields_only(user_answer, temp_context)
    industry_found = extracted_data.get("industry")
    
    # 返回三样东西：提取到的行业(可能是None)，AI问了啥，用户回了啥
    return industry_found, ai_question, user_answer

def generate_reply(user_input, current_data, missing_fields):
    """
    根据当前状态，生成追问
    """
    system_prompt = f"""
    你是一个专业的选址顾问。
    目前已知需求：{current_data}
    
    情况判断：
    1. 如果 {missing_fields} 不为空，请生成一个自然的问题，追问其中最重要的一项。
    2. 如果 {missing_fields} 为空，请告诉用户正在为其检索房源。
    
    请直接输出回复内容，不要输出 JSON。
    """
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ]

    return call_llm_stream(messages, enable_thinking=False)