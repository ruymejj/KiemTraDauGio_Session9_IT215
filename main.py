from datetime import datetime
from typing import Any, List, Optional
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Cinema Ticket Booking API")

tickets_db = [
    {"id": 1, "movie_name": "Doctor Strange 3", "room_code": "IMAX-01", "quantity": 2, "status": "confirmed", "created_at": "2026-07-01T19:00:00Z"},
    {"id": 2, "movie_name": "Avatar 3", "room_code": "PREMIUM-02", "quantity": 1, "status": "confirmed", "created_at": "2026-07-01T20:15:00Z"}
]


class UnifiedResponse(BaseModel):
    success: bool
    code: int
    message: str
    data: Optional[Any] = None
    errors: Optional[Any] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().strftime ("%Y-%m-%dT%H:%M:%SZ"))

def send_response(
    success: bool,
    code: int,
    message: str,
    data: Any = None,
    errors: Any = None,):
    envelope = UnifiedResponse(
        success=success, 
        code=code, 
        message=message, 
        data=data, 
        errors=errors)
    return JSONResponse(status_code=code, content=envelope.model_dump())

class TicketCreate(BaseModel):
    movie_name: str = Field(..., min_length=1, description="Không được để trống")
    room_code: str = Field(..., min_length=1, description="Không được để trống")
    quantity: int = Field(..., gt=0, le=10, description="Số lượng vé phải từ 1 đến 10")

#Lấy api
@app.get("/api/tickets")
async def get_all_tickets():
    return send_response(
        success=True,
        code=status.HTTP_200_OK,
        message="Lấy danh sách vé thành công",
        data=tickets_db,)

#Mua vé
@app.post("/api/tickets")
async def create_ticket(ticket_in: TicketCreate):
    new_id = max([t["id"] for t in tickets_db], default=0) + 1
    new_ticket = {
        "id": new_id,
        "movie_name": ticket_in.movie_name.strip(),
        "room_code": ticket_in.room_code.strip(),
        "quantity": ticket_in.quantity,
        "status": "confirmed",
        "created_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    if not new_ticket["movie_name"] or not new_ticket["room_code"]:
        return send_response(
            success=False,
            code=status.HTTP_400_BAD_REQUEST,
            message="Dữ liệu đầu vào không hợp lệ",
            errors="Tên phim hoặc mã phòng không được chỉ chứa khoảng trắng.",)

    tickets_db.append(new_ticket)
    return send_response(
        success=True,
        code=status.HTTP_201_CREATED,
        message="Đặt vé thành công",
        data=new_ticket,)

@app.exception_handler(Exception)
async def validation_exception_handler(request, exc):
    if hasattr(exc, "errors"):
        return send_response(
            success=False,
            code=status.HTTP_400_BAD_REQUEST,
            message="Dữ liệu đầu vào không hợp lệ",
            errors=exc.errors(),)
    return send_response(
        success=False,
        code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Lỗi hệ thống",
        errors=str(exc),)

#Hủy vé
@app.delete("/api/tickets/{ticket_id}")
async def delete_ticket(ticket_id = int):
    global tickets_db
    ticket_index = next((i for i, t in enumerate(tickets_db) if t["id"] == ticket_id), None)
    if ticket_index is None:
        return send_response(
            success=False,
            code=status.HTTP_404_NOT_FOUND,
            message="Không tìm thấy vé cần xóa",
            errors=f"Vé với ID {ticket_id} không tồn tại trên hệ thống.",
        )

    removed_ticket = tickets_db.pop(ticket_index)
    return send_response(
        success=True,
        code=status.HTTP_200_OK,
        message="Hủy đặt vé thành công",
        data=removed_ticket,
    )