# Security Checklist

## Authentication & Authorization
- [ ] JWT tokens with RS256 signing
- [ ] API key rotation every 90 days
- [ ] Rate limiting: 100 req/min per user
- [ ] RBAC with three tiers: viewer, analyst, admin

## Encryption
- [ ] TLS 1.3 for all API endpoints
- [ ] AES-256 encryption at rest
- [ ] AWS KMS for key management
- [ ] Automatic key rotation

## Input Validation
- [ ] URL format validation
- [ ] Business description length limits
- [ ] SQL injection prevention
- [ ] XSS protection

## Compliance
- [ ] GDPR data retention policies
- [ ] SOC 2 Type II controls
- [ ] PII automatic redaction
- [ ] Audit logging enabled
