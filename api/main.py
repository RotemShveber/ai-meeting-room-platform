"""
FastAPI Backend Server
Bridges frontend with MCP server and RAG pipeline
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from mcp_server.database import DatabaseManager
from mcp_server.models import (
    MeetingRoom, User, Booking, AvailabilityQuery,
    RecurrenceType, BookingStatus, Equipment
)
from rag_pipeline.pipeline import RAGPipeline

# Initialize FastAPI
app = FastAPI(title="AI Meeting Room Platform API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
db = DatabaseManager("data/meeting_rooms.db")

# Initialize RAG pipeline (lazy loading)
rag_pipeline: Optional[RAGPipeline] = None

def get_rag():
    global rag_pipeline
    if rag_pipeline is None:
        model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5-20250929")
        rag_pipeline = RAGPipeline(model=model)
    return rag_pipeline


# ============ REQUEST/RESPONSE MODELS ============

class RoomResponse(BaseModel):
    room_id: int
    name: str
    capacity: int
    floor: int
    building: str
    equipment: List[str]
    description: Optional[str]
    is_active: bool

class BookingRequest(BaseModel):
    room_id: int
    user_email: str
    user_name: str
    title: str
    description: Optional[str] = None
    start_time: str
    end_time: str
    recurrence_type: str = "none"
    recurrence_end_date: Optional[str] = None
    attendees_count: Optional[int] = None

class BookingResponse(BaseModel):
    booking_id: int
    room_id: int
    user_id: int
    title: str
    description: Optional[str]
    start_time: str
    end_time: str
    recurrence_type: str
    status: str
    attendees_count: Optional[int]
    room_name: Optional[str] = None

class AvailabilityRequest(BaseModel):
    start_time: str
    end_time: str
    capacity: Optional[int] = None
    building: Optional[str] = None
    floor: Optional[int] = None

class RAGQueryRequest(BaseModel):
    question: str
    top_k: int = 5
    retrieval_method: str = "hybrid"

class RAGQueryResponse(BaseModel):
    answer: str
    sources: List[dict]
    chunks_retrieved: int
    retrieval_method: str

class DocumentInfo(BaseModel):
    name: str
    size: int

class LoadDocumentsRequest(BaseModel):
    filenames: List[str]


# ============ HEALTH CHECK ============

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "AI Meeting Room Platform API"}


# ============ ROOMS ENDPOINTS ============

@app.get("/api/rooms", response_model=List[RoomResponse])
async def get_all_rooms():
    """Get all meeting rooms"""
    try:
        rooms = db.list_all_rooms()
        return [
            RoomResponse(
                room_id=room.room_id,
                name=room.name,
                capacity=room.capacity,
                floor=room.floor,
                building=room.building,
                equipment=[e.value for e in room.equipment],
                description=room.description,
                is_active=room.is_active
            )
            for room in rooms
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/rooms/{room_id}", response_model=RoomResponse)
async def get_room(room_id: int):
    """Get a specific room by ID"""
    try:
        room = db.get_room_by_id(room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")

        return RoomResponse(
            room_id=room.room_id,
            name=room.name,
            capacity=room.capacity,
            floor=room.floor,
            building=room.building,
            equipment=[e.value for e in room.equipment],
            description=room.description,
            is_active=room.is_active
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rooms/availability")
async def check_availability(request: AvailabilityRequest):
    """Check room availability"""
    try:
        query = AvailabilityQuery(
            start_time=datetime.fromisoformat(request.start_time),
            end_time=datetime.fromisoformat(request.end_time),
            capacity=request.capacity,
            building=request.building,
            floor=request.floor
        )

        results = db.find_available_rooms(query)

        return {
            "success": True,
            "data": [
                {
                    "room": {
                        "room_id": r.room.room_id,
                        "name": r.room.name,
                        "capacity": r.room.capacity,
                        "floor": r.room.floor,
                        "building": r.room.building,
                        "equipment": [e.value for e in r.room.equipment],
                        "description": r.room.description,
                    },
                    "is_available": r.is_available,
                    "conflicting_bookings": [
                        {
                            "conflict_start": c.conflict_start.isoformat(),
                            "conflict_end": c.conflict_end.isoformat(),
                            "booked_by": c.booked_by
                        }
                        for c in r.conflicting_bookings
                    ]
                }
                for r in results
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ BOOKINGS ENDPOINTS ============

@app.get("/api/bookings", response_model=List[BookingResponse])
async def get_all_bookings():
    """Get all bookings"""
    try:
        # Get all rooms to map room_id to room_name
        rooms = {room.room_id: room.name for room in db.list_all_rooms()}

        # For demo, get bookings from all rooms
        all_bookings = []
        for room_id in rooms.keys():
            bookings = db.list_bookings_for_room(room_id)
            all_bookings.extend(bookings)

        return [
            BookingResponse(
                booking_id=b.booking_id,
                room_id=b.room_id,
                user_id=b.user_id,
                title=b.title,
                description=b.description,
                start_time=b.start_time.isoformat(),
                end_time=b.end_time.isoformat(),
                recurrence_type=b.recurrence_type.value,
                status=b.status.value,
                attendees_count=b.attendees_count,
                room_name=rooms.get(b.room_id)
            )
            for b in all_bookings
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/bookings/room/{room_id}", response_model=List[BookingResponse])
async def get_bookings_by_room(room_id: int):
    """Get bookings for a specific room"""
    try:
        room = db.get_room_by_id(room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")

        bookings = db.list_bookings_for_room(room_id)

        return [
            BookingResponse(
                booking_id=b.booking_id,
                room_id=b.room_id,
                user_id=b.user_id,
                title=b.title,
                description=b.description,
                start_time=b.start_time.isoformat(),
                end_time=b.end_time.isoformat(),
                recurrence_type=b.recurrence_type.value,
                status=b.status.value,
                attendees_count=b.attendees_count,
                room_name=room.name
            )
            for b in bookings
        ]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/bookings")
async def create_booking(request: BookingRequest):
    """Create a new booking"""
    try:
        # Get or create user
        user_id = db.get_or_create_user(request.user_email, request.user_name)

        # Create booking
        booking = Booking(
            room_id=request.room_id,
            user_id=user_id,
            title=request.title,
            description=request.description,
            start_time=datetime.fromisoformat(request.start_time),
            end_time=datetime.fromisoformat(request.end_time),
            recurrence_type=RecurrenceType(request.recurrence_type),
            recurrence_end_date=datetime.fromisoformat(request.recurrence_end_date) if request.recurrence_end_date else None,
            attendees_count=request.attendees_count
        )

        if booking.recurrence_type == RecurrenceType.NONE:
            booking_id = db.create_booking(booking)
            booking.booking_id = booking_id
            return {
                "success": True,
                "data": BookingResponse(
                    booking_id=booking.booking_id,
                    room_id=booking.room_id,
                    user_id=booking.user_id,
                    title=booking.title,
                    description=booking.description,
                    start_time=booking.start_time.isoformat(),
                    end_time=booking.end_time.isoformat(),
                    recurrence_type=booking.recurrence_type.value,
                    status=booking.status.value,
                    attendees_count=booking.attendees_count
                ),
                "message": "Booking created successfully"
            }
        else:
            booking_ids = db.create_recurring_bookings(booking)
            return {
                "success": True,
                "message": f"Created {len(booking_ids)} recurring booking(s)",
                "booking_ids": booking_ids
            }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/bookings/{booking_id}")
async def cancel_booking(booking_id: int):
    """Cancel a booking"""
    try:
        success = db.cancel_booking(booking_id)
        if not success:
            raise HTTPException(status_code=404, detail="Booking not found")

        return {"success": True, "message": "Booking cancelled successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ RAG ENDPOINTS ============

@app.get("/api/rag/documents")
async def get_documents():
    """Get list of available documents"""
    try:
        data_dir = Path("data")
        pdf_files = list(data_dir.glob("*.pdf"))

        return {
            "success": True,
            "data": [
                DocumentInfo(
                    name=pdf.name,
                    size=pdf.stat().st_size
                )
                for pdf in pdf_files
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rag/load")
async def load_documents(request: LoadDocumentsRequest):
    """Load documents into RAG pipeline"""
    try:
        rag = get_rag()
        pdf_paths = [f"data/{filename}" for filename in request.filenames]

        # Verify files exist
        for path in pdf_paths:
            if not Path(path).exists():
                raise HTTPException(status_code=404, detail=f"File not found: {path}")

        rag.load_documents(pdf_paths)

        return {
            "success": True,
            "message": f"Loaded {len(request.filenames)} document(s) successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rag/query", response_model=RAGQueryResponse)
async def query_documents(request: RAGQueryRequest):
    """Query documents using RAG"""
    try:
        rag = get_rag()

        result = rag.query(
            question=request.question,
            top_k=request.top_k,
            retrieval_method=request.retrieval_method
        )

        return RAGQueryResponse(
            answer=result['answer'],
            sources=result['sources'],
            chunks_retrieved=result['chunks_retrieved'],
            retrieval_method=result['retrieval_method']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rag/clear")
async def clear_documents():
    """Clear all loaded documents"""
    try:
        rag = get_rag()
        rag.clear_documents()

        return {"success": True, "message": "Documents cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ STARTUP ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
