# Quick Start Guide - AI Execution Companion

## Prerequisites

- Python 3.10+
- PostgreSQL 16+
- Groq API key (get from https://console.groq.com)

## Local Setup (5 minutes)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example to actual env file
cp .env.example .env

# Edit .env and add:
# - Your Groq API key
# - A secure SECRET_KEY (generate with: python -c "import secrets; print(secrets.token_urlsafe(32))")
```

### 3. Start PostgreSQL

**Option A: Using Docker**
```bash
docker-compose up postgres -d
```

**Option B: Local PostgreSQL**
```bash
# On macOS with Homebrew
brew services start postgresql

# On Ubuntu
sudo systemctl start postgresql
```

**Option C: Docker Desktop**
```bash
# Use Docker Desktop GUI to run PostgreSQL container
```

### 4. Initialize Database

```bash
python -c "from app.database import init_db; init_db()"
```

This creates all tables automatically.

### 5. Start Backend Server

```bash
uvicorn main:app --reload
```

Server runs at `http://localhost:8000`

## Testing the API

### 1. Signup Flow

```bash
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123",
    "full_name": "Test User"
  }'
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user_id": 1,
  "email": "test@example.com",
  "full_name": "Test User"
}
```

Save the `access_token` for next requests.

### 2. Get Profile

```bash
curl -X GET http://localhost:8000/api/auth/profile \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 3. Create Goal

```bash
curl -X POST http://localhost:8000/api/goals \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learn FastAPI",
    "description": "Master FastAPI framework for backend development",
    "goal_type": "learning"
  }'
```

**Response:**
```json
{
  "id": 1,
  "title": "Learn FastAPI",
  "description": "Master FastAPI framework for backend development",
  "goal_type": "learning",
  "status": "active",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### 4. List Goals

```bash
curl -X GET http://localhost:8000/api/goals \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 5. Create Check-in

```bash
curl -X POST http://localhost:8000/api/checkins \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "goal_id": 1,
    "progress_description": "Completed first 3 chapters of FastAPI docs",
    "energy_level": 8,
    "obstacles": "Time constraints due to work"
  }'
```

This triggers LLM to generate AI feedback.

### 6. Get Check-in Analytics

```bash
curl -X GET http://localhost:8000/api/checkins/analytics/summary \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

**Response:**
```json
{
  "total_checkins": 1,
  "average_energy": 8.0,
  "recent_obstacles": ["Time constraints due to work"],
  "progress_trend": "positive"
}
```

### 7. Update Goal Status

```bash
curl -X PUT http://localhost:8000/api/goals/1 \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed"
  }'
```

## Docker Compose Deployment

### Full Stack (Backend + PostgreSQL)

```bash
# Build and start both services
docker-compose up -d

# Check logs
docker-compose logs -f backend

# Run migrations (if needed)
docker-compose exec backend python -c "from app.database import init_db; init_db()"
```

### Cleanup

```bash
docker-compose down
docker-compose down -v  # Also remove volumes
```

## Troubleshooting

### "Connection refused" on startup

```
Problem: Cannot connect to PostgreSQL
Solution: 
  - Verify PostgreSQL is running: psql -U ai_user -d ai_companion
  - Check DATABASE_URL in .env
  - Ensure port 5432 is open
```

### "JWT decode error"

```
Problem: Token validation fails
Solution:
  - Ensure SECRET_KEY matches between token generation and validation
  - Check token hasn't expired (24-hour expiry)
  - Verify Bearer prefix in Authorization header
```

### "Goal not found" on check-in creation

```
Problem: Trying to create check-in for non-existent goal
Solution:
  - Verify goal_id exists: GET /api/goals
  - Ensure goal belongs to current user (JWT isolation)
  - Create goal first before check-in
```

### Groq API errors

```
Problem: LLM feedback generation fails
Solution:
  - Verify GROQ_API_KEY is set: echo $GROQ_API_KEY
  - Check API key is valid at https://console.groq.com
  - Ensure internet connection
  - Check rate limits
```

## API Documentation

### Interactive Docs

While backend is running:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Common Workflows

### Complete Goal Cycle

```bash
# 1. Signup
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","password":"Pass123","full_name":"User"}' \
  | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

# 2. Create goal
GOAL=$(curl -s -X POST http://localhost:8000/api/goals \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Learn Python","goal_type":"learning"}' \
  | grep -o '"id":[0-9]*' | grep -o '[0-9]*')

# 3. Submit check-in
curl -X POST http://localhost:8000/api/checkins \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"goal_id\":$GOAL,\"progress_description\":\"Learned functions\",\"energy_level\":7}"

# 4. Check analytics
curl -X GET http://localhost:8000/api/checkins/analytics/summary \
  -H "Authorization: Bearer $TOKEN"
```

## Next Steps

1. **Frontend Integration**: Connect Streamlit app to these endpoints
2. **Roadmap Generation**: Add endpoint to generate roadmaps
3. **Memory Analysis**: Implement periodic memory summary updates
4. **Dashboard**: Create /api/dashboard endpoint for metrics
5. **Monitoring**: Add logging and error tracking

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review PRODUCTION_MIGRATION.md for architecture details
3. Check FastAPI docs at http://localhost:8000/docs
4. Review logs: `docker-compose logs backend`
