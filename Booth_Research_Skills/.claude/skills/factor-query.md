# Skill: factor-query

## Trigger
When the user describes a factor idea and wants to check if it already exists, or before starting `/alpha`.

## Input
- User provides: natural language description of the factor's computation logic
- Auto-fetched: alpha-query API endpoint from config

## Workflow

### Step 1: Formalize the description
Rewrite the user's idea as a precise computation description. Include:
- Input data (price, volume, fundamental, etc.)
- Transformation steps in order
- Lookback window and frequency
- Any cross-sectional normalization

Example:
> "20-day rolling z-score of (close - open) / open, cross-sectionally ranked within US equities each day"

### Step 2: Query the API
```python
import requests

payload = {
    "description": "<formalized description>",
    "threshold": 0.85  # similarity threshold
}
resp = requests.post("<ALPHA_QUERY_API_URL>", json=payload)
result = resp.json()
```

### Step 3: Interpret and advise

| API result | Recommendation |
|------------|----------------|
| No similar factors found | Proceed — trigger `/alpha` |
| Similarity 0.85–0.95 | Review existing factor; adjust lookback/normalization before proceeding |
| Similarity > 0.95 | Factor likely duplicate — propose a meaningful variation or abandon |

## Error Handling
- API timeout: retry once; if still failing, proceed with manual check of `output/factors/` listing
- Ambiguous description: ask the user to clarify before querying

## Notes
- Each query consumes API credits — avoid querying the same idea twice
- More specific descriptions yield more accurate similarity scores

## Linked Skills
- On "proceed" recommendation: trigger `/alpha`
