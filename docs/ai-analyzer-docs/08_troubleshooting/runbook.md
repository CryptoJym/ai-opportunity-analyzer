# AI Opportunity Analyzer - Runbook

## Service Overview
The AI Opportunity Analyzer consists of three main services:
- Ingestion Service (Node.js) - Web scraping and content extraction
- Analysis Service (Python) - LLM orchestration and business analysis
- Reporting Service (Node.js) - PDF generation and storage

## Common Issues

### 1. Analysis Stuck in Processing
**Symptoms**: Analysis remains in 'processing' state for >1 hour

**Investigation**:
```bash
# Check pod logs
kubectl logs -f deployment/analysis-service -n analyzer-prod

# Check database
psql $DATABASE_URL -c "SELECT * FROM analysis_requests WHERE status = 'processing' AND created_at < NOW() - INTERVAL '1 hour';"
```

**Resolution**:
1. Identify stuck analysis ID
2. Check for LLM API errors
3. Manually retry or mark as failed

### 2. High Error Rate
**Symptoms**: Error rate >5% on dashboard

**Investigation**:
- Check LLM API status
- Verify API keys are valid
- Check rate limits

**Resolution**:
- Switch to fallback LLM provider
- Implement exponential backoff
- Scale down concurrent analyses

### 3. Slow Performance
**Symptoms**: P95 latency >60s

**Investigation**:
- Check queue depth
- Monitor database query performance
- Verify cache hit rate

**Resolution**:
- Scale up analysis workers
- Optimize database queries
- Increase cache TTL
