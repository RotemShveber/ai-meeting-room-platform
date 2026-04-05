"""
FastMCP Server for Meeting Room Booking System
Integrates with Claude Code and other MCP clients
"""

import os
from datetime import datetime
from typing import List, Optional
from mcp.server.fastmcp import FastMCP

try:
    from mcp_server.database import DatabaseManager
    from mcp_server.models import (
        MeetingRoom, User, Booking, AvailabilityQuery,
        RecurrenceType, BookingStatus, Equipment
    )
except ImportError:
    from database import DatabaseManager
    from models import (
        MeetingRoom, User, Booking, AvailabilityQuery,
        RecurrenceType, BookingStatus, Equipment
    )

# Initialize FastMCP server
mcp = FastMCP("Meeting Room Booking System")

# Initialize database
db_path = os.getenv("DATABASE_PATH", "data/meeting_rooms.db")
db = DatabaseManager(db_path)


# ============ ROOM MANAGEMENT TOOLS ============

@mcp.tool()
def create_meeting_room(
    name: str,
    capacity: int,
    floor: int,
    building: str,
    equipment: List[str] = None,
    description: str = None
) -> str:
    """
    Create a new meeting room with detailed information.

    Args:
        name: Unique name for the meeting room
        capacity: Maximum number of people the room can accommodate
        floor: Floor number where the room is located
        building: Building name
        equipment: List of available equipment (projector, video_conference, whiteboard, etc.)
        description: Optional description of the room

    Returns:
        Confirmation message with room ID
    """
    try:
        equipment_list = [Equipment(e) for e in (equipment or [])]
        room = MeetingRoom(
            name=name,
            capacity=capacity,
            floor=floor,
            building=building,
            equipment=equipment_list,
            description=description
        )
        room_id = db.create_room(room)
        return f"✓ Meeting room '{name}' created successfully (ID: {room_id})"
    except Exception as e:
        return f"✗ Error creating room: {str(e)}"


@mcp.tool()
def list_meeting_rooms(building: str = None, min_capacity: int = None) -> str:
    """
    List all available meeting rooms with optional filters.

    Args:
        building: Filter by building name
        min_capacity: Filter by minimum capacity

    Returns:
        Formatted list of meeting rooms
    """
    try:
        rooms = db.list_all_rooms()

        # Apply filters
        if building:
            rooms = [r for r in rooms if r.building.lower() == building.lower()]
        if min_capacity:
            rooms = [r for r in rooms if r.capacity >= min_capacity]

        if not rooms:
            return "No meeting rooms found matching criteria."

        result = f"Found {len(rooms)} meeting room(s):\n\n"
        for room in rooms:
            equipment_str = ", ".join([e.value for e in room.equipment])
            result += f"📍 {room.name}\n"
            result += f"   • Location: {room.building}, Floor {room.floor}\n"
            result += f"   • Capacity: {room.capacity} people\n"
            result += f"   • Equipment: {equipment_str or 'None'}\n"
            if room.description:
                result += f"   • Description: {room.description}\n"
            result += "\n"

        return result
    except Exception as e:
        return f"✗ Error listing rooms: {str(e)}"


# ============ BOOKING MANAGEMENT TOOLS ============

