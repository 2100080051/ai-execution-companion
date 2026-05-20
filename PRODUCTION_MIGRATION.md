# Production Migration Guide - AI Execution Companion

## Overview

This document provides a comprehensive guide to the production migration from the in-memory prototype system to a PostgreSQL-backed production database architecture.

## Architecture Migration Path

### From Prototype (In-Memory)
```
Streamlit Frontend
    ↓
In-Memory Dictionaries
{
  1: Goal(...),
  2: Goal(...),
}
UserMemory class instance
CheckIn list
Goal list
```

### To Production (Database)
```
Streamlit/Frontend
    ↓
FastAPI + JWT Auth
    ↓
Service Layer (business logic)
    ↓
SQLAlchemy ORM
    ↓
PostgreSQL Database
```

## Database Schema

### Core Models

#### User
```sql
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  full_name VARCHAR(255) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_user_email ON users(email);
CREATE INDEX idx_user_created ON users(created_at);
```

- **Relationships**: One-to-many with Goals, CheckIns, MemorySummaries
- **Security**: Passwords hashed with bcrypt (never stored plain text)

#### Goal
```sql
CREATE TABLE goals (
  id SERIAL PRIMARY KEY,
  user_id INTEGER FOREIGN KEY REFERENCES users(id),
  title VARCHAR(255) NOT NULL,
  description TEXT,
  goal_type VARCHAR(50),
  status VARCHAR(50) DEFAULT 'active',
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_goal_user ON goals(user_id);
CREATE INDEX idx_goal_status ON goals(status);
CREATE INDEX idx_goal_created ON goals(created_at);
```

- **User Isolation**: All queries filtered by user_id
- **Status Values**: active, in_progress, completed, on_hold, archived

#### Roadmap
```sql
CREATE TABLE roadmaps (
  id SERIAL PRIMARY KEY,
  goal_id INTEGER FOREIGN KEY REFERENCES goals(id),
  milestone_1 TEXT,
  milestone_2 TEXT,
  milestone_3 TEXT,
  milestone_4 TEXT,
  milestone_5 TEXT,
  milestone_6 TEXT,
  milestone_7 TEXT,
  milestone_8 TEXT,
  roadmap_summary TEXT,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_roadmap_goal ON roadmaps(goal_id);
```

- **One-to-Many with Goal**: Each goal has one primary roadmap
- **LLM Integration**: Milestones generated via Groq API

#### CheckIn
```sql
CREATE TABLE checkins (
  id SERIAL PRIMARY KEY,
  user_id INTEGER FOREIGN KEY REFERENCES users(id),
  goal_id INTEGER FOREIGN KEY REFERENCES goals(id),
  progress_description TEXT,
  energy_level INTEGER,
  obstacles TEXT,
  next_steps TEXT,
  ai_feedback TEXT,
  behavioral_notes JSON,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_checkin_user ON checkins(user_id);
CREATE INDEX idx_checkin_goal ON checkins(goal_id);
CREATE INDEX idx_checkin_created ON checkins(created_at);
```

- **Behavioral Analysis**: behavioral_notes JSON for pattern tracking
- **AI Integration**: ai_feedback from LLM, next_steps from service logic

#### MemorySummary
```sql
CREATE TABLE memory_summaries (
  id SERIAL PRIMARY KEY,
  user_id INTEGER FOREIGN KEY REFERENCES users(id),
  summary TEXT,
  patterns JSON,
  strengths JSON,
  challenges JSON,
  recommended_focus TEXT,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_memory_user ON memory_summaries(user_id);
CREATE INDEX idx_memory_updated ON memory_summaries(updated_at);
```

- **Behavioral Storage**: Replaces in-memory UserMemory class
- **Pattern Analysis**: JSON fields store identified patterns, strengths, challenges

