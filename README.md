# AI Opportunity Analyzer

This repository contains a minimal but fully working implementation of the **AI Opportunity Analyzer** described in the provided technical documentation.  The goal of the system is to accept a URL and business description, asynchronously orchestrate an AI‑powered analysis, and return high‑level insights about the opportunity.  While the production design calls for multiple services, message queues, and cloud infrastructure, this repository focuses on a lightweight, local setup that you can run entirely on your own machine.

## Architecture

The system is split into two microservices:

| Service         | Technology | Description |
|-----------------|------------|-------------|
| **Ingestion**   | Node.js    | Exposes a REST API at `POST /analysis` to accept new analysis requests.  Generates a unique ID, persists the request in memory, and forwards work to the analysis service.  Includes a `/health` endpoint for readiness/liveness checks. |
| **Analysis**    | Python     | Implements the core business logic for scoring opportunities.  Provides an endpoint at `POST /analyze` and a pure function `AnalysisService.calculate_disruption_risk` used by unit tests. |

The two services communicate over HTTP: the ingestion service forwards analysis requests to the Python analysis service running on port `8000`.  In a production deployment this would likely be handled via a message queue and background workers; this implementation keeps things simple to demonstrate the core concepts.

## Getting Started

### Prerequisites

* **Node.js 18+** (for the ingestion service)
* **Python 3.11+** (for the analysis service)

While the documentation mentions PostgreSQL, Redis and Docker, this repository stores requests in memory to reduce setup complexity.  You can add persistent storage later by following the schema and migration scripts in the `docs/` folder.

### Installation

1. **Clone the repository**

   ```bash
   git clone <your-repo-url> ai-opportunity-analyzer
   cd ai-opportunity-analyzer
   ```

2. **Install the ingestion service dependencies**

   ```bash
   cd services/ingestion
   npm install
   cd ../..
   ```

3. **Install the analysis service dependencies**

   ```bash
   cd services/analysis
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   cd ../..
   ```

### Running Locally

Open two terminal windows/tabs and start each service:

**Ingestion Service (Node.js)**

```bash
cd services/ingestion
npm run dev
```

**Analysis Service (Python)**

```bash
cd services/analysis
source .venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Once both services are running you can submit an analysis request:

```bash
curl -X POST http://localhost:3001/analysis \
     -H "Content-Type: application/json" \
     -d '{"url":"https://example.com","businessDescription":"SaaS CRM tool","priority":"standard"}'
```

The ingestion service will return a JSON response containing an `analysisId`, an initial `status`, and a `trackingUrl`.  Behind the scenes it will forward the request to the analysis service, which computes simple metrics and returns them.  In a real deployment the analysis would be asynchronous; here it happens immediately for demonstration purposes.

### Project Layout

```
ai-opportunity-analyzer/
├── docs/                     # Documentation from the provided ZIP
├── services/
│   ├── ingestion/            # Node.js API for submitting analysis requests
│   │   ├── package.json
│   │   ├── package-lock.json (generated)
│   │   ├── server.js         # Entry point for the ingestion service
│   │   └── .env.example      # Environment template for ingestion
│   └── analysis/             # Python API for performing the analysis
│       ├── requirements.txt
│       ├── analysis_service.py
│       └── main.py           # FastAPI application
└── README.md                 # This file
```

### Docs

All of the original documentation provided in the ZIP file lives under the `docs/` directory.  It’s preserved verbatim so you can refer back to the openapi spec, database schema, monitoring configuration, and security guidelines as you extend this implementation.  Use the checklist in the root of the documentation package to ensure your production build meets all requirements.

### Next Steps

This repository intentionally leaves room for further development.  Here are a few ideas:

* **Persistence:** Replace the in‑memory storage with a real PostgreSQL database using the schema in `docs/04_database/schema.sql` and a Node ORM like Knex or Prisma.
* **Message Queue:** Offload analysis execution to a background worker via Redis or a queue such as RabbitMQ.  This prevents blocking the ingestion API.
* **LLM Integration:** The `AnalysisService` currently uses a simple heuristic.  Integrate a large language model (GPT‑4, Claude, etc.) via the `openai` or `anthropic` SDKs to perform natural language analysis of the provided URLs.
* **Reporting:** Implement the reporting service described in the docs to generate PDF reports and serve them via a secure file storage solution.

Have fun exploring and extending the AI Opportunity Analyzer!