@mcp.tool()
def book_meeting_room(
    room_name: str,
    start_time: str,
    end_time: str,
    user_email: str,
    title: str,
    user_name: str = None,
    description: str = None,
    recurrence: str = "none",
    recurrence_end_date: str = None,
    attendees_count: int = None
) -> str:
    """
    Book a meeting room with optional recurring schedule.

    Args:
        room_name: Name of the meeting room to book
        start_time: Start time in ISO format (e.g., "2024-04-15T14:00:00")
        end_time: End time in ISO format
        user_email: Email of the person making the booking
        title: Title/purpose of the meeting
        user_name: Name of the user (optional, will use email if not provided)
        description: Optional description of the meeting
        recurrence: Recurrence type: "none", "daily", "weekly", or "monthly"
        recurrence_end_date: End date for recurring bookings (ISO format)
        attendees_count: Expected number of attendees

    Returns:
        Confirmation message with booking details
    """
    try:
        # Get or create user
        user_id = db.get_or_create_user(user_email, user_name or user_email.split('@')[0])

        # Get room
        room = db.get_room_by_name(room_name)
        if not room:
            return f"✗ Room '{room_name}' not found"

        # Parse times
        start_dt = datetime.fromisoformat(start_time)
        end_dt = datetime.fromisoformat(end_time)

        # Check capacity
        if attendees_count and attendees_count > room.capacity:
            return f"✗ Room capacity ({room.capacity}) exceeded. Requested: {attendees_count}"

        # Create booking
        booking = Booking(
            room_id=room.room_id,
            user_id=user_id,
            title=title,
            description=description,
            start_time=start_dt,
            end_time=end_dt,
            recurrence_type=RecurrenceType(recurrence),
            recurrence_end_date=datetime.fromisoformat(recurrence_end_date) if recurrence_end_date else None,
            attendees_count=attendees_count
        )

        if booking.recurrence_type == RecurrenceType.NONE:
            booking_id = db.create_booking(booking)
            return (f"✓ Booking confirmed!\n"
                   f"   • Room: {room_name}\n"
                   f"   • Time: {start_dt.strftime('%Y-%m-%d %H:%M')} - {end_dt.strftime('%H:%M')}\n"
                   f"   • Booking ID: {booking_id}")
        else:
            booking_ids = db.create_recurring_bookings(booking)
            return (f"✓ Recurring booking confirmed!\n"
                   f"   • Room: {room_name}\n"
                   f"   • Recurrence: {recurrence}\n"
                   f"   • Created {len(booking_ids)} booking(s)\n"
                   f"   • Parent Booking ID: {booking_ids[0]}")

    except ValueError as e:
        return f"✗ Booking failed: {str(e)}"
    except Exception as e:
        return f"✗ Error creating booking: {str(e)}"


@mcp.tool()
def check_room_availability(
    start_time: str,
    end_time: str,
    capacity: int = None,
    building: str = None,
    floor: int = None,
    required_equipment: List[str] = None
) -> str:
    """
    Find available meeting rooms for a specific time slot.

    Args:
        start_time: Start time in ISO format
        end_time: End time in ISO format
        capacity: Minimum required capacity
        building: Filter by building
        floor: Filter by floor number
        required_equipment: List of required equipment

    Returns:
        List of available rooms with details
    """
    try:
        start_dt = datetime.fromisoformat(start_time)
        end_dt = datetime.fromisoformat(end_time)

        equipment_list = [Equipment(e) for e in (required_equipment or [])]

        query = AvailabilityQuery(
            start_time=start_dt,
            end_time=end_dt,
            capacity=capacity,
            building=building,
            floor=floor,
            required_equipment=equipment_list
        )

        results = db.find_available_rooms(query)

        if not results:
            return "No rooms match your criteria."

        available = [r for r in results if r.is_available]
        unavailable = [r for r in results if not r.is_available]

        output = f"Room availability for {start_dt.strftime('%Y-%m-%d %H:%M')} - {end_dt.strftime('%H:%M')}:\n\n"

        if available:
            output += f"✓ AVAILABLE ROOMS ({len(available)}):\n\n"
            for result in available:
                room = result.room
                equipment_str = ", ".join([e.value for e in room.equipment])
                output += f"  📍 {room.name}\n"
                output += f"     • Location: {room.building}, Floor {room.floor}\n"
                output += f"     • Capacity: {room.capacity} people\n"
                output += f"     • Equipment: {equipment_str or 'None'}\n\n"

        if unavailable:
            output += f"\n✗ UNAVAILABLE ROOMS ({len(unavailable)}):\n\n"
            for result in unavailable:
                room = result.room
                output += f"  📍 {room.name} - Booked\n"
                for conflict in result.conflicting_bookings:
                    output += f"     • {conflict.conflict_start.strftime('%H:%M')}-{conflict.conflict_end.strftime('%H:%M')} by {conflict.booked_by}\n"
                output += "\n"

        return output

    except Exception as e:
        return f"✗ Error checking availability: {str(e)}"


