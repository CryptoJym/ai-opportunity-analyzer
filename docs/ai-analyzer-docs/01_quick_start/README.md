# AI Opportunity Analyzer - Quick Start Guide

## Prerequisites
- Docker 20.10+
- Node.js 18+
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

## Setup Instructions

### 1. Clone Repository
```bash
git clone https://github.com/your-org/ai-opportunity-analyzer.git
cd ai-opportunity-analyzer
```

### 2. Environment Configuration
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Start Services
```bash
docker-compose up -d
npm install
npm run dev
```

### 4. Verify Installation
```bash
curl http://localhost:3000/health
```
