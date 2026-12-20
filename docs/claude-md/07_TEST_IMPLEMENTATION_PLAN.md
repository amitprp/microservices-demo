# Test Implementation Plan — Compare Service

## Quality Focus: Testing

As per the assignment requirements, we focus on **Testing Quality** which requires:
- Measurement: Number of automated tests, pass/fail in CI
- Improvement: Unit tests + integration tests for the compare service
- Evaluation: Test suite runs, prevents regressions

---

## Current Test State (Before Enhancement)

### Unit Tests (`test_compare_logic.py`) — 7 tests

| Test Name | Function Tested | Purpose |
|-----------|-----------------|---------|
| `test_validate_product_ids_two_ok` | `validate_product_ids` | Valid input with 2 IDs |
| `test_validate_product_ids_three_ok` | `validate_product_ids` | Valid input with 3 IDs |
| `test_validate_product_ids_one_error` | `validate_product_ids` | Error when < 2 IDs |
| `test_validate_product_ids_four_error` | `validate_product_ids` | Error when > 3 IDs |
| `test_validate_product_ids_non_list_error` | `validate_product_ids` | Error when not a list |
| `test_validate_product_ids_duplicates_allowed` | `validate_product_ids` | Duplicate IDs are permitted |
| `test_format_money_units_and_nanos` | `format_money` | Currency formatting |
| `test_build_summary_picks_cheapest_and_formats_price` | `build_summary` | Cheapest product summary |

### Integration Tests (`test_compareservice.py`) — 2 tests

| Test Name | Endpoint | Purpose |
|-----------|----------|---------|
| `test_compare_products_success` | `POST /compare` | Valid comparison returns products + summary |
| `test_compare_products_missing_ids` | `POST /compare` | Missing product_ids returns 400 |

**Total Before: 9 tests**

---

## New Tests Required (After Feature Matrix Enhancement)

### Unit Tests for `extract_features()` — 6 tests

| Test Name | Purpose | Input | Expected Output |
|-----------|---------|-------|-----------------|
| `test_extract_features_single_match` | Single keyword found | `"This is a recycled product"`, `["recycled", "vintage"]` | `{"recycled": True, "vintage": False}` |
| `test_extract_features_multiple_matches` | Multiple keywords found | `"Recycled and durable item"`, `["recycled", "durable", "vintage"]` | `{"recycled": True, "durable": True, "vintage": False}` |
| `test_extract_features_no_matches` | No keywords in description | `"Just a regular product"`, `["recycled", "vintage"]` | `{"recycled": False, "vintage": False}` |
| `test_extract_features_case_insensitive` | Uppercase should match | `"RECYCLED materials"`, `["recycled"]` | `{"recycled": True}` |
| `test_extract_features_word_boundary` | Partial word should NOT match | `"unrecycled materials"`, `["recycled"]` | `{"recycled": False}` |
| `test_extract_features_empty_description` | Empty string input | `""`, `["recycled"]` | `{"recycled": False}` |

### Unit Tests for `build_feature_matrix()` — 5 tests

| Test Name | Purpose | Input | Expected Output |
|-----------|---------|-------|-----------------|
| `test_build_feature_matrix_basic` | Basic matrix generation | 2 products with different features | Matrix with detected features only |
| `test_build_feature_matrix_filters_unused_features` | Features with all `false` are excluded | Products where "vintage" appears nowhere | `features` list excludes "vintage" |
| `test_build_feature_matrix_empty_products` | Empty product list | `[]` | `{"features": [], "matrix": {}}` |
| `test_build_feature_matrix_no_features_found` | No keywords in any description | Products with generic descriptions | `{"features": [], "matrix": {"id1": {}, "id2": {}}}` |
| `test_build_feature_matrix_sorted_features` | Features list is alphabetically sorted | Products with "durable", "authentic", "recycled" | `features: ["authentic", "durable", "recycled"]` |

### Integration Tests for Feature Matrix — 3 tests

| Test Name | Endpoint | Purpose |
|-----------|----------|---------|
| `test_compare_response_includes_feature_matrix` | `POST /compare` | Response contains `feature_matrix` field |
| `test_compare_feature_matrix_structure` | `POST /compare` | Matrix has correct structure (`features` list + `matrix` dict) |
| `test_compare_feature_matrix_matches_products` | `POST /compare` | Matrix keys match returned product IDs |

---

## Complete Test Suite Summary

### Unit Tests (`test_compare_logic.py`)

```
EXISTING (8 tests):
├── test_validate_product_ids_two_ok
├── test_validate_product_ids_three_ok
├── test_validate_product_ids_one_error
├── test_validate_product_ids_four_error
├── test_validate_product_ids_non_list_error
├── test_validate_product_ids_duplicates_allowed
├── test_format_money_units_and_nanos
└── test_build_summary_picks_cheapest_and_formats_price

NEW - extract_features (6 tests):
├── test_extract_features_single_match
├── test_extract_features_multiple_matches
├── test_extract_features_no_matches
├── test_extract_features_case_insensitive
├── test_extract_features_word_boundary
└── test_extract_features_empty_description

NEW - build_feature_matrix (5 tests):
├── test_build_feature_matrix_basic
├── test_build_feature_matrix_filters_unused_features
├── test_build_feature_matrix_empty_products
├── test_build_feature_matrix_no_features_found
└── test_build_feature_matrix_sorted_features
```

### Integration Tests (`test_compareservice.py`)

```
EXISTING (2 tests):
├── test_compare_products_success
└── test_compare_products_missing_ids

NEW - feature_matrix (3 tests):
├── test_compare_response_includes_feature_matrix
├── test_compare_feature_matrix_structure
└── test_compare_feature_matrix_matches_products
```

---

## Test Counts

| Category | Before | After | Added |
|----------|--------|-------|-------|
| Unit Tests | 8 | 19 | +11 |
| Integration Tests | 2 | 5 | +3 |
| **Total** | **10** | **24** | **+14** |

---

## Test Implementation Order

When implementing tests (after backend logic is complete):

1. **Phase 1: Unit tests for `extract_features()`**
   - These test the core keyword extraction logic
   - No external dependencies, pure function testing

2. **Phase 2: Unit tests for `build_feature_matrix()`**
   - Depends on `extract_features()` working correctly
   - Tests the aggregation and filtering logic

3. **Phase 3: Integration tests for feature matrix**
   - Tests the full API response
   - Requires mock of ProductCatalogService (already set up)

---

## Running Tests

```bash
# Run all unit tests
cd src/compareservice && python -m pytest tests/test_compare_logic.py -v

# Run all integration tests
cd src/compareservice && python -m pytest tests/test_compareservice.py -v

# Run all tests with coverage
cd src/compareservice && python -m pytest tests/ -v --cov=. --cov-report=term-missing
```

---

## Quality Measurement Evidence

For the report, we will capture:

1. **Before screenshot**: `pytest tests/ -v` showing 10 tests passing
2. **After screenshot**: `pytest tests/ -v` showing 24 tests passing
3. **Coverage report**: Show line coverage percentage
4. **CI integration**: Tests run automatically (if CI is configured)

This demonstrates a **140% increase** in test coverage (10 → 24 tests).
