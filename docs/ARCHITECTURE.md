# Architecture

## Overview

Weigh-In Sprint is deployed on Google Cloud Platform using fully managed services (no virtual machines).

**Key Requirements:**
- Serverless/managed services only
- Multi-tenant support
- Basic disaster recovery
- System monitoring
- LLM-based duplicate detection

## System Components

### Frontend Layer
**Service:** Integrated with Backend (Single Container)

**Technology Stack:**
- Server-side rendered HTML via Jinja2 templates
- Vanilla JavaScript for client-side interactivity
- TailwindCSS (CDN) for styling
- Static assets served via FastAPI StaticFiles

**Responsibilities:**
- Server-side rendering (SSR) for SEO and performance
- Client-side interactivity via vanilla JavaScript
- Session management
- Browser fingerprinting

**Architecture:**
- No separate frontend container
- HTML templates rendered by FastAPI backend
- Static files (CSS, JS) served from `/static` route
- Simplified deployment (single service)

### Backend API Layer
**Service:** Cloud Run (Backend Container)

**Technology Stack:**
- Python 3.11 with FastAPI 0.109.0
- RESTful API design
- JWT for admin token validation
- Session tokens for participants
- Jinja2 templates for HTML rendering
- Uvicorn ASGI server

**Responsibilities:**
- Business logic
- Data validation
- Authentication/authorization
- HTML page rendering (via Jinja2)
- Static file serving
- RESTful API endpoints
- Rate limiting
- Duplicate detection orchestration

**Scaling:**
- Auto-scales 0 to N instances
- Minimum instances: 2 (for availability)
- Maximum instances: 200 (configurable)

### Primary Database
**Service:** Cloud Firestore (Native Mode)

**Configuration:**
- Firestore Native mode (not Datastore mode)
- Multi-region replication for high availability
- Automatic scaling
- Built-in backups and point-in-time recovery

**Benefits:**
- **100% free tier** for POC usage (~200 users/day)
- **Fully managed** - no database administration
- **Real-time updates** - built-in real-time listeners
- **Auto-scaling** - handles traffic spikes automatically
- **Low latency** - optimized for document reads/writes
- **Simple queries** - sufficient for application needs

**Disaster Recovery:**
- Automatic multi-region replication
- Built-in backups with point-in-time recovery
- Export to Cloud Storage for long-term archival
- RPO: Near-zero (continuous replication)
- RTO: Minimal (automatic failover)

### LLM Service (Duplicate Detection)
**Service:** Vertex AI (Gemini API)

**Model:** Gemini 1.5 Flash or Gemini 1.5 Pro

**Usage:**
- Semantic similarity detection for topics
- Embedding generation for topic text
- Similarity scoring

**Cost Optimization:**
- Cache topic embeddings in Firestore
- Only generate embeddings for new topics
- Use Gemini Flash for cost efficiency

### Static Assets
**Service:** Cloud Storage + Cloud CDN

**Contents:**
- Images, fonts, icons
- Compiled JavaScript/CSS bundles
- User manual/help documentation

**Configuration:**
- Public bucket with CDN enabled
- Cache-Control headers for long-term caching
- Versioned URLs for cache busting

### Background Jobs
**Services:**
- **Cloud Tasks:** Asynchronous job queue
- **Cloud Scheduler:** Cron-like scheduling

**Use Cases:**

**Cloud Tasks:**
- Email verification code delivery
- Sprint auto-closure at end time
- Support return on topic archival
- Report notifications to creators

**Cloud Scheduler:**
- Daily cleanup of expired sessions (Firestore)
- Weekly database maintenance
- Monthly backup verification
- Hourly sprint closure check (redundancy)

## Technology Choices

### Why Monolithic Architecture (Single Container)?

**For a POC with 200 users/day:**

1. **Simplicity**
   - Single service to deploy, monitor, and debug
   - No inter-service communication overhead
   - Simpler CI/CD pipeline
   - Easier local development

