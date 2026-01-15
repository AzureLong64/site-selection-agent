from openai import OpenAI
import config

client = OpenAI(api_key=config.API_KEY, base_url=config.BASE_URL)

def call_llm_stream(messages, model=config.MODEL_NAME, enable_thinking=False):
    """
    通用流式调用函数
    :param enable_thinking: 是否开启思考模式并打印
    :return: 完整的回复内容 (full_content)
    """
    extra_body = {"enable_thinking": True} if enable_thinking else {}

    completion = client.chat.completions.create(
        model=model,
        messages=messages,
        extra_body=extra_body,
        stream=True
    )

    full_content = ""
    reasoning_buffer = ""
    
    # UI美化：如果有思考过程，先打印头部
    if enable_thinking:
        print("\n" + "-" * 10 + " 深度思考 " + "-" * 10)

    for chunk in completion:
        delta = chunk.choices[0].delta

        # 1. 处理思考内容 (Reasoning)
        if hasattr(delta, "reasoning_content") and delta.reasoning_content:
            print(delta.reasoning_content, end="", flush=True)
            reasoning_buffer += delta.reasoning_content

        # 2. 处理正式回复 (Content)
        if hasattr(delta, "content") and delta.content:
            # 如果刚刚还在输出思考，现在开始输出正文，给个分隔符（可选）
            if enable_thinking and reasoning_buffer and not full_content:
                 print("\n" + "-" * 30 + "\n[AI 回复]: ", end="")
            elif not full_content and not enable_thinking:
                 # 如果没开启思考，直接开始打印回复
                 print("[AI 回复]: ", end="")
                 
            print(delta.content, end="", flush=True)
            full_content += delta.content

    print("\n") # 结尾换行
    return full_content
    