# Technology Stack

## Backend

**Language:** Python 3.11+  
**Framework:** FastAPI  
**Database:** Google Cloud Firestore (Native mode)  
**Server:** Uvicorn (ASGI)

### Dependencies (Production)

```
fastapi==0.109.0
uvicorn[standard]==0.27.0
google-cloud-firestore==2.14.0
pydantic==2.5.0
pydantic-settings==2.1.0
python-multipart==0.0.6
```

**Total: 6 dependencies** (vs 400+ with Node.js)

### Why Python + FastAPI?

**For a POC with 200 users/day:**

1. **Minimal Dependencies**
   - 6 production packages vs 400+ with Node.js/Express
   - Fewer security vulnerabilities to monitor
   - Faster dependency installation

2. **Smaller Containers**
   - ~100MB vs ~500MB with Node.js
   - Faster builds and deployments
   - Lower bandwidth costs

3. **Built-in Features**
   - Type hints (no separate @types packages)
   - Data validation (Pydantic)
   - Auto-generated API docs (Swagger/ReDoc)
   - Async support out of the box

4. **Developer Experience**
   - Clean, readable code
   - Excellent IDE support
   - Rich standard library
   - Better for data processing if needed later

5. **Performance**
   - FastAPI is one of the fastest Python frameworks
   - Comparable to Node.js for I/O-bound operations
   - More than sufficient for 200 users/day

## Frontend

**Framework:** Next.js 14+ (React)  
**Styling:** TailwindCSS  
**Components:** shadcn/ui  
**Icons:** Lucide React

**Note:** Frontend will be added in Sprint 2. For Sprint 1, we focus on backend API.

## Infrastructure

**Platform:** Google Cloud Platform  
**Compute:** Cloud Run (managed containers)  
**Database:** Firestore Native mode  
**Storage:** Cloud Storage  
**CDN:** Cloud CDN (optional)  
**Monitoring:** Cloud Monitoring  
**CI/CD:** Cloud Build

### Why Cloud Run?

- **Serverless:** No VMs to manage
- **Auto-scaling:** 0 to N instances automatically
- **Free tier:** 2M requests/month, 360K GB-seconds/month
- **Pay per use:** Only charged for actual usage
- **Managed:** Google handles all infrastructure

### Why Firestore?

- **Free tier:** 50K reads/day, 20K writes/day, 1GB storage
- **Fully managed:** No database administration
- **Real-time:** Built-in real-time listeners
- **Scalable:** Auto-scales with usage
- **NoSQL:** Flexible schema for POC iteration

## Development Tools

**Linting:** Ruff (Python)  
**Testing:** pytest  
**Type Checking:** Python type hints + Pydantic  
**API Testing:** httpx + TestClient  
**Container:** Docker  
**IaC:** Terraform

## Cost Breakdown

For POC with ~200 users/day, **everything stays within free tier:**

| Service | Free Tier | Your Usage | Cost |
|---------|-----------|------------|------|
| Cloud Run | 2M requests/month | ~6K/month | $0 |
| Firestore | 50K reads/day | ~10K/day | $0 |
| Cloud Storage | 5GB | ~100MB | $0 |
| Cloud Build | 120 min/day | ~10 min/day | $0 |
| **Total** | | | **$0/month** |

## Migration Path

If you outgrow the POC:

1. **Database:** Firestore → Cloud SQL (PostgreSQL)
   - Export Firestore data
   - Transform to relational schema
   - Update queries to SQL

2. **Compute:** Stay on Cloud Run
   - Increase min/max instances
   - Add Cloud Armor WAF
   - Enable CDN

3. **Monitoring:** Add more advanced features
   - Custom metrics
   - Distributed tracing
   - Error tracking (Sentry)

## Comparison: Node.js vs Python

| Aspect | Node.js | Python | Winner |
|--------|---------|--------|--------|
| Dependencies | 400+ | 6 | Python |
| Container size | ~500MB | ~100MB | Python |
| Build time | 2-3 min | 30 sec | Python |
| Security surface | Large | Small | Python |
| Type safety | TypeScript needed | Built-in | Python |
| Data processing | Weak | Strong | Python |
| Learning curve | Medium | Low | Python |
| Community | Huge | Huge | Tie |

**For this POC, Python is the clear winner.**

## Development Workflow

1. **Local Development**
   ```bash
   cd src/backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements-dev.txt
   uvicorn main:app --reload
   ```

2. **Testing**
   ```bash
   pytest
   ruff check .
   ```

3. **Deployment**
   ```bash
   git push origin main
   # Cloud Build automatically builds and deploys
   ```

## API Documentation

FastAPI auto-generates interactive API documentation:

- **Swagger UI:** `/docs`
- **ReDoc:** `/redoc`
- **OpenAPI JSON:** `/openapi.json`

No manual documentation needed - it's generated from your code and type hints.
