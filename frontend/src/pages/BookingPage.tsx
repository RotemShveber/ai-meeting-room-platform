import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Calendar, MapPin, Users, Search } from 'lucide-react';
import { Card, Button, Input, Modal, LoadingSpinner } from '../components';
import { roomsApi, bookingsApi } from '../services/api';
import type { MeetingRoom, Booking, RoomAvailability } from '../types';
import { format } from 'date-fns';

const BookingPage = () => {
  const navigate = useNavigate();
  const [rooms, setRooms] = useState<MeetingRoom[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [showBookModal, setShowBookModal] = useState(false);
  const [selectedRoom, setSelectedRoom] = useState<MeetingRoom | null>(null);
  const [searchCapacity, setSearchCapacity] = useState('');
  const [searchName, setSearchName] = useState('');
  const [searchBuilding, setSearchBuilding] = useState('');
  const [searchEquipment, setSearchEquipment] = useState('');

  // Booking form state
  const [bookingForm, setBookingForm] = useState({
    title: '',
    userEmail: '',
    userName: '',
    startTime: '',
    endTime: '',
    attendees: '',
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [roomsData, bookingsData] = await Promise.all([
        roomsApi.getAllRooms(),
        bookingsApi.getAllBookings(),
      ]);
      setRooms(roomsData);
      setBookings(bookingsData);
    } catch (error) {
      console.error('Error fetching data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleBookRoom = async () => {
    if (!selectedRoom) return;

    try {
      await bookingsApi.createBooking({
        room_id: selectedRoom.room_id,
        user_email: bookingForm.userEmail,
        user_name: bookingForm.userName,
        title: bookingForm.title,
        start_time: bookingForm.startTime,
        end_time: bookingForm.endTime,
        attendees_count: parseInt(bookingForm.attendees) || undefined,
      });

      setShowBookModal(false);
      setSelectedRoom(null);
      setBookingForm({
        title: '',
        userEmail: '',
        userName: '',
        startTime: '',
        endTime: '',
        attendees: '',
      });
      fetchData();
    } catch (error) {
      console.error('Error creating booking:', error);
      alert('Failed to create booking. Please check for conflicts.');
    }
  };

  const filteredRooms = rooms.filter(room => {
    // Filter by capacity
    if (searchCapacity && room.capacity < parseInt(searchCapacity)) return false;

    // Filter by name
    if (searchName && !room.name.toLowerCase().includes(searchName.toLowerCase())) return false;

    // Filter by building
    if (searchBuilding && !room.building.toLowerCase().includes(searchBuilding.toLowerCase())) return false;

    // Filter by equipment
    if (searchEquipment) {
      const hasEquipment = room.equipment.some(eq =>
        eq.toLowerCase().includes(searchEquipment.toLowerCase())
      );
      if (!hasEquipment) return false;
    }

    return true;
  });

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-ios-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-ios-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Button variant="secondary" onClick={() => navigate('/')}>
                <ArrowLeft className="w-5 h-5" />
              </Button>
              <div>
                <h1 className="text-3xl font-bold text-ios-gray-900">Meeting Room Booking</h1>
                <p className="text-ios-gray-600 mt-1">Book rooms with real-time availability</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Rooms List */}
          <div className="lg:col-span-2 space-y-6">
            {/* Search Filters */}
            <Card>
              <div className="space-y-4">
                <div className="flex items-center gap-2 mb-4">
                  <Search className="w-5 h-5 text-ios-gray-600" />
                  <h3 className="text-lg font-semibold text-ios-gray-900">Search & Filter Rooms</h3>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <Input
                    placeholder="Search by room name..."
                    value={searchName}
                    onChange={(e) => setSearchName(e.target.value)}
                  />
                  <Input
                    placeholder="Minimum capacity"
                    type="number"
                    value={searchCapacity}
                    onChange={(e) => setSearchCapacity(e.target.value)}
                  />
                  <Input
                    placeholder="Search by building..."
                    value={searchBuilding}
                    onChange={(e) => setSearchBuilding(e.target.value)}
                  />
                  <Input
                    placeholder="Search by equipment..."
                    value={searchEquipment}
                    onChange={(e) => setSearchEquipment(e.target.value)}
                  />
                </div>
                {(searchName || searchCapacity || searchBuilding || searchEquipment) && (
                  <div className="flex items-center justify-between pt-2 border-t border-ios-gray-200">
                    <span className="text-sm text-ios-gray-600">
                      Found {filteredRooms.length} room{filteredRooms.length !== 1 ? 's' : ''}
                    </span>
                    <Button
                      variant="secondary"
                      onClick={() => {
                        setSearchName('');
                        setSearchCapacity('');
                        setSearchBuilding('');
                        setSearchEquipment('');
                      }}
                    >
                      Clear Filters
                    </Button>
                  </div>
                )}
              </div>
            </Card>

            {/* Rooms Grid */}
            <div className="grid gap-4">
              {filteredRooms.map((room) => (
                <Card key={room.room_id} padding="lg" hover>
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="text-xl font-semibold text-ios-gray-900 mb-2">
                        {room.name}
                      </h3>
                      <div className="space-y-2 text-ios-gray-600">
                        <div className="flex items-center gap-2">
                          <MapPin className="w-4 h-4" />
                          <span>{room.building}, Floor {room.floor}</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <Users className="w-4 h-4" />
                          <span>Capacity: {room.capacity} people</span>
                        </div>
                        {room.equipment.length > 0 && (
                          <div className="flex flex-wrap gap-2 mt-2">
                            {room.equipment.map((eq, i) => (
                              <span
                                key={i}
                                className="px-2 py-1 bg-ios-blue/10 text-ios-blue text-xs rounded-full"
                              >
                                {eq}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                    <Button
                      variant="primary"
                      onClick={() => {
                        setSelectedRoom(room);
                        setShowBookModal(true);
                      }}
                    >
                      Book
                    </Button>
                  </div>
                </Card>
              ))}
            </div>
          </div>

          {/* Bookings Sidebar */}
          <div className="space-y-6">
            <Card padding="lg">
              <h3 className="text-lg font-semibold text-ios-gray-900 mb-4 flex items-center gap-2">
                <Calendar className="w-5 h-5" />
                Upcoming Bookings
              </h3>
              <div className="space-y-3">
                {bookings.slice(0, 5).map((booking) => (
                  <div
                    key={booking.booking_id}
                    className="p-3 bg-ios-gray-50 rounded-ios"
                  >
                    <div className="font-medium text-ios-gray-900 text-sm mb-1">
                      {booking.title}
                    </div>
                    <div className="text-xs text-ios-gray-600">
                      {booking.room_name}
                    </div>
                    <div className="text-xs text-ios-gray-500 mt-1">
                      {format(new Date(booking.start_time), 'MMM dd, HH:mm')}
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          </div>
        </div>
      </div>

      {/* Booking Modal */}
      <Modal
        isOpen={showBookModal}
        onClose={() => {
          setShowBookModal(false);
          setSelectedRoom(null);
        }}
        title={`Book ${selectedRoom?.name}`}
        footer={
          <div className="flex gap-3 justify-end">
            <Button variant="secondary" onClick={() => setShowBookModal(false)}>
              Cancel
            </Button>
            <Button variant="primary" onClick={handleBookRoom}>
              Confirm Booking
            </Button>
          </div>
        }
      >
        <div className="space-y-4">
          <Input
            label="Meeting Title"
            value={bookingForm.title}
            onChange={(e) => setBookingForm({ ...bookingForm, title: e.target.value })}
            required
          />
          <Input
            label="Your Email"
            type="email"
            value={bookingForm.userEmail}
            onChange={(e) => setBookingForm({ ...bookingForm, userEmail: e.target.value })}
            required
          />
          <Input
            label="Your Name"
            value={bookingForm.userName}
            onChange={(e) => setBookingForm({ ...bookingForm, userName: e.target.value })}
            required
          />
          <Input
            label="Start Time"
            type="datetime-local"
            value={bookingForm.startTime}
            onChange={(e) => setBookingForm({ ...bookingForm, startTime: e.target.value })}
            required
          />
          <Input
            label="End Time"
            type="datetime-local"
            value={bookingForm.endTime}
            onChange={(e) => setBookingForm({ ...bookingForm, endTime: e.target.value })}
            required
          />
          <Input
            label="Number of Attendees"
            type="number"
            value={bookingForm.attendees}
            onChange={(e) => setBookingForm({ ...bookingForm, attendees: e.target.value })}
          />
        </div>
      </Modal>
    </div>
  );
};

export default BookingPage;
