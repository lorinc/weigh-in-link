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
│                         Python FastAPI                           │
│                      (Auto-scaling containers)                   │
└───────┬──────────────┬─────────────┬──────────────┬─────────────┘
        │              │             │              │
        ▼              ▼             ▼              ▼
   ┌──────────┐  ┌──────────┐  ┌──────────┐   ┌──────────┐
   │Cloud     │  │Vertex AI │  │Cloud     │   │Secret    │
   │Firestore │  │(Gemini)  │  │Storage   │   │Manager   │
   │(Primary  │  │Duplicate │  │(Static   │   │(Secrets) │
   │Database) │  │Detection │  │Assets)   │   │          │
   └──────────┘  └──────────┘  └──────────┘   └──────────┘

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
- Python with FastAPI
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

**Service:** Cloud Firestore (Native Mode)

**Configuration:**
- Firestore Native mode (not Datastore mode)
- Multi-region replication for high availability
- Automatic scaling
- Built-in backups and point-in-time recovery

**Data:**
- Sprints (collection)
- Participants (subcollection per sprint)
- Topics (subcollection per sprint)
- Participant Notes (subcollection per topic)
- Creator Notes (subcollection per topic)
- Support Allocations (subcollection per topic)
- Reports (subcollection per sprint)
- Fingerprint Logs (subcollection per sprint)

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

### 3.4 LLM Service (Duplicate Detection)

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

### 3.5 Static Assets

**Service:** Cloud Storage + Cloud CDN

**Contents:**
- Images, fonts, icons
- Compiled JavaScript/CSS bundles
- User manual/help documentation

**Configuration:**
- Public bucket with CDN enabled
- Cache-Control headers for long-term caching
- Versioned URLs for cache busting

### 3.6 Background Jobs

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
- Firestore security rules for data access control
- XSS protection via content security policy
- CSRF tokens on all mutations

### 5.3 Data Security

**Encryption:**
- At rest: Firestore automatic encryption
- In transit: TLS 1.3 for all connections
- Sensitive fields: Additional application-level encryption for fingerprints

**Access Control:**
- Service accounts with least privilege
- Cloud IAM for resource access
- Firestore security rules for document-level access control
- VPC Service Controls for data perimeter

## 6. Monitoring & Observability

### 6.1 Cloud Monitoring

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

### 6.2 Cloud Logging

**Log Aggregation:**
- Application logs (structured JSON)
- Access logs (Cloud Load Balancer)
- Firestore operation logs
- Security events (failed auth attempts)

**Log Retention:**
- 30 days in Cloud Logging
- 1 year in Cloud Storage (cold storage)

### 6.3 Alerting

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

**Firestore Backups:**
- Automated daily exports to Cloud Storage
- Point-in-time recovery (built-in, 7 days)
- Cross-region export storage for disaster recovery
- Monthly backup testing and restoration drills

**Configuration Backups:**
- Infrastructure as Code (Terraform)
- Version controlled in Git
- Secrets in Secret Manager

### 7.2 Recovery Objectives

**RPO (Recovery Point Objective):** Near-zero
- Firestore automatic multi-region replication
- Continuous synchronization across regions

**RTO (Recovery Time Objective):** Minimal (< 5 minutes)
- Automatic failover built into Firestore
- No manual intervention required for regional failures
- Cloud Run auto-deploys to healthy regions

### 7.3 Failover Procedure

**Automatic Failover:**
Firestore handles regional failover automatically:
1. Firestore detects region failure
2. Traffic automatically routes to healthy region
3. No data loss due to multi-region replication
4. Cloud Run instances continue serving from any region

**Manual Recovery (if needed):**
```bash
# Restore from backup export
1. Identify backup timestamp in Cloud Storage
2. Run: gcloud firestore import gs://backup-bucket/[TIMESTAMP]
3. Verify data integrity
4. Update application if needed
5. Send notifications to ops team
```

**Multi-Region Setup:**
- Primary region: europe-west1 (current)
- Firestore: Multi-region automatic replication
- Cloud Run: Deployed to europe-west1
- Load Balancer: Can route to multiple regions if needed

### 7.4 Backup Testing

**Monthly DR Drill:**
- Export Firestore data to Cloud Storage
- Restore to test Firestore instance
- Verify data integrity and completeness
- Test application functionality against restored data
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
| Firestore | 100M reads, 50M writes | $150 |
| Vertex AI (Gemini Flash) | 1M API calls | $100 |
| Cloud Storage + CDN | 1TB transfer | $80 |
| Cloud Monitoring | Standard metrics | $50 |
| **Total** | | **~$530/month** |

**Note:** For POC with ~200 users/day, costs will be **$0/month** (within free tier).

### 9.2 Cost Optimization Strategies

- Use Cloud Run min instances = 0 for non-critical services
- Cache LLM embeddings in Firestore to reduce API calls
- Use Cloud CDN for static assets
- Implement request deduplication
- Use Gemini Flash instead of Pro where possible
- Archive old sprints to Cloud Storage (cheaper than Firestore)
- Leverage Firestore free tier for POC (50K reads/day, 20K writes/day)
- Export old data to BigQuery for analytics instead of querying Firestore

## 10. Scalability Considerations

### 10.1 Current Architecture Limits

**With described setup:**
- 10,000 concurrent sprints
- 1M total participants
- 100k concurrent users
- 10k requests/second

### 10.2 Scaling Beyond

**If growth exceeds limits:**
- Implement caching layer (Cloud Memorystore for Redis)
- Use Firestore collection groups for efficient queries
- Archive inactive sprints to Cloud Storage
- Consider Cloud Spanner for global distribution (if needed)
- Implement rate limiting per tenant
- Add Cloud CDN for API responses
- Use Firestore composite indexes for complex queries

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
- Firestore database (primary data store)
- Basic authentication
- Core features (sprints, topics, supports)

### Phase 2: Enhanced Features (Weeks 5-8)
- Vertex AI duplicate detection
- Background jobs (Cloud Tasks)
- Email verification
- Advanced Firestore queries and indexes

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
