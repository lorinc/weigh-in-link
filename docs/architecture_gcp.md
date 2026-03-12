# Weigh-In Sprint — Google Cloud Architecture

## 1. Overview

This document outlines the high-level architecture for deploying Weigh-In Sprint as a public-facing, multi-tenant system on Google Cloud Platform using fully managed services.

**Key Requirements:**
- No virtual machines (serverless/managed services only)
- Multi-tenant support
- Basic disaster recovery
- System monitoring
- LLM-based duplicate detection

## 2. Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        USERS (Web Browsers)                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Cloud CDN + Cloud Armor                      │
│                    (DDoS Protection, Caching)                    │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Cloud Load Balancer (HTTPS)                   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                         Cloud Run (Frontend)                     │
│                    Next.js/React Application                     │
│                      (Auto-scaling containers)                   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Cloud Run (Backend API)                   │
│                      Node.js/Express or FastAPI                  │
│                      (Auto-scaling containers)                   │
└───────┬──────────────┬─────────────┬──────────────┬─────────────┘
        │              │             │              │
        ▼              ▼             ▼              ▼
   ┌────────┐   ┌──────────┐  ┌──────────┐   ┌──────────┐
   │Cloud   │   │Cloud     │  │Vertex AI │   │Cloud     │
   │SQL     │   │Firestore │  │(Gemini)  │   │Storage   │
   │(Postgres)│ │(Sessions)│  │Duplicate │   │(Static   │
   │Primary │   │Real-time │  │Detection │   │Assets)   │
   │Database│   │Data      │  │          │   │          │
   └────┬───┘   └──────────┘  └──────────┘   └──────────┘
        │
        ▼
   ┌────────┐
   │Cloud   │
   │SQL     │
   │(Standby)│
   │DR Region│
   └────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    MONITORING & OPERATIONS                      │
├─────────────────────────────────────────────────────────────────┤
│  Cloud Monitoring  │  Cloud Logging  │  Error Reporting         │
│  Uptime Checks     │  Alerting       │  Cloud Trace             │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    BACKGROUND JOBS                              │
├─────────────────────────────────────────────────────────────────┤
│  Cloud Tasks (Sprint closure, email verification)               │
│  Cloud Scheduler (Cleanup, backups)                             │
└─────────────────────────────────────────────────────────────────┘
```

## 3. Core Components

### 3.1 Frontend Layer

**Service:** Cloud Run (Frontend Container)

**Technology Stack:**
- Next.js 14+ with App Router
- React 18+
- TailwindCSS for styling
- Deployed as containerized application

**Responsibilities:**
- Server-side rendering (SSR) for SEO and performance
- Client-side interactivity
- Session management
- Browser fingerprinting

**Scaling:**
- Auto-scales 0 to N instances based on traffic
- Minimum instances: 1 (for low latency)
- Maximum instances: 100 (configurable)

### 3.2 Backend API Layer

**Service:** Cloud Run (Backend Container)

**Technology Stack:**
- Node.js with Express or Python with FastAPI
- RESTful API design
- JWT for admin token validation
- Session tokens for participants

**Responsibilities:**
- Business logic
- Data validation
- Authentication/authorization
- Rate limiting
- Duplicate detection orchestration

**Scaling:**
- Auto-scales 0 to N instances
- Minimum instances: 2 (for availability)
- Maximum instances: 200 (configurable)

### 3.3 Primary Database

**Service:** Cloud SQL for PostgreSQL

**Configuration:**
- PostgreSQL 15+
- High availability (HA) configuration
- Automated backups (daily, 7-day retention)
- Point-in-time recovery enabled
- Read replicas for reporting queries (optional)

**Data:**
- Sprints
- Participants
- Topics
- Notes
- Support allocations
- Reports
- Fingerprint logs

**Disaster Recovery:**
- Automated backups to separate region
- Cross-region replica for DR (RPO: ~5 minutes, RTO: ~30 minutes)
- Backup retention: 30 days

### 3.4 Session Store

**Service:** Cloud Firestore (Native Mode)

**Purpose:**
- Real-time participant sessions
- Browser fingerprint cache
- Rate limiting counters
- Temporary verification codes

**Benefits:**
- Low latency reads/writes
- Real-time sync capabilities
- Automatic scaling
- No maintenance

### 3.5 LLM Service (Duplicate Detection)

**Service:** Vertex AI (Gemini API)

**Model:** Gemini 1.5 Flash or Gemini 1.5 Pro

**Usage:**
- Semantic similarity detection for topics
- Embedding generation for topic text
- Similarity scoring

**Pseudocode:**
```python
def detect_duplicates(new_topic_text, existing_topics):
    # Generate embedding for new topic
    new_embedding = vertex_ai.generate_embedding(new_topic_text)
    
    # Get embeddings for existing topics (cached)
    existing_embeddings = get_cached_embeddings(existing_topics)
    
    # Calculate cosine similarity
    similarities = []
    for topic, embedding in existing_embeddings:
        score = cosine_similarity(new_embedding, embedding)
        if score > 0.75:  # Threshold for "similar"
            similarities.append({
                'topic': topic,
                'score': score
            })
    
    # Return top 5 most similar
    return sorted(similarities, key=lambda x: x['score'], reverse=True)[:5]
