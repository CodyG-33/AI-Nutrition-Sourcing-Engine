import json
import os
from typing import Dict, Any, List
from .models import SourcingScoreResponse, ScoreComponent, Citation
from app.data_sources.usda_client import USDAClient
from app.data_sources.off_client import OpenFoodFactsClient
from app.data_sources.curated_client import CuratedDataClient

class ScoringEngine:
    def __init__(self):
        self.usda_client = USDAClient()
        self.off_client = OpenFoodFactsClient()
        self.curated_client = CuratedDataClient()
        self.weights = self._load_weights()

    def _load_weights(self) -> Dict[str, float]:
        weights_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'scoring_weights.json')
        if os.path.exists(weights_path):
            with open(weights_path, 'r') as f:
                data = json.load(f)
                return data.get('default', {})
        # Fallback defaults
        return {
            "processing_level": 0.3,
            "sourcing_quality": 0.4,
            "nutrient_density": 0.15,
            "fat_profile": 0.15
        }

    async def score_product(self, query: str) -> SourcingScoreResponse:
        """
        Scores a product by looking up curated data first, then fetching USDA/OFF data.
        For demo purposes, query matches 'upc' or 'search_term' in curated data.
        """
        # 1. Check curated data
        curated_data = self.curated_client.get_product_by_upc(query)
        if not curated_data:
            curated_data = self.curated_client.get_product_by_search_term(query)

        if not curated_data:
            # For this MVP, if we don't have it in curated, return a low confidence score
            # Real app would search OFF/USDA directly
            return SourcingScoreResponse(
                product_name=query,
                overall_score=0,
                confidence_score=0,
                processing_level=ScoreComponent(score=50, reason="No data found"),
                sourcing_quality=ScoreComponent(score=50, reason="No data found"),
                nutrient_density=ScoreComponent(score=50, reason="No data found"),
                fat_profile=ScoreComponent(score=50, reason="No data found"),
                metadata={"error": "Product not found in curated database"}
            )

        upc = curated_data.get('upc')
        usda_fdc_id = curated_data.get('usda_fdc_id')
        overrides = curated_data.get('sourcing_overrides', {})

        # 2. Fetch external data (mocked/cached for speed)
        off_data = None
        if upc:
            off_data = await self.off_client.get_product_by_upc(upc)
        
        usda_data = None
        if usda_fdc_id:
            usda_data = await self.usda_client.get_food_by_fdc_id(usda_fdc_id)

        # 3. Calculate sub-scores
        processing_score = self._calculate_processing(off_data, overrides)
        sourcing_score = self._calculate_sourcing(overrides)
        nutrient_score = self._calculate_nutrient_density(usda_data, overrides)
        fat_score = self._calculate_fat_profile(usda_data, overrides)

        # 4. Calculate overall score using weights
        w = self.weights
        overall = (
            processing_score.score * w.get('processing_level', 0.3) +
            sourcing_score.score * w.get('sourcing_quality', 0.4) +
            nutrient_score.score * w.get('nutrient_density', 0.15) +
            fat_score.score * w.get('fat_profile', 0.15)
        )

        confidence = 100.0
        if not off_data: confidence -= 20
        if not usda_data: confidence -= 20

        return SourcingScoreResponse(
            product_name=curated_data.get('name', query),
            upc=upc,
            overall_score=round(overall, 1),
            confidence_score=confidence,
            processing_level=processing_score,
            sourcing_quality=sourcing_score,
            nutrient_density=nutrient_score,
            fat_profile=fat_score
        )

    def _calculate_processing(self, off_data: dict, overrides: dict) -> ScoreComponent:
        # If no OFF data, default to 50
        score = 50.0
        reason = "Processing level unknown."
        
        if off_data:
            nova_group = off_data.get('nova_group')
            if nova_group == 1:
                score = 100.0
                reason = "Unprocessed or minimally processed."
            elif nova_group == 2:
                score = 80.0
                reason = "Processed culinary ingredients."
            elif nova_group == 3:
                score = 40.0
                reason = "Processed foods."
            elif nova_group == 4:
                score = 10.0
                reason = "Ultra-processed foods. Contains industrial formulations."
        
        return ScoreComponent(score=score, reason=reason)

    def _calculate_sourcing(self, overrides: dict) -> ScoreComponent:
        score = overrides.get('sourcing_quality', 50.0)
        reason = overrides.get('sourcing_reason', "Standard commodity sourcing assumed.")
        citations_data = overrides.get('citations', [])
        citations = [Citation(**c) for c in citations_data]
        return ScoreComponent(score=score, reason=reason, citations=citations)

    def _calculate_nutrient_density(self, usda_data: dict, overrides: dict) -> ScoreComponent:
        # Mock calculation: in a real app, evaluate micronutrients from USDA data
        score = 70.0
        reason = "Baseline whole food nutrient density."
        if not usda_data:
            score = 50.0
            reason = "Missing USDA baseline."
        return ScoreComponent(score=score, reason=reason)

    def _calculate_fat_profile(self, usda_data: dict, overrides: dict) -> ScoreComponent:
        score = 60.0 # Baseline
        reason = "Standard lipid profile."
        
        adj = overrides.get('fat_profile_adjustment')
        if adj:
            score = min(100.0, score + adj)
            reason = overrides.get('fat_profile_reason', reason)
            
        return ScoreComponent(score=score, reason=reason)
