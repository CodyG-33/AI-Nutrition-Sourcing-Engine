# AI Nutrition Sourcing-Intelligence Engine

A B2B2C API and demo UI for scoring food attributes based on processing level, sourcing quality, nutrient density, and fat profile. This system intentionally avoids medical advice or body/lab inference, focusing strictly on footnotable food attributes.

## Core Thesis
Industrial production degrades nutritional value and shapes nutrition science. By evaluating specific measurable aspects of food quality (e.g., grass-finished vs grain-finished), we surface the invisible attributes of food.

This engine prioritizes:
1. Processing Level (via Open Food Facts NOVA scores)
2. Sourcing Quality (via proprietary curated `sourcing.json`)
3. Nutrient Density (via USDA FoodData Central)
4. Fat Profile (e.g., Omega-3 ratios)

## Requirements
- Python 3.9+
- Local environment

## Installation
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Running the App
Run the application with one command:
```bash
uvicorn app.main:app --reload
```
Navigate to `http://127.0.0.1:8000` to interact with the Vanilla JS Demo UI.

## Testing
Run the test suite using pytest:
```bash
pytest tests/
```