```

**Cost Optimization:**
- Cache topic embeddings in Firestore
- Only generate embeddings for new topics
- Use Gemini Flash for cost efficiency

### 3.6 Static Assets

**Service:** Cloud Storage + Cloud CDN

**Contents:**
- Images, fonts, icons
- Compiled JavaScript/CSS bundles
- User manual/help documentation

**Configuration:**
- Public bucket with CDN enabled
- Cache-Control headers for long-term caching
- Versioned URLs for cache busting

### 3.7 Background Jobs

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

**Pseudocode:**
```python
# Cloud Scheduler triggers Cloud Run endpoint
@app.post("/cron/close-sprints")
def close_expired_sprints():
    now = datetime.utcnow()
    expired_sprints = db.query(Sprint).filter(
        Sprint.ends_at <= now,
        Sprint.is_closed == False
    ).all()
    
    for sprint in expired_sprints:
        sprint.is_closed = True
        db.commit()
        
        # Enqueue Cloud Task for cleanup
        tasks.enqueue('cleanup-sprint', sprint_id=sprint.id)
    
    return {"closed": len(expired_sprints)}
```

## 4. Data Model (High-Level Entity Diagram)

```
┌─────────────┐
│   Sprint    │
│─────────────│
│ id          │◄──────┐
│ title       │       │
│ starts_at   │       │
│ ends_at     │       │
│ admin_token │       │
└─────────────┘       │
                      │
                      │ sprint_id
                      │
┌─────────────┐       │      ┌─────────────┐
│ Participant │       │      │    Topic    │
│─────────────│       │      │─────────────│
│ id          │◄──────┼──────┤ id          │
│ sprint_id   │───────┘      │ sprint_id   │───────┐
│ pseudonym   │              │ participant │       │
│ fingerprint │              │ body        │       │
│ session     │              │ support_cnt │       │
└──────┬──────┘              └──────┬──────┘       │
       │                            │              │
       │                            │              │
       │ participant_id             │ topic_id     │
       │                            │              │
       ▼                            ▼              │
┌─────────────┐              ┌─────────────┐      │
│   Support   │              │Participant  │      │
│ Allocation  │              │    Note     │      │
│─────────────│              │─────────────│      │
│ participant │              │ participant │      │
│ topic_id    │              │ topic_id    │      │
│ count (1-2) │              │ body        │      │
└─────────────┘              └─────────────┘      │
                                                  │
                                                  │
                      ┌─────────────┐             │
                      │ Creator     │             │
                      │    Note     │             │
                      │─────────────│             │
                      │ topic_id    │◄────────────┘
                      │ body        │
                      └─────────────┘

