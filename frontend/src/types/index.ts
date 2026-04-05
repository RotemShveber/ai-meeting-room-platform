// Meeting Room Types
export interface MeetingRoom {
  room_id: number;
  name: string;
  capacity: number;
  floor: number;
  building: string;
  equipment: string[];
  description?: string;
  is_active: boolean;
}

export interface Booking {
  booking_id: number;
  room_id: number;
  user_id: number;
  title: string;
  description?: string;
  start_time: string;
  end_time: string;
  recurrence_type: 'none' | 'daily' | 'weekly' | 'monthly';
  status: 'confirmed' | 'cancelled' | 'pending';
  attendees_count?: number;
  room_name?: string;
  user_email?: string;
}

export interface AvailabilityQuery {
  start_time: string;
  end_time: string;
  capacity?: number;
  building?: string;
  floor?: number;
  required_equipment?: string[];
}

export interface RoomAvailability {
  room: MeetingRoom;
  is_available: boolean;
  conflicting_bookings: ConflictingBooking[];
}

export interface ConflictingBooking {
  conflicting_booking_id: number;
  room_name: string;
  conflict_start: string;
  conflict_end: string;
  booked_by: string;
}

// RAG Types
export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sources?: DocumentSource[];
  timestamp: Date;
}

export interface DocumentSource {
  filename: string;
  content: string;
  metadata: Record<string, any>;
}

export interface RAGQuery {
  question: string;
  top_k?: number;
  retrieval_method?: 'semantic' | 'keyword' | 'hybrid';
}

export interface RAGResponse {
  answer: string;
  sources: DocumentSource[];
  chunks_retrieved: number;
  retrieval_method: string;
}

export interface Document {
  name: string;
  size: number;
  uploaded_at?: string;
}

// API Response Types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}
