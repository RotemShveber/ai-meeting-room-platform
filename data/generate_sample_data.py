"""
Generate sample data for MCP Server
Creates realistic meeting rooms, users, and bookings
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from mcp_server.database import DatabaseManager
from mcp_server.models import MeetingRoom, User, Booking, Equipment, RecurrenceType


def generate_sample_data():
    """Generate comprehensive sample data"""
    print("="*70)
    print("GENERATING SAMPLE DATA FOR MCP SERVER")
    print("="*70 + "\n")

    # Initialize database
    db = DatabaseManager("data/meeting_rooms.db")

    # Sample Meeting Rooms
    print("Creating meeting rooms...")
    rooms = [
        MeetingRoom(
            name="Executive Board Room",
            capacity=20,
            floor=10,
            building="Main Building",
            equipment=[Equipment.PROJECTOR, Equipment.VIDEO_CONFERENCE, Equipment.WHITEBOARD, Equipment.SCREEN],
            description="Large executive meeting room with full AV setup"
        ),
        MeetingRoom(
            name="Conference Room A",
            capacity=12,
            floor=5,
            building="Main Building",
            equipment=[Equipment.PROJECTOR, Equipment.VIDEO_CONFERENCE, Equipment.WHITEBOARD],
            description="Mid-size conference room ideal for team meetings"
        ),
        MeetingRoom(
            name="Conference Room B",
            capacity=8,
            floor=5,
            building="Main Building",
            equipment=[Equipment.SCREEN, Equipment.WHITEBOARD],
            description="Smaller conference room for focused team discussions"
        ),
        MeetingRoom(
            name="Innovation Lab",
            capacity=15,
            floor=3,
            building="R&D Building",
            equipment=[Equipment.WHITEBOARD, Equipment.COMPUTER, Equipment.PROJECTOR],
            description="Creative space with flexible seating for brainstorming"
        ),
        MeetingRoom(
            name="Training Room 1",
            capacity=30,
            floor=2,
            building="Main Building",
            equipment=[Equipment.PROJECTOR, Equipment.SCREEN, Equipment.VIDEO_CONFERENCE],
            description="Large training room with theater-style seating"
        ),
        MeetingRoom(
            name="Huddle Room Alpha",
            capacity=4,
            floor=6,
            building="Main Building",
            equipment=[Equipment.SCREEN],
            description="Quick meeting space for small team huddles"
        ),
        MeetingRoom(
            name="Huddle Room Beta",
            capacity=4,
            floor=6,
            building="Main Building",
            equipment=[Equipment.SCREEN, Equipment.WHITEBOARD],
            description="Quick meeting space for small team huddles"
        ),
        MeetingRoom(
            name="Customer Meeting Room",
            capacity=10,
            floor=1,
            building="Main Building",
            equipment=[Equipment.PROJECTOR, Equipment.VIDEO_CONFERENCE, Equipment.SCREEN, Equipment.PHONE],
            description="Professional space for client meetings"
        ),
        MeetingRoom(
            name="Workshop Space",
            capacity=25,
            floor=1,
            building="R&D Building",
            equipment=[Equipment.WHITEBOARD, Equipment.PROJECTOR],
            description="Large open space for workshops and collaborative sessions"
        ),
        MeetingRoom(
            name="Phone Booth 1",
            capacity=1,
            floor=7,
            building="Main Building",
            equipment=[Equipment.PHONE],
            description="Private phone booth for confidential calls"
        )
    ]

    room_ids = {}
    for room in rooms:
        try:
            room_id = db.create_room(room)
            room_ids[room.name] = room_id
            print(f"  ✓ Created: {room.name} (ID: {room_id})")
        except Exception as e:
            print(f"  ✗ Error creating {room.name}: {e}")

    # Sample Users
    print("\nCreating users...")
    users = [
        User(email="john.smith@siemens.com", name="John Smith", department="Engineering"),
        User(email="sarah.johnson@siemens.com", name="Sarah Johnson", department="Product Management"),
        User(email="michael.chen@siemens.com", name="Michael Chen", department="Engineering"),
        User(email="emma.wilson@siemens.com", name="Emma Wilson", department="Data Science"),
        User(email="david.brown@siemens.com", name="David Brown", department="Sales"),
        User(email="lisa.anderson@siemens.com", name="Lisa Anderson", department="HR"),
        User(email="robert.garcia@siemens.com", name="Robert Garcia", department="Operations"),
        User(email="jennifer.lee@siemens.com", name="Jennifer Lee", department="Marketing"),
    ]

    user_ids = {}
    for user in users:
        try:
            user_id = db.create_user(user)
            user_ids[user.email] = user_id
            print(f"  ✓ Created: {user.name} ({user.email})")
        except Exception as e:
            # User might already exist
            existing_user = db.get_user_by_email(user.email)
            if existing_user:
                user_ids[user.email] = existing_user.user_id
                print(f"  ℹ  Exists: {user.name} ({user.email})")
            else:
                print(f"  ✗ Error creating {user.email}: {e}")

    # Sample Bookings
    print("\nCreating bookings...")

    # Base date: tomorrow
    tomorrow = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=1)

    sample_bookings = [
        # Tomorrow's meetings
        Booking(
            room_id=room_ids["Conference Room A"],
            user_id=user_ids["john.smith@siemens.com"],
            title="Sprint Planning",
            description="Q2 Sprint planning session",
            start_time=tomorrow.replace(hour=9, minute=0),
            end_time=tomorrow.replace(hour=10, minute=30),
            recurrence_type=RecurrenceType.NONE,
            attendees_count=10
        ),
        Booking(
            room_id=room_ids["Executive Board Room"],
            user_id=user_ids["sarah.johnson@siemens.com"],
            title="Quarterly Business Review",
            description="Q1 results and Q2 planning",
            start_time=tomorrow.replace(hour=14, minute=0),
            end_time=tomorrow.replace(hour=16, minute=0),
            recurrence_type=RecurrenceType.NONE,
            attendees_count=15
        ),
        Booking(
            room_id=room_ids["Huddle Room Alpha"],
            user_id=user_ids["michael.chen@siemens.com"],
            title="1:1 with Manager",
            description="Weekly check-in",
            start_time=tomorrow.replace(hour=11, minute=0),
            end_time=tomorrow.replace(hour=11, minute=30),
            recurrence_type=RecurrenceType.NONE,
            attendees_count=2
        ),

        # Recurring daily standup
        Booking(
            room_id=room_ids["Huddle Room Beta"],
            user_id=user_ids["emma.wilson@siemens.com"],
            title="Team Standup",
            description="Daily team sync",
            start_time=tomorrow.replace(hour=9, minute=30),
            end_time=tomorrow.replace(hour=9, minute=45),
            recurrence_type=RecurrenceType.DAILY,
            recurrence_end_date=tomorrow + timedelta(days=14),
            attendees_count=4
        ),

        # Recurring weekly meeting
        Booking(
            room_id=room_ids["Training Room 1"],
            user_id=user_ids["lisa.anderson@siemens.com"],
            title="All Hands Meeting",
            description="Weekly company update",
            start_time=tomorrow.replace(hour=16, minute=0),
            end_time=tomorrow.replace(hour=17, minute=0),
            recurrence_type=RecurrenceType.WEEKLY,
            recurrence_end_date=tomorrow + timedelta(weeks=8),
            attendees_count=25
        ),

        # Customer meeting
        Booking(
            room_id=room_ids["Customer Meeting Room"],
            user_id=user_ids["david.brown@siemens.com"],
            title="Client Demo - Acme Corp",
            description="Product demonstration for potential client",
            start_time=tomorrow.replace(hour=10, minute=0),
            end_time=tomorrow.replace(hour=11, minute=30),
            recurrence_type=RecurrenceType.NONE,
            attendees_count=6
        ),

        # Workshop
        Booking(
            room_id=room_ids["Workshop Space"],
            user_id=user_ids["jennifer.lee@siemens.com"],
            title="Design Thinking Workshop",
            description="Product innovation workshop",
            start_time=tomorrow.replace(hour=13, minute=0),
            end_time=tomorrow.replace(hour=17, minute=0),
            recurrence_type=RecurrenceType.NONE,
            attendees_count=20
        ),
    ]

    for booking in sample_bookings:
        try:
            if booking.recurrence_type == RecurrenceType.NONE:
                booking_id = db.create_booking(booking)
                print(f"  ✓ Created: {booking.title} (ID: {booking_id})")
            else:
                booking_ids = db.create_recurring_bookings(booking)
                print(f"  ✓ Created recurring: {booking.title} ({len(booking_ids)} instances)")
        except Exception as e:
            print(f"  ✗ Error creating booking '{booking.title}': {e}")

    print("\n" + "="*70)
    print("SAMPLE DATA GENERATION COMPLETE")
    print("="*70)
    print(f"\n✓ Created {len(rooms)} meeting rooms")
    print(f"✓ Created {len(users)} users")
    print(f"✓ Created {len(sample_bookings)} booking(s)")
    print("\nDatabase location: data/meeting_rooms.db")
    print("="*70 + "\n")


if __name__ == "__main__":
    generate_sample_data()