┌─────────────┐              ┌─────────────┐
│   Report    │              │ Fingerprint │
│─────────────│              │     Log     │
│ participant │              │─────────────│
│ target_type │              │ sprint_id   │
│ target_id   │              │ fingerprint │
│ reason      │              │ details     │
└─────────────┘              └─────────────┘
```

## 5. Security Architecture

### 5.1 Network Security

**Cloud Armor (WAF):**
- DDoS protection
- Rate limiting per IP
- Geo-blocking (if needed)
- OWASP Top 10 protection

**HTTPS Only:**
- Managed SSL certificates (auto-renewal)
- TLS 1.3 minimum
- HSTS headers

### 5.2 Application Security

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
- Parameterized queries (SQL injection prevention)
- XSS protection via content security policy
- CSRF tokens on all mutations

### 5.3 Data Security

**Encryption:**
- At rest: Cloud SQL automatic encryption
- In transit: TLS 1.3 for all connections
- Sensitive fields: Additional application-level encryption for fingerprints

**Access Control:**
- Service accounts with least privilege
- Cloud IAM for resource access
- VPC Service Controls for data perimeter
- Private IP for Cloud SQL (no public exposure)

## 6. Monitoring & Observability

### 6.1 Cloud Monitoring

**Metrics to Track:**
- Request latency (p50, p95, p99)
- Error rates (4xx, 5xx)
- Cloud Run instance count
- Database connections
- Database CPU/memory usage
- API quota usage (Vertex AI)

**Dashboards:**
- System health overview
- Per-sprint metrics
- Cost tracking
- LLM usage and costs

### 6.2 Cloud Logging

**Log Aggregation:**
- Application logs (structured JSON)
- Access logs (Cloud Load Balancer)
- Database query logs (slow queries)
- Security events (failed auth attempts)

**Log Retention:**
- 30 days in Cloud Logging
- 1 year in Cloud Storage (cold storage)

### 6.3 Alerting

**Critical Alerts:**
- Error rate > 5% for 5 minutes
- API latency p95 > 2 seconds
- Database CPU > 80% for 10 minutes
- Cloud Run instance count at max
- Backup failure

**Notification Channels:**
- Email
- SMS (for critical)
- PagerDuty/Opsgenie integration (optional)

### 6.4 Uptime Monitoring

**Cloud Monitoring Uptime Checks:**
- HTTP checks every 1 minute
- Check from multiple regions
- Validate response content
- Alert on 2 consecutive failures

### 6.5 Error Reporting

**Cloud Error Reporting:**
- Automatic exception tracking
- Stack trace aggregation
- Error frequency analysis
- Integration with issue tracker

### 6.6 Tracing

**Cloud Trace:**
- Distributed tracing across services
- Identify bottlenecks
- Database query performance
- LLM API call latency

## 7. Disaster Recovery

### 7.1 Backup Strategy

**Database Backups:**
- Automated daily backups (Cloud SQL)
- Transaction logs for point-in-time recovery
- Cross-region backup storage
- Monthly backup testing

**Configuration Backups:**
- Infrastructure as Code (Terraform)
- Version controlled in Git
- Secrets in Secret Manager

### 7.2 Recovery Objectives

**RPO (Recovery Point Objective):** 5 minutes
- Continuous replication to standby region
- Transaction log shipping

**RTO (Recovery Time Objective):** 30 minutes
- Automated failover scripts
- Pre-configured standby environment
- Runbook for manual intervention

### 7.3 Failover Procedure

**Pseudocode:**
```bash
# Automated failover script
1. Detect primary region failure (health check)
2. Promote standby Cloud SQL replica to primary
3. Update Cloud Run services to point to new database
4. Update DNS/Load Balancer to new region
5. Verify application health
6. Send notifications to ops team
```

**Multi-Region Setup:**
- Primary region: us-central1
- DR region: us-east1
- Cloud SQL cross-region replica
- Cloud Run services deployed to both regions (standby in DR)
- Global Load Balancer for automatic failover

### 7.4 Backup Testing

**Monthly DR Drill:**
- Restore backup to test environment
- Verify data integrity
- Test application functionality
- Document recovery time
- Update runbooks

## 8. Deployment Pipeline

### 8.1 CI/CD

**Service:** Cloud Build

**Pipeline Stages:**
1. **Build:** Compile frontend and backend
2. **Test:** Unit tests, integration tests
3. **Security Scan:** Container vulnerability scanning
4. **Deploy to Staging:** Cloud Run staging environment
5. **E2E Tests:** Automated browser tests
6. **Deploy to Production:** Blue-green deployment
7. **Smoke Tests:** Verify production health

**Pseudocode:**
```yaml
# cloudbuild.yaml
steps:
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/backend:$COMMIT_SHA', './backend']
  
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/backend:$COMMIT_SHA']
  
  - name: 'gcr.io/google.com/cloudsdktool/cloud-sdk'
    args:
      - 'run'
      - 'deploy'
      - 'weighin-backend'
      - '--image=gcr.io/$PROJECT_ID/backend:$COMMIT_SHA'
      - '--region=us-central1'
      - '--platform=managed'
