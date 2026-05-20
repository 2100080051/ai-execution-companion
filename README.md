# AI Execution Companion

An intelligent goal-setting and execution platform with AI-powered feedback, roadmap generation, and behavioral analysis.

## Features

✨ **AI-Powered Roadmaps**
- Generates 8-milestone execution plans for any goal
- LLM-based (Groq API) personalized guidance

📊 **Progress Tracking**
- Daily check-ins with energy levels and obstacles
- Real-time AI feedback
- Historical progress visualization

🧠 **Behavioral Analysis**
- Identifies user patterns and strengths
- Tracks challenges and recommendations
- Personalized coaching insights

📈 **Analytics Dashboard**
- Consistency metrics
- Energy level trends
- Goal completion tracking

🔐 **Production-Grade Security**
- JWT token authentication
- Bcrypt password hashing
- User data isolation at database level

## Tech Stack

- **Backend**: FastAPI + Python 3.10+
- **Database**: PostgreSQL 16
- **Authentication**: JWT + Bcrypt
- **AI**: Groq API (Mixtral LLM)
- **Containerization**: Docker & Docker Compose

## Quick Start

See [QUICKSTART.md](QUICKSTART.md) for detailed setup instructions.

### 30-Second Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Groq API key

# Start PostgreSQL
docker-compose up postgres -d

# Initialize database
python -c "from app.database import init_db; init_db()"

# Run server
uvicorn main:app --reload
```

Server runs at `http://localhost:8000`

## API Documentation

- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Guide**: See [QUICKSTART.md](QUICKSTART.md)

## Architecture

```
Frontend (Streamlit)
    ↓
FastAPI Backend (JWT Auth)
    ↓
Service Layer (Business Logic)
    ↓
SQLAlchemy ORM
    ↓
PostgreSQL Database
    ↓
Groq API (LLM)
```

Detailed architecture: See [PRODUCTION_MIGRATION.md](PRODUCTION_MIGRATION.md)

## Project Structure

```
app/
├── models.py          # SQLAlchemy ORM models
├── database.py        # Database configuration
├── services/          # Business logic layer
│   ├── auth_service.py
│   ├── roadmap_service.py
│   ├── checkin_service.py
│   ├── memory_service.py
│   └── llm_service.py
└── routes/            # API endpoints
    ├── auth.py
    ├── goals.py
    └── checkins.py
```

## Core Endpoints

### Authentication
- `POST /api/auth/signup` - Register user
- `POST /api/auth/login` - Login
- `GET /api/auth/profile` - Get profile

### Goals
- `GET /api/goals` - List goals
- `POST /api/goals` - Create goal
- `GET /api/goals/{id}` - Get goal
- `PUT /api/goals/{id}` - Update goal
- `DELETE /api/goals/{id}` - Delete goal

### Check-ins
- `POST /api/checkins` - Create check-in
- `GET /api/checkins` - List check-ins
- `GET /api/checkins/analytics/summary` - Get analytics

## Documentation

- **Quick Start Guide**: [QUICKSTART.md](QUICKSTART.md)
- **Production Architecture**: [PRODUCTION_MIGRATION.md](PRODUCTION_MIGRATION.md)
- **Implementation Details**: [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

## Environment Variables

```
DATABASE_URL=postgresql://ai_user:ai_password@localhost:5432/ai_companion
GROQ_API_KEY=your_groq_api_key_here
SECRET_KEY=your-secret-key-min-32-chars
PORT=8000
ENVIRONMENT=development
```

## Requirements

- Python 3.10+
- PostgreSQL 16+
- Groq API key (free tier available at https://console.groq.com)

## Docker Deployment

```bash
# Full stack
docker-compose up -d

# Logs
docker-compose logs -f backend

# Cleanup
docker-compose down
```

## Testing

See [QUICKSTART.md](QUICKSTART.md) for curl examples and testing workflows.

## Next Steps

1. **Local Testing**: Follow [QUICKSTART.md](QUICKSTART.md)
2. **Frontend Integration**: Update Streamlit to use JWT tokens
3. **Dashboard**: Implement metrics endpoints
4. **Deployment**: Deploy to staging/production

## Status

✅ **Production Backend v1.0.0** - Ready for integration testing

- [x] PostgreSQL database with 7 models
- [x] JWT authentication
- [x] Service layer architecture
- [x] 15+ API endpoints
- [x] LLM integration (Groq)
- [x] User isolation & security
- [x] Docker Compose setup
- [x] Complete documentation

⏳ **Next Phase**
- [ ] Frontend JWT integration
- [ ] End-to-end testing
- [ ] Dashboard implementation
- [ ] Production deployment

## Support

For detailed information:
1. Review documentation files (QUICKSTART.md, etc.)
2. Check API docs at `/docs` endpoint
3. Review code comments in service layer
4. Check git commit messages

## License

MIT License - See LICENSE file for details

## Created

May 20, 2026

---

**Status**: Ready for Integration Testing

For questions or issues, see the troubleshooting sections in the documentation.
