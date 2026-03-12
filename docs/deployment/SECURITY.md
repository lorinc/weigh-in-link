# Security Best Practices

This document outlines security measures implemented in the Weigh-In Sprint infrastructure.

## Network Security

### VPC Configuration
- **Private networking** for Cloud Run services
- **VPC Service Controls** to create security perimeter
- **Private Google Access** enabled for GCP services
- **Firewall rules** restrict traffic to necessary ports only

### Cloud Armor (WAF)
- **DDoS protection** with adaptive layer 7 defense
- **Rate limiting**: 100 requests/minute per IP
- **OWASP Top 10 protection**:
  - XSS (Cross-Site Scripting) blocking
  - SQL injection prevention
  - CSRF protection
- **Geo-blocking** capability (configurable)
- **IP allowlist/blocklist** support

## Application Security

### Service Accounts
- **Least privilege principle**: Each service has minimal required permissions
- **Dedicated service account** for backend
- **No default service accounts** used
- **IAM roles** explicitly defined:
  - Backend: Secret Manager Accessor, Firestore User, Storage Object Admin, Vertex AI User

### Secrets Management
- **Secret Manager** for all sensitive data
- **No hardcoded secrets** in code or configuration
- **Automatic rotation** capability
- **Audit logging** for secret access
- **Version control** for secrets

### Authentication & Authorization
- **Admin tokens**: bcrypt hashed, 256-bit entropy
- **Session tokens**: JWT with expiration
- **No passwords** for participants (session-based)
- **HTTPS only** (TLS 1.3 minimum)

## Data Security

### Encryption
- **At rest**: Automatic encryption for Cloud SQL and Cloud Storage
- **In transit**: TLS 1.3 for all connections
- **Application-level encryption** for sensitive fields (fingerprints)
- **Key management**: Google-managed encryption keys (GMEK)

### Database Security (Firestore)
- **Automatic encryption** at rest and in transit
- **IAM-based access control**
- **Firestore security rules** (when applicable)
- **Automated backups** via export to Cloud Storage
- **Deletion protection** via Terraform
- **No public access** (service account only)

### Access Control
- **VPC Service Controls** for data perimeter
- **IAM-based Firestore access**
- **No direct database access** from internet
- **Service account authentication** only

## Dependency Security

### Automated Scanning
- **Dependabot** monitors dependencies weekly
- **pip-audit** runs in CI/CD pipeline
- **Snyk** scans for vulnerabilities
- **Container scanning** for Docker images
- **Severity threshold**: Block high/critical vulnerabilities

### Dependency Management
- **Exact version pinning** in requirements.txt
- **No wildcards** in version specifications
- **Regular updates** via automated PRs
- **Security-only updates** prioritized
- **Vulnerability alerts** via email

### Supply Chain Security
- **Verified publishers** for PyPI packages
- **Package integrity** checks via pip
- **Slim Python base images** for containers
- **Minimal dependencies** (only 6 production packages)
- **Non-root user** in containers

## CI/CD Security

### Build Pipeline
- **Isolated build environments**
- **No secrets in logs**
- **Artifact signing** (optional)
- **Provenance tracking**
- **Reproducible builds**

### Deployment Security
- **Manual approval** for production deployments
- **Gradual rollout** (10% → 50% → 100%)
- **Automated rollback** on errors
- **Smoke tests** before traffic shift
- **Audit trail** for all deployments

## Monitoring & Incident Response

### Security Monitoring
- **Cloud Logging** for all security events
- **Failed authentication attempts** logged
- **Anomaly detection** via Cloud Monitoring
- **Security Command Center** integration
- **Real-time alerts** for suspicious activity

### Incident Response
- **Runbook** for common security incidents
- **Automated response** for known threats
- **Escalation procedures** documented
- **Post-incident reviews** required
- **Lessons learned** documented

### Audit Logging
- **Admin activity** logged
- **Data access** logged
- **Configuration changes** logged
- **90-day retention** minimum
- **Tamper-proof** logging

## Compliance

### Data Privacy
- **GDPR compliance** measures
- **Data minimization** principle
- **Right to erasure** implemented
- **Data export** capability
- **Privacy by design**

### Data Retention
- **Active sprints**: Indefinite
- **Closed sprints**: 1 year (configurable)
- **Deleted sprints**: 30-day soft delete
- **Logs**: 30 days hot, 1 year cold
- **Backups**: 30 days

### Data Residency
- **Regional deployment** (europe-west1, Belgium)
- **EU data residency** - all data stays in Europe
- **GDPR compliant** by design
- **Compliance certifications**: ISO 27001, SOC 2

## Security Checklist

### Pre-Deployment
- [ ] All secrets stored in Secret Manager
- [ ] Service accounts have minimal permissions
- [ ] VPC configured with private subnets
- [ ] Cloud Armor policies applied
- [ ] SSL/TLS certificates configured
- [ ] Firewall rules reviewed
- [ ] Security scanning passed
- [ ] Vulnerability assessment completed

### Post-Deployment
- [ ] Monitoring alerts configured
- [ ] Uptime checks enabled
- [ ] Backup verification completed
- [ ] DR failover tested
- [ ] Incident response plan documented
- [ ] Security training completed
- [ ] Penetration testing scheduled
- [ ] Compliance audit passed

### Ongoing
- [ ] Weekly dependency updates
- [ ] Monthly security reviews
- [ ] Quarterly penetration tests
- [ ] Annual compliance audits
- [ ] Continuous monitoring
- [ ] Regular backup tests
- [ ] DR drills (quarterly)
- [ ] Security awareness training

## Vulnerability Disclosure

If you discover a security vulnerability:

1. **Do not** open a public issue
2. **Email** security@weighin.link
3. **Include** detailed description and reproduction steps
4. **Wait** for acknowledgment (within 48 hours)
5. **Coordinate** disclosure timeline

We follow **responsible disclosure** practices and will credit researchers appropriately.

## Security Contacts

- **Security Team**: security@weighin.link
- **Incident Response**: incidents@weighin.link
- **Compliance**: compliance@weighin.link

## References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [Google Cloud Security Best Practices](https://cloud.google.com/security/best-practices)
