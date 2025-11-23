# Test Suite for Report Generator

## Overview
Comprehensive test suite covering all report generation scenarios.

## Test Categories

### 1. Single Page Reports
- **test_single_page_report_with_metrics_only**: Metrics-only report
- **test_single_page_report_with_table**: Simple table report
- **test_single_page_report_with_charts**: Multiple chart types (pie, bar)

### 2. Multi-Page Reports
- **test_multi_page_report_with_large_table**: 100-row table spanning multiple pages
- **test_multi_page_mixed_content**: Mixed content with 50+ rows, charts, and metrics

### 3. Chart Types
- **test_single_page_report_with_charts**: Pie and bar charts
- **test_line_chart_report**: Line chart with multiple series
- **test_comprehensive_dashboard_report**: Donut chart

### 4. Complete Dashboard
- **test_comprehensive_dashboard_report**: Full dashboard with all components (metrics, tables, charts)
- **test_report_with_all_metric_variants**: All metric variant styles (success, danger, warning, neutral)

### 5. Error Handling
- **test_invalid_chart_reference**: Invalid chart ref_id
- **test_invalid_table_reference**: Invalid table ref_id
- **test_invalid_metric_reference**: Invalid metric id

### 6. List Objects
- **test_list_objects_basic**: Basic listing
- **test_list_objects_with_pagination**: Pagination support
- **test_list_objects_with_continuation_token**: Continuation token handling
- **test_list_objects_invalid_page_size**: Validation errors

## Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_report_generation.py

# Run specific test
pytest tests/test_report_generation.py::test_single_page_report_with_metrics_only

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=app
```

## Test Data Scenarios

### Metrics
- Success variant (green)
- Danger variant (red)
- Warning variant (yellow)
- Neutral variant (gray)

### Tables
- Small tables (3-5 rows)
- Large tables (100+ rows)
- Multiple column types (string, number, date)

### Charts
- Pie charts
- Donut charts
- Bar charts (single/multiple series)
- Line charts (single/multiple series)

### Layouts
- Metrics only
- Tables only
- Charts only
- Mixed content (all components)
- Multi-section reports

## Notes
- All tests upload to `reports/test/` prefix in R2
- Tests validate response structure and file size
- Error tests verify proper HTTP status codes (400, 422, 500)