#### UserMetrics
```sql
CREATE TABLE user_metrics (
  id SERIAL PRIMARY KEY,
  user_id INTEGER FOREIGN KEY REFERENCES users(id) UNIQUE,
  total_goals INTEGER DEFAULT 0,
  completed_goals INTEGER DEFAULT 0,
  total_checkins INTEGER DEFAULT 0,
  average_energy_level FLOAT DEFAULT 0.0,
  consistency_score FLOAT DEFAULT 0.0,
  streak_days INTEGER DEFAULT 0,
  last_checkin_date TIMESTAMP,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_metrics_user ON user_metrics(user_id);
```

- **Dashboard Support**: Enables analytics endpoints
- **Real-Time Updates**: Updated on each check-in

## Authentication & Security

### JWT Token Flow

1. **Signup/Login**: User provides email + password
2. **Hash Verification**: Password compared to bcrypt hash
3. **Token Generation**: JWT created with user_id, email, 24-hour expiry
4. **Token Format**: `Authorization: Bearer <jwt_token>`
5. **Validation**: Every protected route decodes token, extracts user_id
6. **Isolation**: All queries filtered by extracted user_id

### User Isolation Pattern

```python
# Get current user from token
user = get_current_user(authorization_header, db)

# All queries automatically filtered
goals = db.query(Goal).filter(Goal.user_id == user.id).all()
# Only returns goals for logged-in user
```

### Password Security

- **Hashing**: Bcrypt with salting
- **Verification**: `bcrypt.verify(plain_password, hash)` returns boolean
- **Never Stored**: Plain text passwords never touched database

## Service Layer Architecture

### RoadmapService

**Responsibilities:**
- Generate 8-milestone roadmaps using Groq LLM
- Persist roadmaps to database
- Retrieve roadmaps by goal

**Key Methods:**
```python
generate_roadmap(db, goal_id, goal_title, goal_description) -> Roadmap
get_roadmap_by_goal(db, goal_id) -> Roadmap
update_roadmap(db, roadmap_id, data) -> Roadmap
```

**LLM Integration:**
- Calls `LLMService.generate_roadmap()`
- Receives milestone_1 through milestone_8
- Saves to Roadmap table

### MemoryService

**Responsibilities:**
- Analyze user check-in patterns
- Identify strengths and challenges
- Generate personalized recommendations

**Key Methods:**
```python
analyze_user_patterns(db, user_id) -> MemorySummary
get_user_memory(db, user_id) -> MemorySummary
update_memory_summary(db, user_id, data) -> MemorySummary
```

**Behavioral Analysis:**
- Queries last 10 check-ins
- Calls LLMService for pattern analysis
- Stores patterns, strengths, challenges in JSON

### CheckInService

**Responsibilities:**
- Create check-ins with AI feedback
- Track progress and energy levels
- Calculate user metrics
- Provide analytics

**Key Methods:**
```python
create_checkin(db, user_id, goal_id, progress, energy, obstacles) -> CheckIn
get_checkins_for_goal(db, goal_id, user_id) -> List[CheckIn]
get_user_checkins(db, user_id) -> List[CheckIn]
update_user_metrics(db, user_id) -> UserMetrics
get_checkin_analytics(db, user_id) -> dict
```

**Analytics Calculated:**
- Total check-ins
- Average energy level
- Recent obstacles
- Progress trends

### LLMService

**Responsibilities:**
- Integrate with Groq API
- Generate roadmaps
- Create check-in feedback
- Analyze user patterns

**Key Methods:**
```python
generate_roadmap(goal_title, description) -> dict
generate_checkin_feedback(goal, progress, energy, obstacles) -> dict
analyze_user_patterns(checkins) -> dict
```

## API Routes

### Authentication Routes (`/api/auth`)

#### POST `/api/auth/signup`
**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123",
  "full_name": "John Doe"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user_id": 1,
  "email": "user@example.com",
  "full_name": "John Doe"
}
```

#### POST `/api/auth/login`
**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

**Response:** Same as signup

#### GET `/api/auth/profile`
**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "created_at": "2024-01-15T10:30:00"
}
```

### Goals Routes (`/api/goals`)

