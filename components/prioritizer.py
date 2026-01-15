import json
import config
from utils.llm_client import call_llm_stream

def get_priority_fields(industry, current_known_fields):
    """
    根据行业，决定接下来该问数据库中的哪些字段。
    """
    
    # 获取所有可选的数据库字段key
    all_db_keys = list(config.DB_SCHEMA.keys())
    
    # 过滤掉已经知道的字段
    missing_keys = [k for k in all_db_keys if k not in current_known_fields]
    
    system_prompt = f"""
    你是一个产业地产专家。
    任务：根据用户所属行业，从候选字段列表中，挑选出【优先级最高】的 3 个字段用于追问。
    
    ### 用户行业：
    {industry}
    
    ### 候选字段列表 (数据库字段):
    {json.dumps(missing_keys, ensure_ascii=False)}
    
    ### 字段含义参考 (Schema):
    {json.dumps(config.DB_SCHEMA, ensure_ascii=False)}
    
    ### 决策逻辑：
    1. 判断该行业最核心的痛点是什么？(例如：重工业痛点是承重和行车；食品痛点是排污和证照)
    2. 只返回最可能“一票否决”的 3 个字段。
    3. 如果剩余字段都不重要，返回空列表。
    
    ### 输出格式：
    只输出一个 JSON 列表，例如：["min_floor_load", "has_crown_block", "min_power_capacity"]
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "请分析并返回列表。"}
    ]

    print(f"\n[AI 正在规划追问策略 (行业: {industry})]...")
    response = call_llm_stream(messages, enable_thinking=False)
    
    try:
        # 清洗并解析
        clean_text = response.replace("```json", "").replace("```", "").strip()
        priority_list = json.loads(clean_text)
        return priority_list
    except:
        return []

def generate_question_for_field(field_key):
    """
    针对某个具体字段生成追问话术
    """
    field_desc = config.DB_SCHEMA.get(field_key, "该指标")
    prompt = f"请生成一句简短、专业的话术，询问客户关于'{field_desc}'的要求。"
    # 这里简化处理，实际可以调用 LLM 生成
    return f"关于【{field_desc}】，您有什么具体要求吗？"