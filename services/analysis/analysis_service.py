"""
analysis_service.py
--------------------

This module encapsulates the core business logic for the AI Opportunity
Analyzer.  It is intentionally simple so that it can be extended as you
integrate real AI models.  The `AnalysisService` class provides a
`calculate_disruption_risk` method used in the supplied unit test and a
`perform_analysis` method that assembles a full analysis result.

You can inject dependencies such as an LLM client or database client
when constructing `AnalysisService`.  This makes the service easy to
mock in tests.
"""

from __future__ import annotations

import uuid
from typing import Dict, Any, Optional
import asyncio


class AnalysisService:
    """Core logic for assessing business opportunities."""

    def __init__(self, llm_client: Optional[Any] = None, db_client: Optional[Any] = None) -> None:
        self.llm_client = llm_client
        self.db_client = db_client

    async def calculate_disruption_risk(self, business_features: Dict[str, Any]) -> float:
        """
        Compute a risk score representing how likely a business is to be
        disrupted by large language models.  The score ranges from 0.0
        (no risk) to 1.0 (high risk).

        The heuristic implemented here is intentionally naive: it weights
        reliance on third‑party APIs, whether the product is a thin API
        wrapper, and the presence of network effects.  You should
        replace this logic with calls to a real LLM or ML model in a
        production system.

        Parameters
        ----------
        business_features: Dict[str, Any]
            A mapping containing at least the keys:
            - ``api_dependency_ratio`` (float): fraction of value derived from external APIs.
            - ``is_wrapper`` (bool): whether the product is merely a wrapper around another service.
            - ``has_network_effects`` (bool): whether the product benefits from network effects.

        Returns
        -------
        float
            A number between 0.0 and 1.0 indicating disruption risk.
        """
        # Extract features with defaults
        ratio = float(business_features.get('api_dependency_ratio', 0.0))
        is_wrapper = bool(business_features.get('is_wrapper', False))
        has_network_effects = bool(business_features.get('has_network_effects', False))

        # Start with a baseline risk equal to half of the API dependency ratio.
        risk = 0.5 * ratio

        # Being a thin wrapper over another service dramatically increases
        # risk because LLMs can directly interface with underlying APIs.
        if is_wrapper:
            risk += 0.4

        # Network effects reduce risk slightly because community and data
        # moats make disruption harder.
        if has_network_effects:
            risk -= 0.2

        # Clamp to [0.0, 1.0]
        risk = max(0.0, min(1.0, risk))
        await asyncio.sleep(0)  # yield control back to the event loop
        return risk

    async def perform_analysis(self, analysis_id: str, url: str, business_description: str, priority: str = 'standard') -> Dict[str, Any]:
        """
        Produce a complete analysis result for the given request.  This
        orchestrates calls to LLMs, internal heuristics, and any data
        sources to compute scores and insights.  The current implementation
        is synchronous and uses a simple heuristic for demonstration.

        Parameters
        ----------
        analysis_id: str
            The unique ID associated with the request.
        url: str
            The URL of the product or service to analyze.
        business_description: str
            Free‑form description of the business provided by the user.
        priority: str
            Priority tier (``standard`` or ``premium``).  Reserved for future use.

        Returns
        -------
        Dict[str, Any]
            A dictionary containing scores, raw metrics and insights.
        """
        # For demonstration we derive a simple feature set from the description
        # In reality you would parse the URL, scrape content and call an LLM
        # to extract structured features.
        lowered = business_description.lower()
        features = {
            'api_dependency_ratio': 0.8 if 'api' in lowered else 0.2,
            'is_wrapper': any(token in lowered for token in ['wrapper', 'api wrapper']),
            'has_network_effects': any(token in lowered for token in ['marketplace', 'platform', 'network'])
        }

        disruption_risk = await self.calculate_disruption_risk(features)

        # Compose a dummy metrics payload.  These numbers are placeholders
        # and should be replaced with real scoring logic.
        overall_score = int((1.0 - disruption_risk) * 100)
        market_fit_score = overall_score - 10
        technical_edge_score = overall_score - 20
        moat_strength_score = overall_score - 5

        insights = {
            'disruption_risk': disruption_risk,
            'summary': 'Based on the supplied description we estimate a disruption risk of {:.0%}.'.format(disruption_risk)
        }

        result = {
            'analysisId': analysis_id,
            'overall_score': overall_score,
            'market_fit_score': market_fit_score,
            'technical_edge_score': technical_edge_score,
            'moat_strength_score': moat_strength_score,
            'llm_disruption_risk': disruption_risk,
            'metrics': features,
            'insights': insights,
            'reportUrl': f'/reports/{analysis_id}.pdf'
        }

        # Persist the result via db_client if provided
        if self.db_client is not None:
            try:
                await self.db_client.save_result(result)
            except Exception:
                pass  # Swallow errors silently for now

        return result