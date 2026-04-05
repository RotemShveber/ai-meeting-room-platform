# AI Meeting Room Platform

> **Complete Full-Stack AI Platform with iOS-Style Frontend**
>
> MCP Server + RAG Pipeline + Professional Web Interface
>
> A production-quality demonstration of modern AI application development

## 🎯 Project Overview

This is a **production-quality, full-stack AI platform** demonstrating:

- ✅ **MCP (Model Context Protocol) Server** - Meeting room booking with FastMCP
- ✅ **RAG (Retrieval-Augmented Generation)** - PDF document Q&A with hybrid search
- ✅ **Modern Web Frontend** - iOS-style React + TypeScript interface
- ✅ **FastAPI Backend** - REST API bridging frontend and AI services
- ✅ **AI Agents & Spec-Driven Development** - Professional architecture patterns

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Complete AI Platform                    │
└─────────────────────────────────────────────────────────┘

┌──────────────────┐         ┌──────────────────┐
│  React Frontend  │────────▶│   FastAPI        │
│  (iOS Design)    │         │   Backend API    │
│  Port: 3000      │         │   Port: 8080     │
└──────────────────┘         └─────────┬────────┘
                                       │
                     ┌─────────────────┴─────────────────┐
                     │                                   │
           ┌─────────▼─────────┐           ┌───────────▼──────────┐
           │   MCP Server      │           │   RAG Pipeline       │
           │   (SQLite DB)     │           │   (ChromaDB)         │
           │   - 10 Rooms      │           │   - 3 PDF Docs       │
           │   - Bookings      │           │   - Hybrid Search    │
           │   - Conflicts     │           │   - Claude API       │
           └───────────────────┘           └──────────────────────┘

                    All Running in Docker Containers
```

---

## ✨ Features

### 🏢 Meeting Room Booking System
- Real-time availability checking with visual calendar
- Conflict detection and resolution
- Recurring bookings (daily/weekly/monthly)
- Filter by capacity, location, equipment
- Upcoming bookings dashboard
- iOS-style modals and interactions

### 💬 AI Document Assistant (RAG)
- Upload and index PDF documents
- Hybrid search (70% semantic + 30% keyword)
- Interactive chat interface
- Source citations with each answer
- Sample questions for easy start
- Real-time typing indicators

### 🎨 iOS-Style Design
- Clean, professional Apple-inspired UI
- Smooth animations with Framer Motion
- Responsive design (mobile, tablet, desktop)
- Custom iOS color palette and typography
- Card-based layouts with shadows
- Native-feeling interactions

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Anthropic API key ([Get one here](https://console.anthropic.com/))

### Setup (5 Minutes)

1. **Clone and navigate**:
```bash
cd siemens-ai-engineer-project
```

2. **Set API key**:
```bash
cp .env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=your_key_here
```

3. **Generate sample data** (already done if you followed earlier steps):
```bash
python3 data/generate_sample_data.py
python3 data/generate_sample_pdfs.py
```

4. **Start everything with Docker**:
```bash
docker-compose up --build
```

5. **Access the application**:
- **Frontend (Main App)**: http://localhost:3000
- **API Backend**: http://localhost:8080
- **API Docs**: http://localhost:8080/docs
- **MCP Server**: http://localhost:8000

That's it! The full platform is running. 🎉

---

## 📱 Using the Application

### Web Interface (Recommended)

1. **Open your browser** to http://localhost:3000

2. **Home Page**:
   - Beautiful landing page with feature cards
   - Click "Meeting Room Booking" or "AI Document Assistant"

3. **Booking Page**:
   - Browse all available meeting rooms
   - Filter by capacity
   - Click "Book" on any room
   - Fill in booking details (title, email, time)
   - See upcoming bookings in sidebar

4. **Chatbot Page**:
   - Click "Load Documents" to index PDFs
   - Ask questions in the chat
   - Try sample questions for inspiration
   - View sources for each answer

### API Endpoints

The FastAPI backend provides REST endpoints:

**Rooms**:
- `GET /api/rooms` - List all rooms
- `GET /api/rooms/{id}` - Get specific room
- `POST /api/rooms/availability` - Check availability

**Bookings**:
- `GET /api/bookings` - List all bookings
- `GET /api/bookings/room/{room_id}` - Bookings for room
- `POST /api/bookings` - Create booking
- `DELETE /api/bookings/{id}` - Cancel booking

**RAG**:
- `GET /api/rag/documents` - List PDFs
- `POST /api/rag/load` - Load documents
- `POST /api/rag/query` - Ask question
- `POST /api/rag/clear` - Clear index

Full API documentation: http://localhost:8080/docs

### CLI Interface

For command-line access:

```bash
# List rooms
python3 mcp_server/cli.py list-rooms

