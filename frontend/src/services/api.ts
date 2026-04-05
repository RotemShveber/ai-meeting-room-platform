import axios from 'axios';
import type {
  MeetingRoom,
  Booking,
  AvailabilityQuery,
  RoomAvailability,
  RAGQuery,
  RAGResponse,
  Document,
  ApiResponse
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Meeting Room API
export const roomsApi = {
  // Get all rooms
  getAllRooms: async (): Promise<MeetingRoom[]> => {
    const response = await api.get<MeetingRoom[]>('/rooms');
    return response.data || [];
  },

  // Get room by ID
  getRoomById: async (roomId: number): Promise<MeetingRoom> => {
    const response = await api.get<ApiResponse<MeetingRoom>>(`/rooms/${roomId}`);
    return response.data.data!;
  },

  // Create room
  createRoom: async (room: Partial<MeetingRoom>): Promise<MeetingRoom> => {
    const response = await api.post<ApiResponse<MeetingRoom>>('/rooms', room);
    return response.data.data!;
  },

  // Check availability
  checkAvailability: async (query: AvailabilityQuery): Promise<RoomAvailability[]> => {
    const response = await api.post<ApiResponse<RoomAvailability[]>>('/rooms/availability', query);
    return response.data.data || [];
  },
};

// Booking API
export const bookingsApi = {
  // Get all bookings
  getAllBookings: async (): Promise<Booking[]> => {
    const response = await api.get<Booking[]>('/bookings');
    return response.data || [];
  },

  // Get bookings by room
  getBookingsByRoom: async (roomId: number): Promise<Booking[]> => {
    const response = await api.get<ApiResponse<Booking[]>>(`/bookings/room/${roomId}`);
    return response.data.data || [];
  },

  // Get bookings by user
  getBookingsByUser: async (userEmail: string): Promise<Booking[]> => {
    const response = await api.get<ApiResponse<Booking[]>>(`/bookings/user/${userEmail}`);
    return response.data.data || [];
  },

  // Create booking
  createBooking: async (booking: Partial<Booking>): Promise<Booking> => {
    const response = await api.post<ApiResponse<Booking>>('/bookings', booking);
    return response.data.data!;
  },

  // Update booking
  updateBooking: async (bookingId: number, updates: Partial<Booking>): Promise<Booking> => {
    const response = await api.put<ApiResponse<Booking>>(`/bookings/${bookingId}`, updates);
    return response.data.data!;
  },

  // Cancel booking
  cancelBooking: async (bookingId: number): Promise<void> => {
    await api.delete(`/bookings/${bookingId}`);
  },
};

// RAG API
export const ragApi = {
  // Get loaded documents
  getDocuments: async (): Promise<Document[]> => {
    const response = await api.get<ApiResponse<Document[]>>('/rag/documents');
    return response.data.data || [];
  },

  // Load documents
  loadDocuments: async (filenames: string[]): Promise<void> => {
    await api.post('/rag/load', { filenames });
  },

  // Query documents
  query: async (query: RAGQuery): Promise<RAGResponse> => {
    const response = await api.post<RAGResponse>('/rag/query', query);
    return response.data;
  },

  // Clear documents
  clearDocuments: async (): Promise<void> => {
    await api.post('/rag/clear');
  },
};

export default api;
