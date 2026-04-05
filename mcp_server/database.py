"""
Database layer for Meeting Room Booking System
Uses SQLite with proper indexing and relationships
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from contextlib import contextmanager
from pathlib import Path

try:
    from mcp_server.models import (
        MeetingRoom, User, Booking, AvailabilityQuery,
        RecurrenceType, BookingStatus, Equipment,
        BookingConflict, RoomAvailability
    )
except ImportError:
    from models import (
        MeetingRoom, User, Booking, AvailabilityQuery,
        RecurrenceType, BookingStatus, Equipment,
        BookingConflict, RoomAvailability
    )


class DatabaseManager:
    """Manages all database operations with connection pooling"""

    def __init__(self, db_path: str = "data/meeting_rooms.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.init_database()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def init_database(self):
        """Initialize database schema with proper constraints and indexes"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    department TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)")

            # Create meeting_rooms table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS meeting_rooms (
                    room_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    capacity INTEGER NOT NULL CHECK(capacity > 0),
                    floor INTEGER NOT NULL CHECK(floor >= 0),
                    building TEXT NOT NULL,
                    equipment TEXT,  -- JSON array of equipment
                    description TEXT,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_rooms_capacity ON meeting_rooms(capacity)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_rooms_building ON meeting_rooms(building)")

            # Create bookings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bookings (
                    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    room_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    start_time TIMESTAMP NOT NULL,
                    end_time TIMESTAMP NOT NULL,
                    recurrence_type TEXT DEFAULT 'none',
                    recurrence_end_date TIMESTAMP,
                    parent_booking_id INTEGER,
                    status TEXT DEFAULT 'confirmed',
                    attendees_count INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (room_id) REFERENCES meeting_rooms(room_id),
                    FOREIGN KEY (user_id) REFERENCES users(user_id),
                    FOREIGN KEY (parent_booking_id) REFERENCES bookings(booking_id),
                    CHECK(end_time > start_time),
                    CHECK(status IN ('confirmed', 'cancelled', 'pending'))
                )
            """)
            # Critical indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_bookings_room_time ON bookings(room_id, start_time, end_time)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_bookings_user ON bookings(user_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(status)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_bookings_parent ON bookings(parent_booking_id)")

            conn.commit()

    # ============ USER OPERATIONS ============

    def create_user(self, user: User) -> int:
        """Create a new user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (email, name, department)
                VALUES (?, ?, ?)
            """, (user.email, user.name, user.department))
            return cursor.lastrowid

    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            row = cursor.fetchone()
            if row:
                return User(
                    user_id=row['user_id'],
                    email=row['email'],
                    name=row['name'],
                    department=row['department'],
                    created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
                )
        return None

    def get_or_create_user(self, email: str, name: str, department: str = None) -> int:
        """Get existing user or create new one"""
        user = self.get_user_by_email(email)
        if user:
            return user.user_id
        return self.create_user(User(email=email, name=name, department=department))

    # ============ ROOM OPERATIONS ============

    def create_room(self, room: MeetingRoom) -> int:
        """Create a new meeting room"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            equipment_json = json.dumps([e.value for e in room.equipment])
            cursor.execute("""
                INSERT INTO meeting_rooms (name, capacity, floor, building, equipment, description, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (room.name, room.capacity, room.floor, room.building,
                  equipment_json, room.description, room.is_active))
            return cursor.lastrowid

    def get_room_by_id(self, room_id: int) -> Optional[MeetingRoom]:
        """Get room by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM meeting_rooms WHERE room_id = ?", (room_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_room(row)
        return None

    def get_room_by_name(self, name: str) -> Optional[MeetingRoom]:
        """Get room by name"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM meeting_rooms WHERE name = ?", (name,))
            row = cursor.fetchone()
            if row:
                return self._row_to_room(row)
        return None

    def list_all_rooms(self, active_only: bool = True) -> List[MeetingRoom]:
        """List all meeting rooms"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if active_only:
                cursor.execute("SELECT * FROM meeting_rooms WHERE is_active = 1 ORDER BY name")
            else:
                cursor.execute("SELECT * FROM meeting_rooms ORDER BY name")
            return [self._row_to_room(row) for row in cursor.fetchall()]

    def _row_to_room(self, row) -> MeetingRoom:
        """Convert database row to MeetingRoom model"""
        equipment_list = json.loads(row['equipment']) if row['equipment'] else []
        return MeetingRoom(
            room_id=row['room_id'],
            name=row['name'],
            capacity=row['capacity'],
            floor=row['floor'],
            building=row['building'],
            equipment=[Equipment(e) for e in equipment_list],
            description=row['description'],
            is_active=bool(row['is_active']),
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
        )

    # ============ BOOKING OPERATIONS ============

    def create_booking(self, booking: Booking) -> int:
        """Create a new booking with conflict detection"""
        # Check for conflicts first
        conflicts = self.check_conflicts(
            booking.room_id,
            booking.start_time,
            booking.end_time,
            exclude_booking_id=None
        )

        if conflicts:
            raise ValueError(f"Booking conflict detected: {conflicts}")

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO bookings (
                    room_id, user_id, title, description, start_time, end_time,
                    recurrence_type, recurrence_end_date, parent_booking_id,
                    status, attendees_count
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                booking.room_id, booking.user_id, booking.title, booking.description,
                booking.start_time.isoformat(), booking.end_time.isoformat(),
                booking.recurrence_type.value,
                booking.recurrence_end_date.isoformat() if booking.recurrence_end_date else None,
                booking.parent_booking_id, booking.status.value, booking.attendees_count
            ))
            return cursor.lastrowid

    def create_recurring_bookings(self, booking: Booking) -> List[int]:
        """Create recurring bookings based on recurrence type"""
        if booking.recurrence_type == RecurrenceType.NONE:
            return [self.create_booking(booking)]

        booking_ids = []
        # Create parent booking
        parent_id = self.create_booking(booking)
        booking_ids.append(parent_id)

        # Generate recurring instances
        current_start = booking.start_time
        duration = booking.end_time - booking.start_time

        while current_start < booking.recurrence_end_date:
            # Calculate next occurrence
            if booking.recurrence_type == RecurrenceType.DAILY:
                current_start += timedelta(days=1)
            elif booking.recurrence_type == RecurrenceType.WEEKLY:
                current_start += timedelta(weeks=1)
            elif booking.recurrence_type == RecurrenceType.MONTHLY:
                # Add roughly 30 days (simplified)
                current_start += timedelta(days=30)

            if current_start >= booking.recurrence_end_date:
                break

            # Create recurring instance
            recurring_booking = Booking(
                room_id=booking.room_id,
                user_id=booking.user_id,
                title=booking.title,
                description=booking.description,
                start_time=current_start,
                end_time=current_start + duration,
                recurrence_type=RecurrenceType.NONE,
                parent_booking_id=parent_id,
                status=booking.status,
                attendees_count=booking.attendees_count
            )

            try:
                booking_ids.append(self.create_booking(recurring_booking))
            except ValueError:
                # Skip conflicting recurring instances
                continue

        return booking_ids

    def get_booking_by_id(self, booking_id: int) -> Optional[Booking]:
        """Get booking by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_booking(row)
        return None

    def list_bookings_for_room(self, room_id: int, start_date: datetime = None, end_date: datetime = None) -> List[Booking]:
        """List all bookings for a specific room"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = "SELECT * FROM bookings WHERE room_id = ? AND status != 'cancelled'"
            params = [room_id]

            if start_date and end_date:
                query += " AND start_time >= ? AND end_time <= ?"
                params.extend([start_date.isoformat(), end_date.isoformat()])

            query += " ORDER BY start_time"
            cursor.execute(query, params)
            return [self._row_to_booking(row) for row in cursor.fetchall()]

    def list_bookings_for_user(self, user_id: int) -> List[Booking]:
        """List all bookings for a specific user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM bookings
                WHERE user_id = ? AND status != 'cancelled'
                ORDER BY start_time
            """, (user_id,))
            return [self._row_to_booking(row) for row in cursor.fetchall()]

    def update_booking(self, booking_id: int, **updates) -> bool:
        """Update a booking"""
        allowed_fields = {'title', 'description', 'start_time', 'end_time', 'status', 'attendees_count'}
        update_fields = {k: v for k, v in updates.items() if k in allowed_fields}

        if not update_fields:
            return False

        # If updating time, check conflicts
        if 'start_time' in update_fields or 'end_time' in update_fields:
            booking = self.get_booking_by_id(booking_id)
            if booking:
                new_start = update_fields.get('start_time', booking.start_time)
                new_end = update_fields.get('end_time', booking.end_time)
                conflicts = self.check_conflicts(
                    booking.room_id, new_start, new_end, exclude_booking_id=booking_id
                )
                if conflicts:
                    raise ValueError(f"Update would create conflict: {conflicts}")

        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Convert datetime objects to ISO format
            for key in update_fields:
                if isinstance(update_fields[key], datetime):
                    update_fields[key] = update_fields[key].isoformat()
                elif hasattr(update_fields[key], 'value'):  # Enum
                    update_fields[key] = update_fields[key].value

            update_fields['updated_at'] = datetime.now().isoformat()

            set_clause = ", ".join([f"{k} = ?" for k in update_fields.keys()])
            values = list(update_fields.values()) + [booking_id]

            cursor.execute(f"UPDATE bookings SET {set_clause} WHERE booking_id = ?", values)
            return cursor.rowcount > 0

    def cancel_booking(self, booking_id: int) -> bool:
        """Cancel a booking"""
        return self.update_booking(booking_id, status=BookingStatus.CANCELLED)

    def _row_to_booking(self, row) -> Booking:
        """Convert database row to Booking model"""
        return Booking(
            booking_id=row['booking_id'],
            room_id=row['room_id'],
            user_id=row['user_id'],
            title=row['title'],
            description=row['description'],
            start_time=datetime.fromisoformat(row['start_time']),
            end_time=datetime.fromisoformat(row['end_time']),
            recurrence_type=RecurrenceType(row['recurrence_type']),
            recurrence_end_date=datetime.fromisoformat(row['recurrence_end_date']) if row['recurrence_end_date'] else None,
            parent_booking_id=row['parent_booking_id'],
            status=BookingStatus(row['status']),
            attendees_count=row['attendees_count'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
            updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None
        )

    # ============ AVAILABILITY AND CONFLICT DETECTION ============

    def check_conflicts(self, room_id: int, start_time: datetime, end_time: datetime,
                       exclude_booking_id: Optional[int] = None) -> List[BookingConflict]:
        """Check for booking conflicts"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = """
                SELECT b.booking_id, b.start_time, b.end_time, r.name, u.name as user_name
                FROM bookings b
                JOIN meeting_rooms r ON b.room_id = r.room_id
                JOIN users u ON b.user_id = u.user_id
                WHERE b.room_id = ?
                  AND b.status = 'confirmed'
                  AND (
                    (b.start_time < ? AND b.end_time > ?)
                    OR (b.start_time >= ? AND b.start_time < ?)
                  )
            """
            params = [room_id, end_time.isoformat(), start_time.isoformat(),
                     start_time.isoformat(), end_time.isoformat()]

            if exclude_booking_id:
                query += " AND b.booking_id != ?"
                params.append(exclude_booking_id)

            cursor.execute(query, params)
            conflicts = []
            for row in cursor.fetchall():
                conflicts.append(BookingConflict(
                    conflicting_booking_id=row['booking_id'],
                    room_name=row['name'],
                    conflict_start=datetime.fromisoformat(row['start_time']),
                    conflict_end=datetime.fromisoformat(row['end_time']),
                    booked_by=row['user_name']
                ))
            return conflicts

    def find_available_rooms(self, query: AvailabilityQuery) -> List[RoomAvailability]:
        """Find available rooms matching criteria"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Build query with filters
            sql_query = "SELECT * FROM meeting_rooms WHERE is_active = 1"
            params = []

            if query.capacity:
                sql_query += " AND capacity >= ?"
                params.append(query.capacity)

            if query.building:
                sql_query += " AND building = ?"
                params.append(query.building)

            if query.floor is not None:
                sql_query += " AND floor = ?"
                params.append(query.floor)

            cursor.execute(sql_query, params)
            rooms = [self._row_to_room(row) for row in cursor.fetchall()]

            # Filter by equipment if specified
            if query.required_equipment:
                required_set = set(query.required_equipment)
                rooms = [r for r in rooms if required_set.issubset(set(r.equipment))]

            # Check availability for each room
            results = []
            for room in rooms:
                conflicts = self.check_conflicts(room.room_id, query.start_time, query.end_time)
                results.append(RoomAvailability(
                    room=room,
                    is_available=len(conflicts) == 0,
                    conflicting_bookings=conflicts
                ))

            return results


# Initialize database on module import
def init_database(db_path: str = "data/meeting_rooms.db"):
    """Initialize the database"""
    db = DatabaseManager(db_path)
    return db


if __name__ == "__main__":
    # Test database initialization
    db = init_database()
    print("Database initialized successfully!")
