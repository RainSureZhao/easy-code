import sys
import os

# 因为现在文件在 src/easy_code/models/ 目录下，
# 为了能正确导入 easy_code 包，需要把 src 目录加入到 sys.path 中
current_dir = os.path.dirname(os.path.abspath(__file__))
# current_dir 是 src/easy_code/models
# src_dir 是 src
src_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
if src_dir not in sys.path:
    sys.path.append(src_dir)

from easy_code.models import ChatModel

def main():
    print("初始化 ChatModel...")
    # ChatModel 会自动从项目根目录读取 config.yaml
    model = ChatModel()
    
    print(f"当前使用的模型: {model.model_name}")
    print(f"API Base URL: {model.api_base_url}")
    
    # 构造标准的纯文本消息
    messages = [
        {"role": "system", "content": "你是一个有用的 AI 编程助手。"},
        {"role": "user", "content": "请用一句话解释什么是 Python 的生成器 (Generator)？"}
    ]
    
    print("\n[同步调用] 发送请求中，请稍候...")
    try:
        response = model.chat(messages=messages, temperature=0.7)
        print("\n--- 模型回复 ---")
        print(response)
        print("----------------")
    except Exception as e:
        print(f"\n请求失败: {e}")
        
    print("\n==========================================\n")
    
    # 演示流式调用
    messages_stream = [
        {"role": "user", "content": "请列举 3 个 Python 的内置数据结构，并简单说明。"}
    ]
    
    print("[流式调用] 发送请求中，请稍候...")
    print("\n--- 模型实时回复 ---")
    try:
        # stream_chat 返回一个生成器，可以使用 for 循环实时获取数据块
        for chunk in model.stream_chat(messages=messages_stream, temperature=0.7):
            print(chunk, end="", flush=True)
        print("\n--------------------")
    except Exception as e:
        print(f"\n请求失败: {e}")

if __name__ == "__main__":
    main()
