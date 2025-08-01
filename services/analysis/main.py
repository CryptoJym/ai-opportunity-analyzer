"""
FastAPI application serving the analysis service.

This service exposes a `/analyze` endpoint that accepts an analysis
request, invokes the `AnalysisService` to produce scores and insights,
and returns the result.  A `/health` endpoint is also provided for
liveness checks.
"""

from __future__ import annotations

import uuid
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from analysis_service import AnalysisService


class AnalysisRequest(BaseModel):
    analysis_id: Optional[str] = Field(None, description="Client‑supplied ID; if omitted a new UUID will be generated")
    url: str = Field(..., description="URL of the product or company to analyze")
    business_description: str = Field(..., description="Free‑form description of the business")
    priority: str = Field('standard', description="Priority tier (standard|premium)")


app = FastAPI(title="AI Opportunity Analyzer - Analysis Service")

# Create a single instance of the service to reuse across requests
analysis_service = AnalysisService()


@app.post('/analyze')
async def analyze(req: AnalysisRequest):
    """Perform an analysis and return scores and insights."""
    analysis_id = req.analysis_id or str(uuid.uuid4())
    try:
        result = await analysis_service.perform_analysis(
            analysis_id=analysis_id,
            url=req.url,
            business_description=req.business_description,
            priority=req.priority
        )
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get('/health')
async def health():
    """Return liveness information."""
    return {"status": "ok"}