2. **Cost Efficiency**
   - One Cloud Run service instead of two
   - Lower minimum instance costs
   - Reduced network egress between services
   - Simpler infrastructure = lower operational costs

3. **Performance**
   - No network latency between frontend and backend
   - Direct template rendering without API calls
   - Faster page loads for server-rendered content

4. **Development Speed**
   - Faster iteration cycles
   - No need to coordinate frontend/backend deployments
   - Shared code and types
   - Single codebase to maintain

**Trade-offs:**
- Cannot scale frontend and backend independently
- For POC scale (200 users/day), this is not a concern
- Can be split later if needed

### Why Python + FastAPI?

**For a POC with 200 users/day:**

1. **Minimal Dependencies**
   - 9 production packages (FastAPI, Uvicorn, Firestore, Pydantic, etc.)
   - Fewer security vulnerabilities to monitor
   - Faster dependency installation

2. **Smaller Containers**
   - ~100MB container size
   - Faster builds and deployments
   - Lower bandwidth costs

3. **Built-in Features**
   - Type hints (no separate @types packages)
   - Data validation (Pydantic)
   - Auto-generated API docs (Swagger/ReDoc)
   - Async support out of the box
   - Template rendering (Jinja2)

4. **Developer Experience**
   - Clean, readable code
   - Excellent IDE support
   - Rich standard library
   - Better for data processing if needed later

5. **Performance**
   - FastAPI is one of the fastest Python frameworks
   - Comparable to Node.js for I/O-bound operations
   - More than sufficient for 200 users/day

### Why Vanilla JavaScript (No React/Vue)?

**For a POC with simple UI:**

1. **Zero Build Step**
   - No webpack, vite, or bundler needed
   - Faster development iteration
   - Simpler deployment pipeline

2. **Minimal Complexity**
   - No framework learning curve
   - No state management libraries
   - Direct DOM manipulation for simple interactions

3. **Performance**
   - No framework overhead
   - Smaller JavaScript payload
   - Faster initial page load

4. **Sufficient for Use Case**
   - Forms and basic interactivity
   - No complex state management needed
   - Server-side rendering handles most UI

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

## Security Architecture

### Network Security
**Cloud Armor (WAF):**
- DDoS protection
- Rate limiting per IP
- Geo-blocking (if needed)
- OWASP Top 10 protection

**HTTPS Only:**
- Managed SSL certificates (auto-renewal)
- TLS 1.3 minimum
- HSTS headers

### Application Security
**Authentication:**
- Admin tokens: bcrypt hashed, 256-bit entropy
- Session tokens: JWT with 24-hour expiration
- No passwords for participants (session-based)

**Authorization:**
- Role-based access control (RBAC)
- Sprint creator verified via admin token
- Participant actions verified via session token

**Input Validation:**
- Server-side validation for all inputs
- Firestore security rules for data access control
- XSS protection via content security policy
- CSRF tokens on all mutations

### Data Security
**Encryption:**
- At rest: Firestore automatic encryption
- In transit: TLS 1.3 for all connections
- Sensitive fields: Additional application-level encryption for fingerprints

**Access Control:**
- Service accounts with least privilege
- Cloud IAM for resource access
- Firestore security rules for document-level access control
- VPC Service Controls for data perimeter

## Monitoring & Observability

### Cloud Monitoring
**Metrics to Track:**
- Request latency (p50, p95, p99)
- Error rates (4xx, 5xx)
- Cloud Run instance count
- Firestore read/write operations
- Firestore document count
- API quota usage (Vertex AI)

**Dashboards:**
- System health overview
- Per-sprint metrics
- Cost tracking
- LLM usage and costs

### Cloud Logging
**Log Aggregation:**
- Application logs (structured JSON)
- Access logs (Cloud Load Balancer)
- Firestore operation logs
- Security events (failed auth attempts)