# Check availability
python3 mcp_server/cli.py check-availability \
  "2026-04-05T14:00:00" "2026-04-05T15:00:00" --capacity 10

# Book a room
python3 mcp_server/cli.py book \
  "Conference Room A" \
  "2026-04-06T10:00:00" \
  "2026-04-06T11:00:00" \
  "your.email@siemens.com" \
  "Team Meeting" \
  --user-name "Your Name"

# List bookings
python3 mcp_server/cli.py list-bookings --room-name "Conference Room A"
```

---

## 🛠️ Technology Stack

### Frontend
- **React 18** with TypeScript
- **Vite** for blazing-fast dev experience
- **Tailwind CSS** for styling
- **Framer Motion** for animations
- **Lucide Icons** for beautiful iconography
- **Axios** for API calls
- **date-fns** for date formatting

### Backend
- **FastAPI** - Modern Python API framework
- **Pydantic** - Data validation
- **Uvicorn** - ASGI server

### AI & Database
- **FastMCP** - MCP server framework
- **Anthropic Claude** - LLM for RAG
- **ChromaDB** - Vector database
- **sentence-transformers** - Embeddings
- **SQLite** - Relational database
- **BM25** - Keyword search

### DevOps
- **Docker** & **Docker Compose**
- **Nginx** for frontend serving
- **Python 3.11+**
- **Node.js 20+**

---

## 📂 Project Structure

```
siemens-ai-engineer-project/
├── frontend/                   # React TypeScript app
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   │   ├── Button.tsx
│   │   │   ├── Card.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Modal.tsx
│   │   │   └── LoadingSpinner.tsx
│   │   ├── pages/             # Main pages
│   │   │   ├── HomePage.tsx
│   │   │   ├── BookingPage.tsx
│   │   │   └── ChatbotPage.tsx
│   │   ├── services/          # API clients
│   │   │   └── api.ts
│   │   ├── types/             # TypeScript types
│   │   │   └── index.ts
│   │   ├── App.tsx            # Main app component
│   │   ├── main.tsx           # Entry point
│   │   └── index.css          # Global styles
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── nginx.conf
│
├── api/                        # FastAPI backend
│   ├── main.py                # API server
│   └── requirements.txt
│
├── mcp_server/                 # MCP server (existing)
│   ├── server.py
│   ├── database.py
│   ├── models.py
│   └── cli.py
│
├── rag_pipeline/               # RAG system (existing)
│   ├── pipeline.py
│   ├── embeddings.py
│   ├── retrieval.py
│   └── chatbot.py
│
├── data/                       # Data directory
│   ├── meeting_rooms.db       # SQLite database
│   ├── chroma_db/             # Vector database
│   ├── *.pdf                  # Sample documents
│   ├── generate_sample_data.py
│   └── generate_sample_pdfs.py
│
├── docs/                       # Documentation
│   ├── TECHNICAL_EXPLANATION.md    # Deep dive
│   ├── SETUP_GUIDE.md              # Setup guide
│   ├── INTERVIEW_PREP.md           # Interview prep
│   └── ...
│
├── docker-compose.yml          # Full stack orchestration
├── Dockerfile.frontend         # Frontend container
├── Dockerfile.api              # API container
├── Dockerfile.mcp              # MCP container
├── .env.example                # Environment template
└── README.md                   # This file
```

---

## 🎨 Design Philosophy

### iOS-Style UI Principles

1. **Clean & Minimal**: Generous whitespace, clear hierarchy
2. **Smooth Animations**: Framer Motion for native-feeling transitions
3. **Consistent Colors**: Custom iOS color palette (SF Blue, SF Pink, etc.)
4. **Typography**: SF Pro-inspired font stack
5. **Cards & Shadows**: Elevated surfaces with subtle shadows
6. **Touch-Friendly**: Large tap targets, clear feedback

### Code Quality

- **Type Safety**: Full TypeScript coverage
- **Component Reusability**: DRY principles
- **Error Handling**: Graceful degradation
- **Loading States**: Clear feedback for async operations
- **Responsive Design**: Mobile-first approach

---

## 🔧 Development

### Local Development (Without Docker)

**Frontend**:
```bash
cd frontend
npm install
npm run dev
# Opens on http://localhost:3000
```

**API Backend**:
```bash
pip install -r api/requirements.txt
pip install -r requirements-mcp.txt
pip install -r requirements-rag.txt
python api/main.py
# Runs on http://localhost:8080
```

### Building for Production

```bash
# Frontend
cd frontend
npm run build
# Output in frontend/dist/

