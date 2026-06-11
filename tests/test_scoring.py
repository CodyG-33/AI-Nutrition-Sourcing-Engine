import pytest
from app.scoring.engine import ScoringEngine

@pytest.mark.asyncio
async def test_score_product_grassfed():
    engine = ScoringEngine()
    result = await engine.score_product("Grass-fed Ground Beef")
    
    assert result.product_name == "Grass-fed Ground Beef"
    assert result.sourcing_quality.score == 95
    assert len(result.sourcing_quality.citations) > 0
    assert result.fat_profile.score > 60

@pytest.mark.asyncio
async def test_score_product_conventional():
    engine = ScoringEngine()
    result = await engine.score_product("Conventional Ground Beef")
    
    assert result.product_name == "Conventional Ground Beef"
    assert result.sourcing_quality.score == 20
    assert len(result.sourcing_quality.citations) == 0

@pytest.mark.asyncio
async def test_score_product_not_found():
    engine = ScoringEngine()
    result = await engine.score_product("Unknown Product 123")
    
    assert result.overall_score == 0
    assert result.confidence_score == 0
    assert result.metadata.get("error") is not None
