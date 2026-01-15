import json
import config
from utils.llm_client import call_llm_stream

def extract_explicit_fields_only(user_input, history=[]):
    """
    提取用户明确口述的字段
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

def first_round_extract(user_input):
    """
    首轮提取函数：提取用户最初提出的需求，不做任何行业隐含需求的推理。
    """
    
    system_prompt = f"""
    你是一个严格的数据提取机器人。
    任务：从用户的输入中提取选址需求字段。
    
    ### 目标数据库字段定义 (Schema):
    {json.dumps(config.DB_SCHEMA, ensure_ascii=False)}
    
    ### 严格提取规则 (Strict Rules):
    1. **提取范围**：只提取包含在数据库字段内的内容。
    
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

    用户输入："帮我在北京海淀找一个办公室。"
    输出结果：
    {{
        "target_location": 北京海淀,
        "property_type": "研发办公"
    }}
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ]
    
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


# --- 单元测试 ---
if __name__ == "__main__":
    text1 = "我要在松江找个2000平的地方做注塑加工，租金不要超过1块5。"
    first_round_extract(text1)
    
    print("-" * 30)
    
    text2 = "我想找个有行车（天车）的厂房，层高要8米以上。"
    first_round_extract(text2)

    text3 = "帮我在廊坊找一个办公室。"
    first_round_extract(text3)