# Backend
# Already production-ready with FastAPI + Uvicorn
```

---

## 🐳 Docker Commands

```bash
# Build and start all services
docker-compose up --build

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f frontend
docker-compose logs -f api

# Stop all services
docker-compose down

# Rebuild specific service
docker-compose build frontend
docker-compose up -d frontend

# Restart a service
docker-compose restart api
```

---

## 🧪 Testing

### Test the Full Stack

1. **Frontend**: http://localhost:3000
   - Should show homepage
   - Navigation should work
   - All pages should load

2. **API**: http://localhost:8080/docs
   - Swagger docs should load
   - Test endpoints interactively

3. **Create a Booking**:
   - Go to Booking page
   - Select a room
   - Fill in form and book
   - Check if it appears in sidebar

4. **Test RAG Chatbot**:
   - Go to Chatbot page
   - Load documents
   - Ask "What is MCP?"
   - Should get answer with sources

### API Testing with curl

```bash
# Health check
curl http://localhost:8080/health

# List rooms
curl http://localhost:8080/api/rooms

# Check availability
curl -X POST http://localhost:8080/api/rooms/availability \
  -H "Content-Type: application/json" \
  -d '{
    "start_time": "2026-04-05T14:00:00",
    "end_time": "2026-04-05T15:00:00",
    "capacity": 10
  }'

# Query RAG
curl -X POST http://localhost:8080/api/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the Model Context Protocol?",
    "top_k": 5
  }'
```

---

## 📊 Sample Data

### Meeting Rooms (10 total)
- Executive Board Room (20 capacity)
- Conference Rooms A & B (12 & 8 capacity)
- Innovation Lab (15 capacity)
- Training Room (30 capacity)
- Huddle Rooms (4 capacity)
- Customer Meeting Room (10 capacity)
- Workshop Space (25 capacity)
- Phone Booth (1 capacity)

### Sample PDFs (3 documents)
- MCP_Model_Context_Protocol_Guide.pdf
- RAG_Retrieval_Augmented_Generation_Guide.pdf
- AI_Agents_Architecture_Patterns.pdf

### Sample Users (8 users)
- john.smith@siemens.com
- sarah.johnson@siemens.com
- And 6 more...

### Sample Bookings (27+ bookings)
- Including recurring meetings
- Various time slots
- Different rooms

---

## 🎓 Learning Resources

### For Interview Preparation

1. **Technical Deep Dive**: `docs/TECHNICAL_EXPLANATION.md`
   - MCP architecture explained
   - RAG pipeline components
   - Database design decisions
   - Technology choices rationale

2. **Interview Prep Guide**: `docs/INTERVIEW_PREP.md`
   - Elevator pitches (30-second explanations)
   - Demo scripts
   - Expected questions with answers
   - Day-of checklist

3. **Setup Guide**: `docs/SETUP_GUIDE.md`
   - Complete setup instructions
   - Troubleshooting guide
   - Advanced configuration

### Key Concepts to Master

- **MCP (Model Context Protocol)**: Standardized AI integration
- **RAG (Retrieval-Augmented Generation)**: Grounding LLMs in documents
- **Hybrid Search**: Semantic + keyword for better retrieval
- **Spec-Driven Development**: Pydantic models, type safety
- **iOS Design Patterns**: Clean, minimal, smooth

---

## 🐛 Troubleshooting

### Frontend Issues

**Port 3000 already in use**:
```bash
# Change port in docker-compose.yml
ports:
  - "3001:80"  # Use 3001 instead
