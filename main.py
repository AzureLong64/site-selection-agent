import json
import config

from components.extractor import extract_explicit_fields_only, first_round_extract
from components.responder import ask_and_ensure_industry
from components.field_selector import select_relevant_fields
from components.question_generator import generate_batch_question

def main():
    # 会话状态存储 
    session_state = {
        "collected_data": {},   # 已收集到的所有字段
        "history": [],          # 对话历史
        "search_strategy": []   # 当前确定的追问队列
    }

    print("选址智能体已上线。")
    print("--------------------------------")
    
    user_input = input("\n用户: ").strip()
    session_state["history"].append(f"User: {user_input}")

    # 第一轮提取信息 
    first_round_data = first_round_extract(user_input)
    session_state["collected_data"].update(first_round_data)

    print("\n=== 首轮提取结果 ===")
    if first_round_data:
        print(json.dumps(first_round_data, indent=4, ensure_ascii=False))
    else:
        print("未提取到有效信息")
    print("====================\n")


    current_industry = session_state["collected_data"].get("industry")
    
    if not current_industry:
        print("\n[系统逻辑]: 缺失行业信息，优先追问行业信息。")
        
        # 追问行业
        found_industry, ai_q, user_a = ask_and_ensure_industry(session_state["history"])
        
        if found_industry:
            print(f"行业信息: {found_industry}")
            session_state["collected_data"]["industry"] = found_industry

            print("\n===== 当前数据 ====")
            print(json.dumps(session_state["collected_data"], indent=4, ensure_ascii=False))
            print("====================\n")
        else:
            print("无法提取到明确的行业信息。")
            # 实际场景可能需要在这里做容错处理，比如默认行业或结束
        
        session_state["history"].append(f"AI: {ai_q}")
        session_state["history"].append(f"User: {user_a}")
        
        current_industry = found_industry

    print(f"\n[系统逻辑]: 当前行业为【{current_industry}】")

    # 基于行业，让大模型挑选出 Top 5-6 个关键字段
    priority_fields = select_relevant_fields(current_industry)
    print(f"=========需优先追问的字段为：{priority_fields}========")
    
    # 过滤掉用户已经在第一轮或第二轮说过的字段
    # 例如：如果优先级里有 'min_area'，但用户第一句已经说了 '500平'，就不要再问了
    existing_keys = session_state["collected_data"].keys()
    
    final_queue = [field for field in priority_fields if field not in existing_keys]
    session_state["search_strategy"] = final_queue
    
    print(f"过滤已填字段后，实际待追问队列 -> {final_queue}")


    while session_state["search_strategy"]:
        # 取出前 2 个字段进行提问
        batch_fields = session_state["search_strategy"][:2]
        
        # 生成自然语言问题
        ai_question_text = generate_batch_question(batch_fields)
        print(f"\n{ai_question_text}")
        
        # 等待用户回答
        user_response = input("\n用户: ").strip()
        
        session_state["history"].append(f"AI: {ai_question_text}")
        session_state["history"].append(f"User: {user_response}")
        
        # 提取用户回答中的信息
        # 注意：这里我们提取用户说的“所有”字段，而不仅仅是我们问的那两个
        # 因为用户可能会抢答（问层高，回答了层高和电力）
        new_extracted_data = extract_explicit_fields_only(user_response, session_state["history"])
        
        if new_extracted_data:
            session_state["collected_data"].update(new_extracted_data)
            print(f"本轮提取成功 -> {list(new_extracted_data.keys())}")
            print("\n===== 当前数据 ====")
            print(json.dumps(session_state["collected_data"], indent=4, ensure_ascii=False))
            print("====================\n")
        

        # 重新计算剩余队列：剔除掉所有【已经收集到】的字段
        # 这样如果用户一次性回答了后面要问的问题，队列会自动缩短
        current_collected_keys = session_state["collected_data"].keys()
        
        session_state["search_strategy"] = [
            f for f in session_state["search_strategy"] 
            if f not in current_collected_keys
        ]
        
        print(f"剩余待追问字段 -> {len(session_state['search_strategy'])} 个")

    print("\n" + "="*30)
    print("✅ 所有关键信息收集完毕！")
    print("最终搜索条件:")
    print(json.dumps(session_state["collected_data"], indent=4, ensure_ascii=False))
    print("="*30 + "\n")
    
    # search_db(session_state["collected_data"])

if __name__ == "__main__":
    main()