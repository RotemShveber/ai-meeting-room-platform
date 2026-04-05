"""
CLI Interface for Meeting Room Booking System
Provides command-line access to MCP server functionality
"""

import argparse
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

try:
    from mcp_server.database import DatabaseManager
    from mcp_server.models import MeetingRoom, User, Booking, Equipment, RecurrenceType, AvailabilityQuery
except ImportError:
    from database import DatabaseManager
    from models import MeetingRoom, User, Booking, Equipment, RecurrenceType, AvailabilityQuery


class BookingCLI:
    """Command-line interface for booking system"""

    def __init__(self, db_path: str = "data/meeting_rooms.db"):
        self.db = DatabaseManager(db_path)

    def list_rooms(self, args):
        """List all meeting rooms"""
        rooms = self.db.list_all_rooms()

        if not rooms:
            print("No meeting rooms found.")
            return

        print(f"\n{'='*80}")
        print(f"MEETING ROOMS ({len(rooms)} total)")
        print(f"{'='*80}\n")

        for room in rooms:
            equipment_str = ", ".join([e.value for e in room.equipment])
            print(f"📍 {room.name} (ID: {room.room_id})")
            print(f"   Location: {room.building}, Floor {room.floor}")
            print(f"   Capacity: {room.capacity} people")
            print(f"   Equipment: {equipment_str or 'None'}")
            if room.description:
                print(f"   Description: {room.description}")
            print()

    def book_room(self, args):
        """Book a meeting room"""
        try:
            # Get or create user
            user_id = self.db.get_or_create_user(
                args.user_email,
                args.user_name or args.user_email.split('@')[0]
            )

            # Get room
            room = self.db.get_room_by_name(args.room_name)
            if not room:
                print(f"✗ Room '{args.room_name}' not found")
                return

            # Parse times
            start_time = datetime.fromisoformat(args.start_time)
            end_time = datetime.fromisoformat(args.end_time)

            # Create booking
            booking = Booking(
                room_id=room.room_id,
                user_id=user_id,
                title=args.title,
                description=args.description,
                start_time=start_time,
                end_time=end_time,
                recurrence_type=RecurrenceType(args.recurrence) if args.recurrence else RecurrenceType.NONE,
                recurrence_end_date=datetime.fromisoformat(args.recurrence_end) if args.recurrence_end else None,
                attendees_count=args.attendees
            )

            if booking.recurrence_type == RecurrenceType.NONE:
                booking_id = self.db.create_booking(booking)
                print(f"\n✓ Booking confirmed!")
                print(f"   Room: {args.room_name}")
                print(f"   Time: {start_time.strftime('%Y-%m-%d %H:%M')} - {end_time.strftime('%H:%M')}")
                print(f"   Booking ID: {booking_id}\n")
            else:
                booking_ids = self.db.create_recurring_bookings(booking)
                print(f"\n✓ Recurring booking confirmed!")
                print(f"   Room: {args.room_name}")
                print(f"   Recurrence: {args.recurrence}")
                print(f"   Created {len(booking_ids)} booking(s)")
                print(f"   Parent Booking ID: {booking_ids[0]}\n")

        except ValueError as e:
            print(f"\n✗ Booking failed: {e}\n")
        except Exception as e:
            print(f"\n✗ Error: {e}\n")

    def check_availability(self, args):
        """Check room availability"""
        try:
            start_time = datetime.fromisoformat(args.start_time)
            end_time = datetime.fromisoformat(args.end_time)

            query = AvailabilityQuery(
                start_time=start_time,
                end_time=end_time,
                capacity=args.capacity,
                building=args.building,
                floor=args.floor
            )

            results = self.db.find_available_rooms(query)

            print(f"\n{'='*80}")
            print(f"ROOM AVAILABILITY")
            print(f"Time: {start_time.strftime('%Y-%m-%d %H:%M')} - {end_time.strftime('%H:%M')}")
            print(f"{'='*80}\n")

            available = [r for r in results if r.is_available]
            unavailable = [r for r in results if not r.is_available]

            if available:
                print(f"✓ AVAILABLE ROOMS ({len(available)}):\n")
                for result in available:
                    room = result.room
                    equipment_str = ", ".join([e.value for e in room.equipment])
                    print(f"  📍 {room.name}")
                    print(f"     Location: {room.building}, Floor {room.floor}")
                    print(f"     Capacity: {room.capacity} people")
                    print(f"     Equipment: {equipment_str or 'None'}\n")

            if unavailable:
                print(f"\n✗ UNAVAILABLE ROOMS ({len(unavailable)}):\n")
                for result in unavailable:
                    room = result.room
                    print(f"  📍 {room.name} - Booked")
                    for conflict in result.conflicting_bookings:
                        print(f"     {conflict.conflict_start.strftime('%H:%M')}-{conflict.conflict_end.strftime('%H:%M')} by {conflict.booked_by}")
                    print()

            if not results:
                print("No rooms match your criteria.\n")

        except Exception as e:
            print(f"\n✗ Error: {e}\n")

    def list_bookings(self, args):
        """List bookings"""
        try:
            if args.room_name:
                room = self.db.get_room_by_name(args.room_name)
                if not room:
                    print(f"\n✗ Room '{args.room_name}' not found\n")
                    return

                start_date = datetime.fromisoformat(args.start_date) if args.start_date else None
                end_date = datetime.fromisoformat(args.end_date) if args.end_date else None
                bookings = self.db.list_bookings_for_room(room.room_id, start_date, end_date)

            elif args.user_email:
                user = self.db.get_user_by_email(args.user_email)
                if not user:
                    print(f"\n✗ User '{args.user_email}' not found\n")
                    return
                bookings = self.db.list_bookings_for_user(user.user_id)

            else:
                print("\n✗ Provide --room-name or --user-email\n")
                return

            if not bookings:
                print("\nNo bookings found.\n")
                return

            print(f"\n{'='*80}")
            print(f"BOOKINGS ({len(bookings)} total)")
            print(f"{'='*80}\n")

            for booking in bookings:
                room = self.db.get_room_by_id(booking.room_id)
                print(f"📅 Booking ID: {booking.booking_id}")
                print(f"   Title: {booking.title}")
                print(f"   Room: {room.name if room else 'Unknown'}")
                print(f"   Time: {booking.start_time.strftime('%Y-%m-%d %H:%M')} - {booking.end_time.strftime('%H:%M')}")
                print(f"   Status: {booking.status.value}")
                if booking.attendees_count:
                    print(f"   Attendees: {booking.attendees_count}")
                print()

        except Exception as e:
            print(f"\n✗ Error: {e}\n")

    def cancel_booking(self, args):
        """Cancel a booking"""
        try:
            success = self.db.cancel_booking(args.booking_id)
            if success:
                print(f"\n✓ Booking {args.booking_id} cancelled successfully\n")
            else:
                print(f"\n✗ Failed to cancel booking {args.booking_id}\n")
        except Exception as e:
            print(f"\n✗ Error: {e}\n")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Meeting Room Booking System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # List rooms command
    parser_list = subparsers.add_parser('list-rooms', help='List all meeting rooms')

    # Book room command
    parser_book = subparsers.add_parser('book', help='Book a meeting room')
    parser_book.add_argument('room_name', help='Name of the room to book')
    parser_book.add_argument('start_time', help='Start time (ISO format: 2024-04-15T14:00:00)')
    parser_book.add_argument('end_time', help='End time (ISO format)')
    parser_book.add_argument('user_email', help='User email address')
    parser_book.add_argument('title', help='Meeting title')
    parser_book.add_argument('--user-name', help='User full name')
    parser_book.add_argument('--description', help='Meeting description')
    parser_book.add_argument('--recurrence', choices=['daily', 'weekly', 'monthly'], help='Recurrence type')
    parser_book.add_argument('--recurrence-end', help='End date for recurring bookings (ISO format)')
    parser_book.add_argument('--attendees', type=int, help='Number of attendees')

    # Check availability command
    parser_avail = subparsers.add_parser('check-availability', help='Check room availability')
    parser_avail.add_argument('start_time', help='Start time (ISO format)')
    parser_avail.add_argument('end_time', help='End time (ISO format)')
    parser_avail.add_argument('--capacity', type=int, help='Minimum required capacity')
    parser_avail.add_argument('--building', help='Filter by building')
    parser_avail.add_argument('--floor', type=int, help='Filter by floor')

    # List bookings command
    parser_list_bookings = subparsers.add_parser('list-bookings', help='List bookings')
    parser_list_bookings.add_argument('--room-name', help='Filter by room name')
    parser_list_bookings.add_argument('--user-email', help='Filter by user email')
    parser_list_bookings.add_argument('--start-date', help='Filter from date (ISO format)')
    parser_list_bookings.add_argument('--end-date', help='Filter to date (ISO format)')

    # Cancel booking command
    parser_cancel = subparsers.add_parser('cancel', help='Cancel a booking')
    parser_cancel.add_argument('booking_id', type=int, help='Booking ID to cancel')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Initialize CLI
    cli = BookingCLI()

    # Route to appropriate handler
    if args.command == 'list-rooms':
        cli.list_rooms(args)
    elif args.command == 'book':
        cli.book_room(args)
    elif args.command == 'check-availability':
        cli.check_availability(args)
    elif args.command == 'list-bookings':
        cli.list_bookings(args)
    elif args.command == 'cancel':
        cli.cancel_booking(args)


if __name__ == "__main__":
    main()
