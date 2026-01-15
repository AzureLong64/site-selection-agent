import json
import config
from utils.llm_client import call_llm_stream

def generate_batch_question(field_keys):
    """
    功能：针对传入的 1-3 个字段，生成一句自然的追问。
    """
    if not field_keys:
        return None

    # 1. 获取字段的中英文对照，让 LLM 知道它在问什么
    field_infos = []
    for key in field_keys:
        desc = config.DB_SCHEMA.get(key, "未知指标")
        field_infos.append(f"- {key}: {desc}")
    
    infos_str = "\n".join(field_infos)

    system_prompt = f"""
    你是一个专业的选址顾问。
    任务：请针对以下【待确认指标】，向用户发起追问。
    
    ### 待确认指标：
    {infos_str}
    
    ### 要求：
    1. **自然流畅**：将这些指标合成一个句子，像真人在聊天一样。
    2. **解释性**：如果指标比较专业（如承重、KVA），可以简略带一句为什么要问。
    3. **简洁**：不要长篇大论，直接问核心。
    
    ### 示例：
    输入：[min_power_capacity, has_sewage_treatment]
    输出："考虑到您的生产需求，请问您预估需要多大的电力容量（KVA）？另外是否需要园区具备污水处理能力？"
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "请生成追问。"}
    ]

    print(f"\n[AI 正在组织语言追问字段: {field_keys}]...")
    return call_llm_stream(messages, enable_thinking=False)