"""Ví dụ chỉ đọc, chạy trong terminal với bộ dữ liệu giả lập."""
import os
from getpass import getpass

from agents import Agent, Runner, function_tool


@function_tool
def tra_don_hang(ma_don: str) -> str:
    """Tra trạng thái theo mã đơn chính xác trong bộ dữ liệu của bài học."""
    don_hang = {"DH-102": "đang giao", "DH-103": "đã nhận"}
    return don_hang.get(ma_don.strip().upper(), "không tìm thấy")


agent = Agent(
    name="Trợ lý đơn hàng",
    instructions=(
        "Trả lời bằng tiếng Việt. Nếu thiếu mã đơn thì hỏi lại. "
        "Khi có mã, gọi tra_don_hang rồi trả lời theo kết quả."
    ),
    tools=[tra_don_hang],
)


if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY"):
        os.environ["OPENAI_API_KEY"] = getpass("OpenAI API key: ")
    question = input("Câu hỏi: ")
    result = Runner.run_sync(agent, question, max_turns=4)
    print(result.final_output)
