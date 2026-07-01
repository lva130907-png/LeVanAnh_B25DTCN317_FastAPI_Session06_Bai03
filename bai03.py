from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]


class Room(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    capacity: int = Field(gt=0)
    status: str


class RoomBooking(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(gt=0)
    date: str
    slot: str


@app.post("/rooms", status_code=201)
def add_room(new_room: Room):
    for r in rooms:
        if r["code"] == new_room.code:
            raise HTTPException(
                status_code=409,
                detail="Code đã tồn tại"
            )

    if new_room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(
            status_code=400,
            detail="Status không hợp lệ"
        )

    room = {
        "id": len(rooms) + 1,
        "code": new_room.code,
        "name": new_room.name,
        "capacity": new_room.capacity,
        "status": new_room.status
    }

    rooms.append(room)

    return {
        "message": "Thêm phòng thành công",
        "data": room
    }


@app.get("/rooms")
def list_room(
    keyword: Optional[str] = Query(None, description="Tìm theo code hoặc name"),
    status: Optional[str] = Query(None, description="Lọc theo trạng thái"),
    min_capacity: Optional[int] = Query(None, description="Lọc theo sức chứa")
):
    result = rooms

    if keyword:
        result = [
            r for r in result
            if keyword.lower() == r["code"].lower()
            or keyword.lower() in r["name"].lower()
        ]

    if status:
        result = [
            r for r in result
            if r["status"] == status
        ]

    if min_capacity is not None and min_capacity >= 0:
        result = [
            r for r in result
            if r["capacity"] >= min_capacity
        ]

    return result


@app.get("/rooms/{room_id}")
def find_room(room_id: int):
    for r in rooms:
        if r["id"] == room_id:
            return {
                "message": "Đã tìm thấy phòng",
                "data": r
            }

    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )


@app.put("/rooms/{room_id}")
def update_room(room_id: int, update_room: Room):
    if update_room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(
            status_code=400,
            detail="Status không hợp lệ"
        )

    for r in rooms:
        if r["id"] != room_id and r["code"] == update_room.code:
            raise HTTPException(
                status_code=409,
                detail="Code đã tồn tại"
            )

    for r in rooms:
        if r["id"] == room_id:
            r.update(update_room.model_dump())

            return {
                "message": "Cập nhật thành công",
                "data": r
            }

    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    for r in rooms:
        if r["id"] == room_id:
            rooms.remove(r)

            return {
                "message": "Đã xóa thành công",
                "data": rooms
            }

    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )


@app.post("/room-bookings", status_code=201)
def add_booking(new_booking: RoomBooking):

    if new_booking.slot not in ["MORNING", "AFTERNOON", "EVENING"]:
        raise HTTPException(
            status_code=400,
            detail="Slot không hợp lệ"
        )

    room = None

    for r in rooms:
        if r["id"] == new_booking.room_id:
            room = r
            break

    if room is None:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    if room["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Phòng hiện không khả dụng"
        )

    if new_booking.student_count > room["capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Số lượng học viên vượt quá sức chứa của phòng"
        )

    for booking in room_bookings:
        if (
            booking["room_id"] == new_booking.room_id
            and booking["date"] == new_booking.date
            and booking["slot"] == new_booking.slot
        ):
            raise HTTPException(
                status_code=409,
                detail="Phòng đã được đặt trong khung giờ này"
            )

    booking = {
        "id": len(room_bookings) + 1,
        "room_id": new_booking.room_id,
        "class_name": new_booking.class_name,
        "student_count": new_booking.student_count,
        "date": new_booking.date,
        "slot": new_booking.slot
    }

    room_bookings.append(booking)

    return {
        "message": "Đặt phòng thành công",
        "data": booking
    }


@app.get("/room-bookings")
def list_booking():
    return room_bookings