@mcp.tool()
def list_bookings(
    room_name: str = None,
    user_email: str = None,
    start_date: str = None,
    end_date: str = None
) -> str:
    """
    List bookings for a specific room or user.

    Args:
        room_name: Filter by room name
        user_email: Filter by user email
        start_date: Filter bookings from this date (ISO format)
        end_date: Filter bookings until this date (ISO format)

    Returns:
        List of bookings with details
    """
    try:
        bookings = []

        if room_name:
            room = db.get_room_by_name(room_name)
            if not room:
                return f"✗ Room '{room_name}' not found"

            start_dt = datetime.fromisoformat(start_date) if start_date else None
            end_dt = datetime.fromisoformat(end_date) if end_date else None
            bookings = db.list_bookings_for_room(room.room_id, start_dt, end_dt)

        elif user_email:
            user = db.get_user_by_email(user_email)
            if not user:
                return f"✗ User '{user_email}' not found"
            bookings = db.list_bookings_for_user(user.user_id)

        else:
            return "✗ Please provide either room_name or user_email"

        if not bookings:
            return "No bookings found."

        output = f"Found {len(bookings)} booking(s):\n\n"
        for booking in bookings:
            room = db.get_room_by_id(booking.room_id)
            user = db.get_user_by_email("")  # Would need to fetch by user_id
            output += f"📅 Booking ID: {booking.booking_id}\n"
            output += f"   • Title: {booking.title}\n"
            output += f"   • Room: {room.name if room else 'Unknown'}\n"
            output += f"   • Time: {booking.start_time.strftime('%Y-%m-%d %H:%M')} - {booking.end_time.strftime('%H:%M')}\n"
            output += f"   • Status: {booking.status.value}\n"
            if booking.attendees_count:
                output += f"   • Attendees: {booking.attendees_count}\n"
            output += "\n"

        return output

    except Exception as e:
        return f"✗ Error listing bookings: {str(e)}"


@mcp.tool()
def modify_booking(
    booking_id: int,
    new_start_time: str = None,
    new_end_time: str = None,
    new_title: str = None,
    new_description: str = None
) -> str:
    """
    Modify an existing booking.

    Args:
        booking_id: ID of the booking to modify
        new_start_time: New start time (ISO format)
        new_end_time: New end time (ISO format)
        new_title: New title
        new_description: New description

    Returns:
        Confirmation message
    """
    try:
        booking = db.get_booking_by_id(booking_id)
        if not booking:
            return f"✗ Booking {booking_id} not found"

        updates = {}
        if new_start_time:
            updates['start_time'] = datetime.fromisoformat(new_start_time)
        if new_end_time:
            updates['end_time'] = datetime.fromisoformat(new_end_time)
        if new_title:
            updates['title'] = new_title
        if new_description:
            updates['description'] = new_description

        if not updates:
            return "✗ No changes specified"

        success = db.update_booking(booking_id, **updates)
        if success:
            return f"✓ Booking {booking_id} updated successfully"
        return f"✗ Failed to update booking {booking_id}"

    except ValueError as e:
        return f"✗ Update failed: {str(e)}"
    except Exception as e:
        return f"✗ Error updating booking: {str(e)}"


@mcp.tool()
def cancel_booking(booking_id: int) -> str:
    """
    Cancel an existing booking.

    Args:
        booking_id: ID of the booking to cancel

    Returns:
        Confirmation message
    """
    try:
        booking = db.get_booking_by_id(booking_id)
        if not booking:
            return f"✗ Booking {booking_id} not found"

        success = db.cancel_booking(booking_id)
        if success:
            return f"✓ Booking {booking_id} cancelled successfully"
        return f"✗ Failed to cancel booking {booking_id}"

    except Exception as e:
        return f"✗ Error cancelling booking: {str(e)}"


# ============ SERVER STARTUP ============

if __name__ == "__main__":
    print("🚀 Starting Meeting Room Booking MCP Server...")
    print(f"📁 Database: {db_path}")
    print("✅ Server ready for connections")
    mcp.run()
