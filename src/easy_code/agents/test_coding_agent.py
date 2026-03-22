import os
import sys

# 因为现在文件在 src/easy_code/agents/ 目录下，
# 为了能正确导入 easy_code 包，需要把 src 目录加入到 sys.path 中
current_dir = os.path.dirname(os.path.abspath(__file__))
# current_dir 是 src/easy_code/agents
# 往上退两层就是 src 目录
src_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
if src_dir not in sys.path:
    sys.path.append(src_dir)

from easy_code.agents import create_coding_agent

def main():
    print("正在初始化 Coding Agent...")
    
    # 实例化 Coding Agent
    agent_executor = create_coding_agent()
    
    # 构造一个代码编写任务的 prompt
    # 明确要求将结果写入到指定文件中
    output_file = os.path.join(current_dir, "binary_search.py")
    
    user_input = (
        f"请用 Python 实现一个标准的二分查找算法 (binary search)。\n"
        f"要求：\n"
        f"1. 函数接收一个有序列表和目标值，返回目标值的索引，如果不存在返回 -1。\n"
        f"2. 包含适当的类型注解和文档字符串。\n"
        f"3. 包含 if __name__ == '__main__': 的简单测试用例。\n"
        f"4. 最终请使用 text_editor 工具，将实现好的代码完整写入到这个文件中：{output_file}"
    )
    
    print(f"\n用户指令: {user_input}")
    print("\n--- Agent 执行过程 ---")
    
    # 调用 agent 执行
    try:
        inputs = {"messages": [("user", user_input)]}
        for chunk in agent_executor.stream(inputs, stream_mode="values"):
            message = chunk["messages"][-1]
            message.pretty_print()
            
    except Exception as e:
        print(f"执行失败: {e}")

if __name__ == "__main__":
    main()