"""Dịch vụ thực hành chỉ dùng dữ liệu mẫu. Khởi chạy trên localhost."""
import os

from agents import Agent, MaxTurnsExceeded, Runner, function_tool
from fastapi import FastAPI, HTTPException
from openai import APIError
from pydantic import BaseModel, Field


DON_HANG = {"DH-102": "đang giao", "DH-103": "đã nhận"}
SO_TAY = {
    "GH-2": "Shop giao hàng từ thứ Hai đến thứ Bảy.",
    "DT-1": "Khách gửi yêu cầu đổi trong 7 ngày kể từ khi nhận.",
}


@function_tool
def tra_don(ma_don: str) -> str:
    """Đọc trạng thái của một mã đơn trong tập dữ liệu mẫu."""
    return DON_HANG.get(ma_don.strip().upper(), "không tìm thấy")


@function_tool
def doc_so_tay() -> dict[str, str]:
    """Đọc hai điều khoản mẫu về lịch giao hàng và thời hạn đổi."""
    return SO_TAY.copy()


tro_ly = Agent(
    name="Trợ lý cửa hàng mẫu",
    instructions=(
        "Trả lời bằng tiếng Việt. Với trạng thái đơn, hỏi mã nếu thiếu, "
        "sau đó dùng tra_don. Với chính sách, đọc doc_so_tay và dẫn mã "
        "điều khoản hỗ trợ câu trả lời. Nếu thiếu căn cứ thì nói rõ. "
        "Chỉ tra cứu. Mỗi yêu cầu là một cuộc hỏi độc lập."
    ),
    tools=[tra_don, doc_so_tay],
)
app = FastAPI(title="Trợ lý tra cứu · dữ liệu mẫu")


class CauHoi(BaseModel):
    cau_hoi: str = Field(min_length=1, max_length=1000)


@app.post("/hoi")
async def hoi(body: CauHoi):
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(503, "Máy chủ cần OPENAI_API_KEY.")
    try:
        result = await Runner.run(tro_ly, body.cau_hoi, max_turns=5)
    except MaxTurnsExceeded as exc:
        raise HTTPException(503, "Đã hết lượt xử lý.") from exc
    except APIError as exc:
        raise HTTPException(503, "Chưa lấy được phản hồi từ dịch vụ mô hình.") from exc
    return {"tra_loi": result.final_output}
