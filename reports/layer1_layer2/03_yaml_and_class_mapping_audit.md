# 03. YAML and Class Mapping Audit Report

## Original Class Names (From YAML and Model)
- `0: Racket`
- `1: ball`
- `2: object`
- `3: overlap`
- `4: racket`
- `5: tennis ball`
- `6: tennis racket`

## Normalized Semantic Groups
Based on the provided names, we can map them to the following standard groups:

| Original ID | Original Name   | Normalized Group | Confidence | Notes |
|-------------|-----------------|------------------|------------|-------|
| 0           | Racket          | RACKET_GROUP     | High       | Capitalized variant |
| 1           | ball            | BALL_GROUP       | High       | Standard ball |
| 2           | object          | OTHER_GROUP      | Medium     | Vague, likely irrelevant |
| 3           | overlap         | OTHER_GROUP      | Medium     | Vague, likely irrelevant |
| 4           | racket          | RACKET_GROUP     | High       | Standard racket |
| 5           | tennis ball     | BALL_GROUP       | High       | Specific ball |
| 6           | tennis racket   | RACKET_GROUP     | High       | Specific racket |

## Audit Warnings & Observations
1. **Duplicate Semantic Classes**: There are multiple variations of the same core objects (e.g., `Racket`, `racket`, `tennis racket`). Normalization is strictly required to reliably count ball and racket detections.
2. **Ambiguous Classes**: `object` and `overlap` are not descriptive. For the purpose of Layer 1 and Layer 2, these will be treated as `OTHER_GROUP` and generally ignored for positive activity scoring.
3. **Consistency**: Both the YAML file and the loaded `.pt` model agree on the class dictionary `{0: 'Racket', 1: 'ball', 2: 'object', 3: 'overlap', 4: 'racket', 5: 'tennis ball', 6: 'tennis racket'}`.