#### GET `/api/goals/`
Returns paginated list of user's goals

#### POST `/api/goals/`
Create new goal

#### GET `/api/goals/{goal_id}`
Get single goal (user isolation enforced)

#### PUT `/api/goals/{goal_id}`
Update goal

#### DELETE `/api/goals/{goal_id}`
Delete goal

### Check-ins Routes (`/api/checkins`)

#### POST `/api/checkins/`
Create check-in with AI feedback

#### GET `/api/checkins/`
List user's check-ins

#### GET `/api/checkins/{checkin_id}`
Get single check-in

#### GET `/api/checkins/goal/{goal_id}`
Get check-ins for specific goal

#### GET `/api/checkins/analytics/summary`
Get analytics dashboard

## Data Migration Path

### In-Memory to Database

```python
# Prototype: In-memory dictionary
goals_dict = {
    1: Goal(title="Learn FastAPI", ...),
    2: Goal(title="Build project", ...)
}

# Migration: Create database records
for goal_id, goal_obj in goals_dict.items():
    db_goal = Goal(
        user_id=current_user.id,
        title=goal_obj.title,
        description=goal_obj.description,
        ...
    )
    db.add(db_goal)

db.commit()
```

### CheckIn List Migration

```python
# Prototype: List of objects
checkin_list = [CheckIn(...), CheckIn(...)]

# Database: Persist with foreign keys
for checkin in checkin_list:
    db_checkin = CheckIn(
        user_id=user.id,
        goal_id=goal.id,
        progress_description=checkin.progress,
        ...
    )
    db.add(db_checkin)
```

### UserMemory Migration

```python
# Prototype: In-memory object
user_memory = UserMemory(
    patterns=[...],
    strengths=[...],
    challenges=[...]
)

# Database: MemorySummary table
memory_summary = MemorySummary(
    user_id=user.id,
    patterns=user_memory.patterns,
    strengths=user_memory.strengths,
    challenges=user_memory.challenges
)
```

## Deployment Checklist

- [ ] PostgreSQL 16+ installed and running
- [ ] Environment variables configured (.env file)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Database initialized (`python -c "from app.database import init_db; init_db()"`)
- [ ] Groq API key configured
- [ ] JWT SECRET_KEY set to secure random value
- [ ] Docker Compose tested (optional)
- [ ] Health check endpoints responding
- [ ] Auth flow tested (signup → login → profile)
- [ ] Goal CRUD operations tested
- [ ] Check-in creation tested
- [ ] LLM integration verified

## Performance Considerations

### Indexing Strategy
- User lookup: `idx_user_email` on email
- Goal queries: `idx_goal_user` for user's goals
- Check-in analytics: `idx_checkin_created` for time-range queries
- Memory updates: `idx_memory_updated` for recent summaries

### Query Optimization
- Use `.filter()` for user isolation before `.all()`
- Limit pagination to 100 items by default
- Cache user lookups in JWT decode
- Batch analytics calculations

### Scaling Path
1. Add read replicas for PostgreSQL
2. Implement Redis caching for sessions
3. Batch LLM requests
4. Horizontal scaling with load balancer

## Troubleshooting

### Database Connection Issues
```
Error: could not connect to server: Connection refused
Solution: Ensure PostgreSQL running on port 5432
```

### JWT Token Errors
```
Error: Invalid or expired token
Solution: Check SECRET_KEY, token format (Bearer prefix), expiration
```

### User Isolation Failures
```
Error: Seeing other user's data
Solution: Verify all queries include user_id filter
```

### LLM Integration Issues
```
Error: Groq API key not found
Solution: Set GROQ_API_KEY in environment variables
```

## Next Steps

1. **Testing**: Full integration tests with real database
2. **Frontend Integration**: Update Streamlit to use JWT auth
3. **Monitoring**: Add logging and error tracking
4. **Scaling**: Database optimization for production load
5. **Backup Strategy**: Regular PostgreSQL backups
