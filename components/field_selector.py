import json
import config
from utils.llm_client import call_llm_stream

def select_relevant_fields(industry):
    """
    功能：根据行业名称，从数据库 Schema 中筛选出最相关的 5-6 个字段。
    
    Args:
        industry (str): 用户所在的行业（如“生物医药”、“注塑加工”）。
        
    Returns:
        list: 包含字段 Key 的列表，例如 ['min_power_capacity', 'min_floor_load', ...]
    """
    
    # 1. 准备数据：将 Schema 转换为字符串，供 LLM 阅读
    # 我们只需要 Key 和 Description，让 LLM 理解每个字段的含义
    schema_str = json.dumps(config.DB_SCHEMA, ensure_ascii=False, indent=2)

    # 2. 编写 System Prompt
    system_prompt = f"""
    你是一个拥有 20 年经验的工业地产选址专家。
    你的任务是：基于用户的【行业】，从【候选字段库】中挑选出 **5 到 6 个** 最具决定性的选址指标。

    ### 候选字段库 (Schema):
    {schema_str}

    ### 筛选逻辑 (思维链):
    1. **分析行业痛点**：思考该行业的生产流程。
       - 是重设备吗？-> 关注承重 (min_floor_load)。
       - 有废气废水吗？-> 关注排污 (has_sewage_treatment)。
       - 用电量大吗？-> 关注电力 (min_power_capacity)。
       - 原料易腐吗？-> 关注冷库 (implicit_keywords)。
       - 货物吞吐量大吗？-> 关注月台 (has_loading_dock)。
    2. **只选硬伤**：优先选择那些“如果不满足，工厂就无法开工”的硬性指标。

    ### 输出要求：
    - 只输出一个 JSON 格式的字符串列表。
    - 不要包含任何 Markdown 标记（如 ```json）。
    - 列表长度控制在 5-6 个。

    ### 示例输出：
    ["min_power_capacity", "min_floor_load", "has_sewage_treatment", "min_height", "fire_rating"]
    """

    # 3. 构建消息
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"用户所属行业：{industry}"}
    ]

    print(f"\n[AI 正在分析【{industry}】的核心选址要素...]")
    
    # 4. 调用大模型 (不需要显示思考过程，只要结果)
    response_text = call_llm_stream(messages, enable_thinking=True)
    
    # 5. 清洗并解析结果
    try:
        # 去除可能存在的 markdown 标记
        clean_text = response_text.replace("```json", "").replace("```", "").strip()
        selected_fields = json.loads(clean_text)
        
        # 简单的校验：确保返回的是列表
        if isinstance(selected_fields, list):
            return selected_fields
        else:
            print("警告：LLM 返回的不是列表格式")
            return []
            
    except json.JSONDecodeError:
        print(f"错误：无法解析 LLM 返回的 JSON: {response_text}")
        return []

# --- 单元测试 (直接运行此文件可测试) ---
if __name__ == "__main__":
    # 测试 1: 重工业
    ind1 = "注塑模具加工"
    fields1 = select_relevant_fields(ind1)
    print(f"\n行业 [{ind1}] 推荐字段: {fields1}")
    
    print("-" * 30)
    
    # 测试 2: 医药行业
    ind2 = "生物制药研发"
    fields2 = select_relevant_fields(ind2)
    print(f"\n行业 [{ind2}] 推荐字段: {fields2}")