```

### 8.2 Environment Strategy

**Environments:**
- **Development:** Local Docker Compose
- **Staging:** Cloud Run (isolated project)
- **Production:** Cloud Run (production project)

**Configuration Management:**
- Environment variables via Cloud Run
- Secrets via Secret Manager
- Feature flags via Cloud Firestore

## 9. Cost Optimization

### 9.1 Estimated Monthly Costs (1000 active sprints, 50k participants)

| Service | Usage | Est. Cost |
|---------|-------|-----------|
| Cloud Run (Frontend) | ~10M requests | $50 |
| Cloud Run (Backend) | ~20M requests | $100 |
| Cloud SQL | db-n1-standard-2 HA | $350 |
| Firestore | 100M reads, 50M writes | $150 |
| Vertex AI (Gemini Flash) | 1M API calls | $100 |
| Cloud Storage + CDN | 1TB transfer | $80 |
| Cloud Monitoring | Standard metrics | $50 |
| **Total** | | **~$880/month** |

### 9.2 Cost Optimization Strategies

- Use Cloud Run min instances = 0 for non-critical services
- Cache LLM embeddings aggressively
- Use Cloud CDN for static assets
- Implement request deduplication
- Use Gemini Flash instead of Pro where possible
- Archive old sprints to cold storage (Cloud Storage)
- Use committed use discounts for Cloud SQL

## 10. Scalability Considerations

### 10.1 Current Architecture Limits

**With described setup:**
- 10,000 concurrent sprints
- 1M total participants
- 100k concurrent users
- 10k requests/second

### 10.2 Scaling Beyond

**If growth exceeds limits:**
- Add Cloud SQL read replicas
- Implement caching layer (Cloud Memorystore)
- Shard database by sprint_id
- Use Cloud Spanner for global distribution
- Implement rate limiting per tenant
- Add Cloud CDN for API responses

## 11. Multi-Tenancy Model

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

## 12. Compliance & Privacy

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

## 13. Implementation Phases

### Phase 1: MVP (Weeks 1-4)
- Cloud Run frontend + backend
- Cloud SQL database
- Basic authentication
- Core features (sprints, topics, supports)

### Phase 2: Enhanced Features (Weeks 5-8)
- Vertex AI duplicate detection
- Cloud Firestore sessions
- Background jobs (Cloud Tasks)
- Email verification

### Phase 3: Production Hardening (Weeks 9-12)
- Cloud Armor WAF
- DR setup (cross-region replica)
- Monitoring dashboards
- Alerting rules
- Load testing

### Phase 4: Optimization (Weeks 13-16)
- Performance tuning
- Cost optimization
- Advanced caching
- Documentation

---

This architecture provides a scalable, secure, and cost-effective foundation for Weigh-In Sprint on Google Cloud Platform using fully managed services.