**Log Retention:**
- 30 days in Cloud Logging
- 1 year in Cloud Storage (cold storage)

### Alerting
**Critical Alerts:**
- Error rate > 5% for 5 minutes
- API latency p95 > 2 seconds
- Firestore quota exceeded
- Cloud Run instance count at max
- Backup export failure

**Notification Channels:**
- Email
- SMS (for critical)
- PagerDuty/Opsgenie integration (optional)

### Uptime Monitoring
**Cloud Monitoring Uptime Checks:**
- HTTP checks every 1 minute
- Check from multiple regions
- Validate response content
- Alert on 2 consecutive failures

### Error Reporting
**Cloud Error Reporting:**
- Automatic exception tracking
- Stack trace aggregation
- Error frequency analysis
- Integration with issue tracker

### Tracing
**Cloud Trace:**
- Distributed tracing across services
- Identify bottlenecks
- Database query performance
- LLM API call latency

## Disaster Recovery

### Backup Strategy
**Firestore Backups:**
- Automated daily exports to Cloud Storage
- Point-in-time recovery (built-in, 7 days)
- Cross-region export storage for disaster recovery
- Monthly backup testing and restoration drills

**Configuration Backups:**
- Infrastructure as Code (Terraform)
- Version controlled in Git
- Secrets in Secret Manager

### Recovery Objectives
**RPO (Recovery Point Objective):** Near-zero
- Firestore automatic multi-region replication
- Continuous synchronization across regions

**RTO (Recovery Time Objective):** Minimal (< 5 minutes)
- Automatic failover built into Firestore
- No manual intervention required for regional failures
- Cloud Run auto-deploys to healthy regions

### Failover Procedure
**Automatic Failover:**
Firestore handles regional failover automatically:
1. Firestore detects region failure
2. Traffic automatically routes to healthy region
3. No data loss due to multi-region replication
4. Cloud Run instances continue serving from any region

**Multi-Region Setup:**
- Primary region: europe-west1 (current)
- Firestore: Multi-region automatic replication
- Cloud Run: Deployed to europe-west1
- Load Balancer: Can route to multiple regions if needed

## Deployment Topology

### CI/CD Pipeline
**Service:** Cloud Build

**Pipeline Stages:**
1. **Build:** Build single Docker container (Python backend + static assets)
2. **Test:** Unit tests, integration tests
3. **Security Scan:** Container vulnerability scanning
4. **Deploy to Staging:** Cloud Run staging environment
5. **E2E Tests:** Automated browser tests
6. **Deploy to Production:** Gradual rollout (10% → 50% → 100%)
7. **Smoke Tests:** Verify production health

### Environment Strategy
**Environments:**
- **Development:** Local Python + Firestore emulator
- **Staging:** Cloud Run (isolated project)
- **Production:** Cloud Run (production project)

**Configuration Management:**
- Environment variables via Cloud Run
- Secrets via Secret Manager
- Feature flags via Cloud Firestore

## Cost Optimization

### Estimated Monthly Costs (1000 active sprints, 50k participants)

| Service | Usage | Est. Cost |
|---------|-------|-----------|
| Cloud Run (Monolithic) | ~30M requests | $120 |
| Firestore | 100M reads, 50M writes | $150 |
| Vertex AI (Gemini Flash) | 1M API calls | $100 |
| Cloud Storage + CDN | 1TB transfer | $80 |
| Cloud Monitoring | Standard metrics | $50 |
| **Total** | | **~$500/month** |

**Note:** For POC with ~200 users/day, costs will be **$0/month** (within free tier).

### Cost Optimization Strategies
- Use Cloud Run min instances = 0 for non-critical services
- Cache LLM embeddings in Firestore to reduce API calls
- Use Cloud CDN for static assets
- Implement request deduplication
- Use Gemini Flash instead of Pro where possible
- Archive old sprints to Cloud Storage (cheaper than Firestore)
- Leverage Firestore free tier for POC (50K reads/day, 20K writes/day)
- Export old data to BigQuery for analytics instead of querying Firestore

