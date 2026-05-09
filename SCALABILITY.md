# Scalability Notes — PrimeTrade Task Manager

This document outlines the scalability strategies and architecture decisions that enable this system to grow from a single-server prototype to a production-grade distributed platform.

---

## 1. Horizontal Scaling Architecture

### Current State → Production Path

```
 ┌──────────────────────────────────────────────────┐
 │                  LOAD BALANCER                    │
 │               (Nginx / AWS ALB)                   │
 └──────────┬──────────┬──────────┬─────────────────┘
            │          │          │
    ┌───────▼──┐ ┌─────▼────┐ ┌──▼────────┐
    │ API Pod 1│ │ API Pod 2│ │ API Pod N │
    │ (FastAPI)│ │ (FastAPI)│ │ (FastAPI) │
    └───────┬──┘ └─────┬────┘ └──┬────────┘
            │          │          │
    ┌───────▼──────────▼──────────▼─────────┐
    │           PostgreSQL (Primary)         │
    │            + Read Replicas             │
    └────────────────┬──────────────────────┘
                     │
    ┌────────────────▼──────────────────────┐
    │          Redis (Cache + Sessions)      │
    └───────────────────────────────────────┘
```

### Steps to Scale

| Layer | Current | Production |
|-------|---------|------------|
| **Server** | Single uvicorn | Gunicorn + multiple workers, Kubernetes pods |
| **Database** | SQLite | PostgreSQL with read replicas |
| **Cache** | None | Redis for session & response caching |
| **Load Balancer** | N/A | Nginx / AWS ALB / Cloudflare |
| **Static Assets** | Local | CDN (CloudFront, Cloudflare) |

---

## 2. Database Scaling

### Switch to PostgreSQL
The project already uses **SQLAlchemy ORM**, making the database swap seamless:

```python
# .env — just change the connection string
DATABASE_URL=postgresql://user:pass@db-host:5432/primetrade
```

### Indexing Strategy
- `users.email` and `users.username` are already indexed (unique constraint)
- Add composite index on `tasks(owner_id, status)` for filtered queries
- Add index on `tasks.created_at` for sorted pagination

### Connection Pooling
SQLAlchemy supports built-in connection pooling. For production:
```python
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,  # health check connections
)
```

---

## 3. Caching Strategy (Redis)

### Implementation Path

```python
# Add Redis caching for frequently accessed data
import redis

cache = redis.Redis(host='redis-host', port=6379, decode_responses=True)

# Cache user profile (reduce DB queries)
def get_user_cached(user_id: str):
    cached = cache.get(f"user:{user_id}")
    if cached:
        return json.loads(cached)
    user = db.query(User).get(user_id)
    cache.setex(f"user:{user_id}", 300, json.dumps(user))  # 5 min TTL
    return user
```

### Cache Targets
| Data | TTL | Invalidation |
|------|-----|--------------|
| User profile | 5 min | On user update |
| Task list (per user) | 30 sec | On any task mutation |
| Global stats | 1 min | Scheduled refresh |

---

## 4. Microservices Decomposition

For large-scale deployment, the monolith can be split:

```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   Auth Service   │  │   Task Service   │  │ Notification Svc│
│  /api/v1/auth/*  │  │  /api/v1/tasks/* │  │   (Webhooks)    │
│                  │  │                  │  │                 │
│  - JWT issuing   │  │  - CRUD ops      │  │  - Email alerts │
│  - User mgmt    │  │  - Filtering     │  │  - Push notifs  │
│  - RBAC         │  │  - Pagination    │  │  - Slack hooks  │
└────────┬────────┘  └────────┬────────┘  └────────┬────────┘
         │                    │                     │
         └────────────────────┼─────────────────────┘
                              │
                    ┌─────────▼──────────┐
                    │   Message Queue     │
                    │   (RabbitMQ/Kafka)  │
                    └────────────────────┘
```

### Benefits
- **Independent deployment** — update auth without touching tasks
- **Independent scaling** — scale task service under heavy CRUD load
- **Technology flexibility** — each service can use optimal stack

---

## 5. Security at Scale

### Rate Limiting
```python
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)

@app.post("/api/v1/auth/login")
@limiter.limit("5/minute")  # Prevent brute force
async def login(...):
    ...
```

### JWT Refresh Token Flow
```
Client                    Server
  │                         │
  │─── Login ──────────────►│
  │◄── access + refresh ───│
  │                         │
  │─── API call (access) ──►│
  │◄── 200 OK ─────────────│
  │                         │
  │─── access expired ─────►│
  │◄── 401 ────────────────│
  │                         │
  │─── refresh token ──────►│
  │◄── new access token ───│
```

### Additional Measures
- HTTPS enforcement (TLS termination at load balancer)
- Request body size limits (prevent payload bombs)
- SQL injection prevention (ORM parameterised queries)
- CORS restricted to known frontend origins
- Helmet-style security headers via middleware

---

## 6. Observability & Monitoring

### Logging
The app uses structured logging. For production, integrate with:
- **ELK Stack** (Elasticsearch, Logstash, Kibana)
- **Grafana + Loki** for log aggregation

### Metrics (Prometheus)
```python
from prometheus_fastapi_instrumentator import Instrumentator
Instrumentator().instrument(app).expose(app)
```

### Health Checks
`GET /health` is already implemented for load balancer probes.

---

## 7. CI/CD Pipeline

```yaml
# .github/workflows/ci.yml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -r backend/requirements.txt
      - run: cd backend && pytest tests/ -v
  
  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - run: docker build -t primetrade-api ./backend
      - run: docker push your-registry/primetrade-api
```

---

## Summary

| Concern | Solution | Effort |
|---------|----------|--------|
| **Horizontal scaling** | Kubernetes / Docker Swarm | Medium |
| **Database** | PostgreSQL + read replicas | Low (ORM swap) |
| **Caching** | Redis | Low |
| **Async processing** | Celery + RabbitMQ | Medium |
| **Microservices** | Service decomposition | High |
| **Monitoring** | Prometheus + Grafana | Medium |
| **CI/CD** | GitHub Actions | Low |

The current codebase is **production-ready for its scale** and designed with clean separation of concerns that makes each scaling step incremental rather than a rewrite.
