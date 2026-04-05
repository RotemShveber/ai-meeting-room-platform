"""
Data models for the Meeting Room Booking System
Spec-driven development: Define clear models before implementation
"""

from typing import Optional, List
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class RecurrenceType(str, Enum):
    """Enumeration for recurring booking types"""
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class BookingStatus(str, Enum):
    """Enumeration for booking status"""
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    PENDING = "pending"


class Equipment(str, Enum):
    """Available equipment in meeting rooms"""
    PROJECTOR = "projector"
    VIDEO_CONFERENCE = "video_conference"
    WHITEBOARD = "whiteboard"
    SCREEN = "screen"
    PHONE = "phone"
    COMPUTER = "computer"


class MeetingRoom(BaseModel):
    """Meeting room model with detailed attributes"""
    room_id: Optional[int] = None
    name: str = Field(..., min_length=1, max_length=100)
    capacity: int = Field(..., gt=0, le=1000)
    floor: int = Field(..., ge=0)
    building: str = Field(..., min_length=1, max_length=100)
    equipment: List[Equipment] = Field(default_factory=list)
    description: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Conference Room A",
                "capacity": 12,
                "floor": 3,
                "building": "Main Building",
                "equipment": ["projector", "video_conference", "whiteboard"],
                "description": "Large conference room with AV equipment"
            }
        }


class User(BaseModel):
    """User model for authentication and booking ownership"""
    user_id: Optional[int] = None
    email: str = Field(..., pattern=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    name: str = Field(..., min_length=1, max_length=100)
    department: Optional[str] = None
    created_at: Optional[datetime] = None


class Booking(BaseModel):
    """Booking model with comprehensive features"""
    booking_id: Optional[int] = None
    room_id: int
    user_id: int
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    recurrence_type: RecurrenceType = RecurrenceType.NONE
    recurrence_end_date: Optional[datetime] = None
    parent_booking_id: Optional[int] = None  # For recurring bookings
    status: BookingStatus = BookingStatus.CONFIRMED
    attendees_count: Optional[int] = Field(None, gt=0)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @field_validator('end_time')
    @classmethod
    def validate_end_time(cls, v, info):
        """Ensure end_time is after start_time"""
        if 'start_time' in info.data and v <= info.data['start_time']:
            raise ValueError('end_time must be after start_time')
        return v

    @field_validator('recurrence_end_date')
    @classmethod
    def validate_recurrence_end_date(cls, v, info):
        """Ensure recurrence_end_date is set for recurring bookings"""
        if 'recurrence_type' in info.data:
            if info.data['recurrence_type'] != RecurrenceType.NONE and v is None:
                raise ValueError('recurrence_end_date required for recurring bookings')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "room_id": 1,
                "user_id": 1,
                "title": "Team Standup",
                "description": "Daily team sync meeting",
                "start_time": "2024-04-15T09:00:00",
                "end_time": "2024-04-15T09:30:00",
                "recurrence_type": "daily",
                "recurrence_end_date": "2024-05-15T09:30:00",
                "attendees_count": 8
            }
        }


class AvailabilityQuery(BaseModel):
    """Query model for checking room availability"""
    start_time: datetime
    end_time: datetime
    capacity: Optional[int] = None
    required_equipment: Optional[List[Equipment]] = None
    building: Optional[str] = None
    floor: Optional[int] = None

    @field_validator('end_time')
    @classmethod
    def validate_end_time(cls, v, info):
        """Ensure end_time is after start_time"""
        if 'start_time' in info.data and v <= info.data['start_time']:
            raise ValueError('end_time must be after start_time')
        return v


class BookingConflict(BaseModel):
    """Model for representing booking conflicts"""
    conflicting_booking_id: int
    room_name: str
    conflict_start: datetime
    conflict_end: datetime
    booked_by: str


class RoomAvailability(BaseModel):
    """Model for room availability response"""
    room: MeetingRoom
    is_available: bool
    conflicting_bookings: List[BookingConflict] = Field(default_factory=list)
