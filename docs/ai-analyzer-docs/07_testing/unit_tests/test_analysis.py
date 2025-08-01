import pytest
from unittest.mock import Mock
from services.analysis import AnalysisService

class TestAnalysisService:
    @pytest.fixture
    def analysis_service(self):
        return AnalysisService(
            llm_client=Mock(),
            db_client=Mock()
        )

    @pytest.mark.asyncio
    async def test_calculate_disruption_risk(self, analysis_service):
        # Given
        business_features = {
            'api_dependency_ratio': 0.8,
            'is_wrapper': True,
            'has_network_effects': False
        }

        # When
        risk = await analysis_service.calculate_disruption_risk(business_features)

        # Then
        assert 0 <= risk <= 1
        assert risk > 0.7  # High risk due to wrapper nature
