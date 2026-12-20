# Feature Matrix Enhancement — Compare Service Backend

## Overview

Enhance the compare service to extract features/keywords from product descriptions and return a feature matrix showing which products have which attributes.

## Current State

The compare service currently:
- Accepts 2-3 product IDs
- Fetches product details from ProductCatalogService
- Returns products with name, price, description, categories
- Generates a simple summary identifying the cheapest product

## Enhancement: Feature Matrix

### Concept

Parse product descriptions for common e-commerce keywords/features and build a comparison matrix:

```json
{
  "feature_matrix": {
    "features": ["recycled", "vintage", "durable", "lightweight"],
    "matrix": {
      "OLJCESPC7Z": {"recycled": true, "vintage": false, "durable": true, "lightweight": false},
      "66VCHSJNUP": {"recycled": false, "vintage": true, "durable": false, "lightweight": true}
    }
  }
}
```

### Backend Implementation

#### 1. Feature Keywords Dictionary

Define a curated list of feature keywords relevant to the Online Boutique product catalog:

```python
FEATURE_KEYWORDS = [
    # Materials & Sustainability
    "recycled", "organic", "sustainable", "eco-friendly",
    # Quality & Durability
    "durable", "premium", "handmade", "authentic",
    # Physical Properties
    "lightweight", "portable", "compact", "vintage",
    # Style
    "classic", "modern", "stylish", "minimalist",
]
```

#### 2. New Functions in `compare_logic.py`

```python
def extract_features(description: str, keywords: list[str]) -> dict[str, bool]:
    """
    Scan description text for presence of each keyword.
    Returns dict mapping keyword -> True/False
    """
    pass

def build_feature_matrix(products: list[dict], keywords: list[str]) -> dict:
    """
    For each product, extract features from description.
    Returns:
    {
        "features": [list of features found in ANY product],
        "matrix": {
            product_id: {feature: bool, ...},
            ...
        }
    }
    Only includes features that appear in at least one product.
    """
    pass
```

#### 3. Updated API Response

The `/compare` endpoint response will be extended:

```json
{
  "products": [...],
  "summary": "Product X is the cheapest at $19.99",
  "feature_matrix": {
    "features": ["recycled", "vintage", "durable"],
    "matrix": {
      "OLJCESPC7Z": {"recycled": true, "vintage": false, "durable": true},
      "66VCHSJNUP": {"recycled": false, "vintage": true, "durable": false}
    }
  }
}
```

### Implementation Details

#### Feature Extraction Logic

1. **Case-insensitive matching** — Convert description to lowercase before scanning
2. **Word boundary matching** — Match whole words only (avoid "recycled" matching inside "unrecycled")
3. **Union of detected features** — Only return features that appear in at least one product (skip features with all `false`)
4. **Sorted output** — Return features list sorted alphabetically for consistent ordering

#### Edge Cases

| Case | Behavior |
|------|----------|
| No features found in any product | Return empty `features` list and empty `matrix` entries |
| Product has empty description | All features = `false` for that product |
| Duplicate keywords in description | Still just `true` (boolean, not count) |

### Files to Modify

| File | Changes |
|------|---------|
| `src/compareservice/compare_logic.py` | Add `FEATURE_KEYWORDS`, `extract_features()`, `build_feature_matrix()` |
| `src/compareservice/compareservice.py` | Call `build_feature_matrix()` and include in response |
| `src/compareservice/tests/test_compare_logic.py` | Add unit tests for new functions |
| `src/compareservice/openapi.yaml` | Update response schema to include `feature_matrix` |

### Testing Strategy

#### Unit Tests (`test_compare_logic.py`)

1. `test_extract_features_single_match` — Description with one keyword
2. `test_extract_features_multiple_matches` — Description with several keywords
3. `test_extract_features_no_matches` — Description with no keywords
4. `test_extract_features_case_insensitive` — "RECYCLED" should match "recycled"
5. `test_extract_features_word_boundary` — "unrecycled" should NOT match "recycled"
6. `test_build_feature_matrix_filters_unused` — Features with all `false` are excluded
7. `test_build_feature_matrix_empty_products` — Empty list returns empty matrix

#### Integration Test (`test_compareservice.py`)

1. Verify `/compare` response includes `feature_matrix` field
2. Verify matrix structure matches expected schema

### Definition of Done

- [ ] `extract_features()` function implemented with word-boundary matching
- [ ] `build_feature_matrix()` function implemented
- [ ] `/compare` endpoint returns `feature_matrix` in response
- [ ] All unit tests passing
- [ ] OpenAPI spec updated
