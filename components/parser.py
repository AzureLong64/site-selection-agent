import json
import config
from utils.llm_client import call_llm_stream

def extract_data(user_input, history_context):
    system_prompt = f"""
    你是一个专业的产业地产选址专家。
    任务：分析用户的自然语言需求，提取关键选址字段。
    
    ### 允许提取的字段列表 (Schema):
    {str(config.DB_SCHEMA)}
    
    ### 规则：
    1. 必须以 JSON 格式输出结果。
    2. 如果用户提到的需求（如"排污"、"冷库"）不在 Schema 中，请放入 "implicit_keywords" 列表。
    
    ### 输出示例：
    ```json
    {{
        "extracted_fields": {{ "min_area": 2000, "industry": "食品" }},
        "implicit_keywords": ["冷库", "排污许可证"],
        "missing_info_reasoning": "用户未提及层高，但食品发酵通常需要较高层高。"
    }}
    ```
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"历史上下文：{history_context}\n用户最新输入：{user_input}"}
    ]

    print("\n[AI 正在分析需求...]")
    # 调用工具类，开启思考模式
    raw_response = call_llm_stream(messages, enable_thinking=True)
    
    # 清洗数据
    clean_content = raw_response.replace("```json", "").replace("```", "").strip()
    
    try:
        return json.loads(clean_content)
    except Exception as e:
        print(f"JSON 解析失败: {e}")
        return {"intent": "CHAT", "extracted_fields": {}, "implicit_keywords": []}
    
def extract_explicit_fields_only(user_input):
    """
    首轮提取专用函数：只提取用户明确口述的字段，不做任何行业隐含需求的推理。
    """
    
    system_prompt = f"""
    你是一个严格的数据提取机器人。
    任务：从用户的输入中提取选址需求字段。
    
    ### 目标数据库字段定义 (Schema):
    {json.dumps(config.DB_SCHEMA, ensure_ascii=False)}
    
    ### 严格提取规则 (Strict Rules):
    1. **禁止推理**：只提取用户字面明确提到的内容。
       - 反例：用户说"我是做食品的"，你**不能**自动填充 "has_sewage_treatment": true，因为用户没明说要排污。
       - 正例：只有用户说"我需要排污管道"，才能填充 "has_sewage_treatment": true。
    
    2. **数值提取**：
       - 将"500平"、"500平米" 转换为数字 500。
       - 将"预算5万" 转换为数字 50000。
    
    3. **输出格式**：
       - 仅输出一个纯净的 JSON 对象。
       - 不要包含 Markdown 格式（如 ```json）。
       - 如果用户没有提到任何有效字段，输出 {{}}。

    ### 示例：
    用户输入："我想找个500平的厂房，做酸奶生产，最好在一楼。"
    输出结果：
    {{
        "min_area": 500,
        "property_type": "厂房",
        "industry": "酸奶生产",
        "floor_preference": "一楼"
    }}
    (注意：尽管酸奶通常需要冷库，但因为用户没说，所以绝对不要输出 "has_cold_storage")
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ]

    print(f"\n[正在提取显性信息]...")
    
    response_text = call_llm_stream(messages, enable_thinking=False)
    
    # 清洗数据
    clean_text = response_text.replace("```json", "").replace("```", "").strip()
    
    try:
        data = json.loads(clean_text)
        print(f"提取结果: {data}")
        return data
    except json.JSONDecodeError:
        print("提取失败，返回空对象")
        return {}