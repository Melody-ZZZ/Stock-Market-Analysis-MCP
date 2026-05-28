# Skill: literature

## Trigger
When the user asks to find existing alpha factors, research academic alphas, survey the literature,
or look for factor ideas to replicate.

## Input
- User provides: a theme or signal category (e.g., "momentum", "earnings surprise", "short interest")
- Optional: asset class, frequency, region constraints

## Workflow

### Step 1: Clarify scope
Ask (if not already clear):
- Signal category / economic intuition
- Preferred data inputs (price/volume only, or fundamentals/alternative data?)
- Acceptable complexity (single-line formula vs. multi-step pipeline)

### Step 2: Search the literature
Search for relevant papers and factor constructions across these sources (in order):

1. **SSRN** — preprints with replication code
2. **AQR Data Library** — documented factor definitions
3. **Journal of Finance / RFS / JFE** — peer-reviewed factor papers
4. **Quantpedia** — curated factor database with implementation notes
5. **Alpha Architect blog** — practitioner replications

Search queries to try:
- `"<theme>" factor construction daily equity`
- `"<theme>" alpha signal cross-sectional`
- `replication "<theme>" US equity`

### Step 3: Summarize findings
For each candidate factor found, output a structured entry:

```
Factor: <name>
Source: <paper title>, <authors>, <year> — <URL or DOI>
Signal: <1-2 sentence description of computation logic>
Data needed: <price | volume | fundamental | alternative>
Reported IC / Sharpe: <value if available>
Replication difficulty: Low / Medium / High
Notes: <data availability, look-ahead risks, decay concerns>
```

### Step 4: Rank and recommend
After listing candidates, rank by:
1. Data availability in current pipeline
2. Reported out-of-sample performance
3. Replication difficulty (prefer Low/Medium)

Recommend the top 1–3 factors to attempt next.

### Step 5: Hand off
For each recommended factor, draft the one-line factor description ready to pass into `/factor-query`
(to check for duplicates) and then `/alpha` (to implement).

## Error Handling
- No results found: broaden the theme, try synonym keywords, or suggest adjacent signal categories
- Paywalled paper: note the DOI and summarize from abstract + cited replications only

## Linked Skills
- After selecting a factor: run `/factor-query` to check for internal duplicates, then `/alpha` to implement