```

**Frontend shows "Cannot connect to API"**:
- Check API is running: `docker-compose logs api`
- Verify API health: `curl http://localhost:8080/health`
- Check network: `docker network ls`

### API Issues

**"ANTHROPIC_API_KEY not found"**:
```bash
# Make sure .env exists and has your key
echo "ANTHROPIC_API_KEY=your_key" > .env
docker-compose restart api
```

**Database errors**:
```bash
# Regenerate database
python3 data/generate_sample_data.py
docker-compose restart api
```

### Docker Issues

**Build failures**:
```bash
# Clean rebuild
docker-compose down -v
docker system prune -f
docker-compose up --build
```

**Out of disk space**:
```bash
# Clean unused images
docker system prune -a
```

---

## 🚀 What Makes This Special

### Professional Quality
✅ Production-ready code architecture
✅ Full TypeScript type safety
✅ Comprehensive error handling
✅ Loading states and user feedback
✅ Responsive design
✅ Docker containerization

### Advanced AI Features
✅ Hybrid search (semantic + keyword)
✅ Real-time conflict detection
✅ Recurring bookings
✅ Source citations
✅ Query optimization

### Beautiful Design
✅ iOS-inspired UI/UX
✅ Smooth animations
✅ Clean, minimal aesthetics
✅ Professional color scheme
✅ Intuitive navigation

### Interview-Ready
✅ 100+ KB of documentation
✅ Complete technical explanations
✅ Demo scripts prepared
✅ Sample questions answered
✅ Production considerations documented

---

## 🎯 For Your Interview

### Demo Flow (10 minutes)

1. **Show Homepage** (1 min)
   - Professional landing page
   - Explain architecture

2. **Demo Booking System** (4 min)
   - Browse rooms
   - Filter by capacity
   - Create booking
   - Show conflict detection

3. **Demo RAG Chatbot** (4 min)
   - Load documents
   - Ask sample questions
   - Show source citations
   - Explain hybrid search

4. **Show Code** (1 min)
   - Clean TypeScript
   - iOS-style components
   - API integration

### Key Talking Points

- "Built with modern React, TypeScript, and Tailwind"
- "iOS-style design for professional feel"
- "FastAPI backend bridges frontend and AI services"
- "Hybrid search combines semantic and keyword for accuracy"
- "Everything containerized and production-ready"

---

## 📞 Support

**Documentation**:
- `/docs/TECHNICAL_EXPLANATION.md` - Deep technical dive
- `/docs/SETUP_GUIDE.md` - Complete setup guide
- `/docs/INTERVIEW_PREP.md` - Interview preparation

**API Documentation**:
- Interactive docs: http://localhost:8080/docs
- ReDoc: http://localhost:8080/redoc

**Issues**:
- Check Docker logs: `docker-compose logs`
- Verify services: `docker-compose ps`
- Health checks: `curl http://localhost:8080/health`

---

## 🎊 You're Ready!

This is a **complete, professional-grade AI platform** with:
- ✅ Beautiful iOS-style frontend
- ✅ Robust FastAPI backend
- ✅ Advanced MCP server
- ✅ Production RAG pipeline
- ✅ Full Docker setup
- ✅ Comprehensive documentation

**Everything works end-to-end. Open http://localhost:3000 and explore!**

---

**Built for Siemens AI Engineer Position**
**Date**: April 2026
**Author**: Rotem S.

*Professional. Beautiful. Production-Ready.*