## Scalability Considerations

### Current Architecture Limits
**With described setup:**
- 10,000 concurrent sprints
- 1M total participants
- 100k concurrent users
- 10k requests/second

### Scaling Beyond
**If growth exceeds limits:**
- Implement caching layer (Cloud Memorystore for Redis)
- Use Firestore collection groups for efficient queries
- Archive inactive sprints to Cloud Storage
- Consider Cloud Spanner for global distribution (if needed)
- Implement rate limiting per tenant
- Add Cloud CDN for API responses
- Use Firestore composite indexes for complex queries

## Multi-Tenancy Model

**Tenant Isolation:**
- Logical isolation (all sprints in same database)
- Sprint ID as tenant identifier
- Row-level security via application logic
- No cross-sprint data access

**Resource Sharing:**
- Shared Cloud Run instances
- Shared database with connection pooling
- Shared LLM API quota
- Per-sprint rate limiting

**Data Isolation:**
- All queries filtered by sprint_id
- Indexes on sprint_id for performance
- Foreign key constraints enforce boundaries
- Admin tokens unique per sprint

## Compliance & Privacy

**Data Residency:**
- All data stored in specified GCP region
- No cross-border data transfer (unless DR failover)

**Data Retention:**
- Active sprints: Indefinite
- Closed sprints: 1 year (configurable)
- Deleted sprints: 30-day soft delete, then purged
- Logs: 30 days hot, 1 year cold

**Privacy Controls:**
- Participant anonymity enforced
- Email addresses encrypted
- Fingerprints hashed
- GDPR-compliant data export/deletion

## Developer Dashboard (Admin Tool)

### Service Architecture
**Service:** Separate Cloud Run service (`weighin-dev-dashboard`)

**Deployment Model:** Standalone microservice

**Authentication:** Cloud Run IAM (no custom OAuth/session management)

**Technology Stack:**
- Python 3.11 with FastAPI
- Google Cloud Firestore client
- Uvicorn ASGI server
- TailwindCSS (CDN) for UI

### Security Model

**IAM-Based Authentication:**
- Service deployed with `--no-allow-unauthenticated` flag
- Requires `roles/run.invoker` IAM permission
- Uses GCP identity tokens for authentication
- No custom authentication code needed

**Access Methods:**
1. **Local Proxy (Recommended):**
   ```bash
   gcloud run services proxy weighin-dev-dashboard --port=8080 --region=europe-west1
   ```
   - Automatically handles authentication
   - Access via `http://localhost:8080`

2. **Direct Authenticated Request:**
   ```bash
   TOKEN=$(gcloud auth print-identity-token)
   curl -H "Authorization: Bearer $TOKEN" $SERVICE_URL
   ```

**Security Benefits:**
- Zero attack surface on public web
- Completely invisible to unauthorized users
- Battle-tested GCP IAM authentication
- Audit trail via Cloud Logging
- No OAuth credentials to manage
- No session secrets to rotate

### Isolation from Main Backend

**Separate Service Benefits:**
- No code paths in main backend that could leak admin functionality
- Independent scaling and resource allocation
- Separate deployment lifecycle
- No additional dependencies in main backend
- Clear separation of concerns (user-facing vs admin tools)

**Shared Resources:**
- Both services access same Firestore database
- Both use same GCP project
- Separate Cloud Run services with independent configurations

### Audit Logging

**Delete Operations:**
- All delete operations logged to Cloud Logging with WARNING level
- Log includes: sprint ID, title, participant count, topic count, notes count
- Logs accessible via Cloud Console or `gcloud logging read`

**Access Logs:**
- Cloud Run automatically logs all requests
- IAM authentication events logged by GCP
- Failed authentication attempts logged automatically
