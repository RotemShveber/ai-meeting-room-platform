# Setup and Usage Guide

## Quick Start (5 Minutes)

### Prerequisites
- Docker and Docker Compose installed
- Anthropic API key (get one at https://console.anthropic.com/)

### Setup Steps

1. **Navigate to project directory**:
```bash
cd siemens-ai-engineer-project
```

2. **Create .env file**:
```bash
cp .env.example .env
# Edit .env and add your Anthropic API key:
# ANTHROPIC_API_KEY=sk-ant-...
```

3. **Generate sample data**:
```bash
# Install Python dependencies locally (for data generation)
pip install reportlab

# Generate sample PDFs
python data/generate_sample_pdfs.py

# Generate sample meeting rooms and bookings
python data/generate_sample_data.py
```

4. **Build and run with Docker**:
```bash
docker-compose up --build
```

That's it! Your system is running.

---

## Using the MCP Server

### Option 1: CLI Interface (Easiest)

```bash
# List all meeting rooms
python mcp_server/cli.py list-rooms

# Check availability
python mcp_server/cli.py check-availability "2024-04-15T14:00:00" "2024-04-15T15:00:00" --capacity 10

# Book a room
python mcp_server/cli.py book \
  "Conference Room A" \
  "2024-04-15T14:00:00" \
  "2024-04-15T15:00:00" \
  "john.smith@siemens.com" \
  "Team Meeting"

# List bookings for a room
python mcp_server/cli.py list-bookings --room-name "Conference Room A"

# Cancel a booking
python mcp_server/cli.py cancel 1
```

### Option 2: Claude Code Integration

1. **Install Claude Code** (if not already installed):
```bash
# Follow instructions at https://docs.claude.com/claude-code
```

2. **Configure MCP Server** in Claude Code settings:

Add to your Claude Code MCP configuration:
```json
{
  "mcpServers": {
    "meeting-rooms": {
      "command": "python",
      "args": ["/path/to/siemens-ai-engineer-project/mcp_server/server.py"],
      "env": {
        "DATABASE_PATH": "/path/to/siemens-ai-engineer-project/data/meeting_rooms.db"
      }
    }
  }
}
```

3. **Use in Claude Code**:
```
> Book Conference Room A for tomorrow at 2pm for 1 hour for john@siemens.com
> Check what rooms are available tomorrow at 3pm for 10 people
> Show me all bookings for Executive Board Room this week
```

### Option 3: Direct Python API

```python
from mcp_server.database import DatabaseManager
from mcp_server.models import Booking, RecurrenceType
from datetime import datetime, timedelta

# Initialize database
db = DatabaseManager("data/meeting_rooms.db")

# Check availability
from mcp_server.models import AvailabilityQuery
query = AvailabilityQuery(
    start_time=datetime.now() + timedelta(days=1, hours=14),
    end_time=datetime.now() + timedelta(days=1, hours=15),
    capacity=10
)
available = db.find_available_rooms(query)

# Book a room
booking = Booking(
    room_id=1,
    user_id=1,
    title="Team Meeting",
    start_time=datetime.now() + timedelta(days=1, hours=14),
    end_time=datetime.now() + timedelta(days=1, hours=15),
    recurrence_type=RecurrenceType.NONE
)
booking_id = db.create_booking(booking)
```

---

## Using the RAG Pipeline

### Interactive Chatbot (Recommended)

```bash
# Run the chatbot
python rag_pipeline/chatbot.py

# Follow prompts to:
# 1. Load PDF documents
# 2. Ask questions about the documents
# 3. View sources and conversation history
```

**Example Session**:
```
📚 LOAD DOCUMENTS
Found 3 PDF file(s):
  1. MCP_Model_Context_Protocol_Guide.pdf (0.15 MB)
  2. RAG_Retrieval_Augmented_Generation_Guide.pdf (0.18 MB)
  3. AI_Agents_Architecture_Patterns.pdf (0.16 MB)

Your choice: all

[Loading documents...]

💬 You: What is the Model Context Protocol?

🤖 Assistant: The Model Context Protocol (MCP) is an open protocol that
standardizes how applications provide context to Large Language Models...

📖 Sources (5 chunks retrieved):
  [1] MCP_Model_Context_Protocol_Guide.pdf
      The Model Context Protocol (MCP) is an open protocol that...
```

### Python API

```python
from rag_pipeline.pipeline import RAGPipeline

# Initialize RAG
rag = RAGPipeline(api_key="your_anthropic_key")

# Load documents
rag.load_documents([
    "data/MCP_Model_Context_Protocol_Guide.pdf",
    "data/RAG_Retrieval_Augmented_Generation_Guide.pdf"
])

# Query
result = rag.query(
    question="What are the main components of RAG?",
    top_k=5,
    retrieval_method="hybrid"
)

print(result['answer'])
print(f"Sources: {len(result['sources'])}")
```

---

## Docker Usage

### Build Containers
```bash
docker-compose build
```

### Run Services
```bash
# Start all services
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Execute Commands in Containers
```bash
# Access MCP server container
docker exec -it siemens-mcp bash

# Access RAG container
docker exec -it siemens-rag bash

# Run chatbot in container
docker exec -it siemens-rag python rag_pipeline/chatbot.py
```

---

## Testing

### Run Sample Data Generation

```bash
# Generate PDFs
python data/generate_sample_pdfs.py

# Generate database sample data
python data/generate_sample_data.py
```

### Test MCP Server

```bash
# Test database initialization
python mcp_server/database.py

# Test CLI
python mcp_server/cli.py list-rooms
```

### Test RAG Pipeline

```bash
# Test components individually
python rag_pipeline/embeddings.py
python rag_pipeline/retrieval.py

# Test full pipeline
python rag_pipeline/chatbot.py
```

---

## Project Structure Explained

```
siemens-ai-engineer-project/
├── mcp_server/                 # MCP Server implementation
│   ├── server.py              # FastMCP server with tools
│   ├── database.py            # SQLite database layer
│   ├── models.py              # Pydantic data models
│   └── cli.py                 # Command-line interface
│
├── rag_pipeline/              # RAG system implementation
│   ├── pipeline.py            # Main RAG orchestration
│   ├── embeddings.py          # Embedding generation
│   ├── retrieval.py           # Hybrid retrieval system
│   └── chatbot.py             # Interactive chatbot
│
├── data/                      # Data directory
│   ├── meeting_rooms.db       # SQLite database
│   ├── chroma_db/             # Vector database
│   ├── *.pdf                  # Sample PDFs
│   ├── generate_sample_data.py     # DB data generator
│   └── generate_sample_pdfs.py     # PDF generator
│
├── docs/                      # Documentation
│   ├── TECHNICAL_EXPLANATION.md    # Deep dive guide
│   └── SETUP_GUIDE.md             # This file
│
├── docker-compose.yml         # Docker orchestration
├── Dockerfile.mcp             # MCP server container
├── Dockerfile.rag             # RAG pipeline container
├── requirements-mcp.txt       # MCP dependencies
├── requirements-rag.txt       # RAG dependencies
├── .env.example               # Environment template
└── README.md                  # Project overview
```

---

## Troubleshooting

### Issue: "ANTHROPIC_API_KEY not found"

**Solution**: Create `.env` file with your API key:
```bash
echo "ANTHROPIC_API_KEY=your_key_here" > .env
```

### Issue: "No module named 'mcp_server'"

**Solution**: Make sure you're running from the project root:
```bash
cd siemens-ai-engineer-project
python mcp_server/cli.py list-rooms
```

### Issue: Docker containers won't start

**Solution**: Check Docker is running and ports are free:
```bash
# Check Docker status
docker info

# Check if ports 8000, 8001 are in use
lsof -i :8000
lsof -i :8001

# Stop and remove all containers
docker-compose down -v
docker-compose up --build
```

### Issue: "ChromaDB error"

**Solution**: Clear and reinitialize ChromaDB:
```bash
rm -rf data/chroma_db
python rag_pipeline/chatbot.py  # Will recreate on first run
```

### Issue: "Booking conflict" when there shouldn't be

**Solution**: Check your date/time format:
```bash
# Correct format: ISO 8601
"2024-04-15T14:00:00"

# Incorrect formats:
"04/15/2024 2:00pm"  # Wrong!
"2024-04-15 14:00"   # Missing seconds
```

---

## Advanced Configuration

### Customize RAG Settings

Edit `.env`:
```bash
# Change embedding model
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2

# Adjust chunk size
CHUNK_SIZE=1500
CHUNK_OVERLAP=300

# Change retrieval count
TOP_K_RETRIEVAL=10

# Use different Claude model
ANTHROPIC_MODEL=claude-3-opus-20240229
```

### Customize Database Location

```bash
# In .env
DATABASE_PATH=/custom/path/meeting_rooms.db
CHROMA_DB_PATH=/custom/path/chroma_db
```

### Add More Meeting Rooms

Edit `data/generate_sample_data.py` and add to the `rooms` list:
```python
rooms = [
    # ... existing rooms ...
    MeetingRoom(
        name="Your Custom Room",
        capacity=15,
        floor=4,
        building="New Building",
        equipment=[Equipment.PROJECTOR, Equipment.VIDEO_CONFERENCE],
        description="Description here"
    ),
]
```

Then run:
```bash
python data/generate_sample_data.py
```

---

## Performance Tips

### For MCP Server

1. **Add more indexes** for common queries:
```sql
CREATE INDEX idx_bookings_user_time ON bookings(user_id, start_time);
```

2. **Use connection pooling** for production:
```python
# Replace sqlite3 with sqlalchemy for connection pooling
```

### For RAG Pipeline

1. **Cache embeddings**:
```python
# Store embeddings for common queries
```

2. **Use smaller embedding model** for faster inference:
```python
# Change to all-MiniLM-L6-v2 (default) from larger models
```

3. **Reduce top_k** for faster retrieval:
```python
# Use top_k=3 instead of 5 if acceptable
```

---

## Next Steps

1. **Add your own PDFs** to `data/` directory
2. **Customize meeting rooms** for your organization
3. **Integrate with calendar systems** (Google Calendar, Outlook)
4. **Add email notifications** for bookings
5. **Build a web UI** using FastAPI + React
6. **Deploy to cloud** (AWS, GCP, Azure)

---

## Support

For issues or questions:
1. Check this guide
2. Read `docs/TECHNICAL_EXPLANATION.md`
3. Review code comments
4. Check logs: `docker-compose logs`

---

**Prepared for**: Siemens AI Engineer Position Interview
**Date**: April 2026
**Author**: Rotem S.
