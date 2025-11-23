import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_single_page_report_with_metrics_only():
    """Test report with only metrics - single page"""
    payload = {
        "title": "Quick Metrics Report",
        "report_period": "January 2025",
        "template_path": "agrisync/request_report",
        "metrics": [
            {
                "id": "total",
                "label": "Total Requests",
                "value": "100",
                "unit": "",
                "variant": "neutral",
            },
            {
                "id": "approved",
                "label": "Approved",
                "value": "75",
                "unit": "%",
                "variant": "success",
            },
            {
                "id": "rejected",
                "label": "Rejected",
                "value": "25",
                "unit": "%",
                "variant": "danger",
            },
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Summary Metrics"},
                {"type": "metric-row", "metric_ids": ["total", "approved", "rejected"]},
            ]
        },
        "r2": {"bucket_prefix": "reports/test", "file_key": "metrics-only.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Quick Metrics Report"
    assert data["size_bytes"] > 0
    assert "metrics-only.pdf" in data["key"]


def test_single_page_report_with_table():
    """Test report with single table - single page"""
    payload = {
        "title": "Simple Table Report",
        "report_period": "February 2025",
        "template_path": "agrisync/request_report",
        "tables": [
            {
                "id": "summary_table",
                "title": "Request Summary",
                "columns": [
                    {
                        "id": "status",
                        "header": "Status",
                        "field": "status",
                        "type": "string",
                    },
                    {
                        "id": "count",
                        "header": "Count",
                        "field": "count",
                        "type": "number",
                    },
                ],
                "rows": [
                    {"status": "Approved", "count": 45},
                    {"status": "Rejected", "count": 15},
                    {"status": "Pending", "count": 10},
                ],
            }
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Request Summary"},
                {"type": "table", "ref_id": "summary_table"},
            ]
        },
        "r2": {"bucket_prefix": "reports/test", "file_key": "single-table.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Simple Table Report"
    assert data["size_bytes"] > 0


def test_single_page_report_with_charts():
    """Test report with multiple chart types - single page"""
    payload = {
        "title": "Charts Report",
        "report_period": "March 2025",
        "template_path": "agrisync/request_report",
        "charts": [
            {
                "id": "pie_chart",
                "title": "Distribution Pie Chart",
                "chart_type": "pie",
                "mapping": {"label": "category", "value": "count"},
                "data": [
                    {"category": "Type A", "count": 30},
                    {"category": "Type B", "count": 45},
                    {"category": "Type C", "count": 25},
                ],
            },
            {
                "id": "bar_chart",
                "title": "Monthly Comparison",
                "chart_type": "bar",
                "mapping": {"x": "month", "y": ["requests"]},
                "data": [
                    {"month": "Jan", "requests": 100},
                    {"month": "Feb", "requests": 150},
                    {"month": "Mar", "requests": 120},
                ],
            },
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Distribution Analysis"},
                {"type": "chart", "ref_id": "pie_chart"},
                {"type": "header", "text": "Monthly Trends"},
                {"type": "chart", "ref_id": "bar_chart"},
            ]
        },
        "r2": {"bucket_prefix": "reports/test", "file_key": "charts-report.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Charts Report"
    assert data["size_bytes"] > 0


def test_multi_page_report_with_large_table():
    """Test report with large table spanning multiple pages"""
    rows = [
        {
            "id": i,
            "name": f"Item {i}",
            "value": i * 10,
            "status": "Active" if i % 2 == 0 else "Inactive",
        }
        for i in range(1, 101)
    ]

    payload = {
        "title": "Large Table Report",
        "report_period": "Q1 2025",
        "template_path": "agrisync/request_report",
        "tables": [
            {
                "id": "large_table",
                "title": "Complete Item List (100 rows)",
                "columns": [
                    {"id": "id", "header": "ID", "field": "id", "type": "number"},
                    {"id": "name", "header": "Name", "field": "name", "type": "string"},
                    {
                        "id": "value",
                        "header": "Value",
                        "field": "value",
                        "type": "number",
                    },
                    {
                        "id": "status",
                        "header": "Status",
                        "field": "status",
                        "type": "string",
                    },
                ],
                "rows": rows,
            }
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Complete Item Listing"},
                {"type": "table", "ref_id": "large_table"},
            ]
        },
        "r2": {"bucket_prefix": "reports/test", "file_key": "large-table.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Large Table Report"
    assert data["size_bytes"] > 5000  # Multi-page should be larger


def test_comprehensive_dashboard_report():
    """Test full dashboard with metrics, tables, and charts"""
    payload = {
        "title": "Request Distribution Report",
        "report_period": "October 22, 2025 – October 29, 2025",
        "details": {
            "generated_date": "October 29, 2025",
            "generated_for": "John Doe",
            "generated_by": "Agrisync System",
        },
        "template_path": "agrisync/request_report",
        "tables": [
            {
                "id": "verdict_table",
                "title": "Verdict Distribution",
                "columns": [
                    {
                        "id": "category",
                        "header": "Category",
                        "field": "category",
                        "type": "string",
                    },
                    {
                        "id": "count",
                        "header": "Requests",
                        "field": "count",
                        "type": "number",
                    },
                ],
                "rows": [
                    {"category": "Approved Requests", "count": 69},
                    {"category": "Rejected Requests", "count": 31},
                ],
            }
        ],
        "charts": [
            {
                "id": "predictive_distribution",
                "title": "Predictive Insight Distribution",
                "chart_type": "donut",
                "mapping": {"label": "category", "value": "count"},
                "data": [
                    {"category": "Likely Approved", "count": 55},
                    {"category": "Likely Rejected", "count": 35},
                    {"category": "Custom", "count": 10},
                ],
            },
            {
                "id": "verdict_chart",
                "title": "Verdict Distribution",
                "chart_type": "bar",
                "mapping": {"x": "category", "y": ["count"]},
                "data": [
                    {"category": "Approved", "count": 69},
                    {"category": "Rejected", "count": 31},
                ],
            },
        ],
        "metrics": [
            {
                "id": "approved_pct",
                "label": "Approved Requests",
                "value": "55",
                "unit": "%",
                "variant": "success",
            },
            {
                "id": "rejected_pct",
                "label": "Rejected Requests",
                "value": "35",
                "unit": "%",
                "variant": "danger",
            },
            {
                "id": "custom_pct",
                "label": "Custom Requests",
                "value": "10",
                "unit": "%",
                "variant": "neutral",
            },
            {
                "id": "total_requests",
                "label": "Total Requests",
                "value": "100",
                "unit": "",
                "variant": "neutral",
            },
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Predictive Insight Distribution"},
                {"type": "chart", "ref_id": "predictive_distribution"},
                {"type": "metric-row", "metric_ids": ["approved_pct", "rejected_pct"]},
                {"type": "metric-row", "metric_ids": ["custom_pct", "total_requests"]},
                {"type": "header", "text": "Verdict Distribution"},
                {"type": "metric-row", "metric_ids": ["total_requests"]},
                {"type": "table", "ref_id": "verdict_table"},
                {"type": "chart", "ref_id": "verdict_chart"},
            ]
        },
        "r2": {
            "bucket_prefix": "reports/agrisync/request-distribution/2025-10-29",
            "file_key": "request-distribution-report-1234.pdf",
        },
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Request Distribution Report"
    assert data["size_bytes"] > 0
    assert "request-distribution-report-1234.pdf" in data["key"]


def test_line_chart_report():
    """Test report with line chart"""
    payload = {
        "title": "Trend Analysis Report",
        "report_period": "Q1 2025",
        "template_path": "agrisync/request_report",
        "charts": [
            {
                "id": "trend_line",
                "title": "Monthly Request Trends",
                "chart_type": "line",
                "mapping": {"x": "month", "y": ["approved", "rejected"]},
                "data": [
                    {"month": "Jan", "approved": 45, "rejected": 15},
                    {"month": "Feb", "approved": 50, "rejected": 20},
                    {"month": "Mar", "approved": 55, "rejected": 18},
                    {"month": "Apr", "approved": 60, "rejected": 22},
                ],
            }
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Request Trends Over Time"},
                {"type": "chart", "ref_id": "trend_line"},
            ]
        },
        "r2": {"bucket_prefix": "reports/test", "file_key": "line-chart.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Trend Analysis Report"


def test_multi_page_mixed_content():
    """Test multi-page report with mixed content"""
    large_rows = [
        {"region": f"Region {i}", "sales": i * 1000, "growth": f"{i}%"}
        for i in range(1, 51)
    ]

    payload = {
        "title": "Annual Business Report",
        "report_period": "FY 2025",
        "details": {
            "generated_date": "December 2025",
            "generated_for": "Agrisync Internal Team",
        },
        "template_path": "agrisync/request_report",
        "metrics": [
            {
                "id": "revenue",
                "label": "Total Revenue",
                "value": "1.2M",
                "unit": "",
                "variant": "success",
            },
            {
                "id": "growth",
                "label": "YoY Growth",
                "value": "25",
                "unit": "%",
                "variant": "success",
            },
            {
                "id": "customers",
                "label": "Active Customers",
                "value": "5000",
                "unit": "",
                "variant": "neutral",
            },
        ],
        "tables": [
            {
                "id": "regional_data",
                "title": "Regional Performance Data",
                "columns": [
                    {
                        "id": "region",
                        "header": "Region",
                        "field": "region",
                        "type": "string",
                    },
                    {
                        "id": "sales",
                        "header": "Sales",
                        "field": "sales",
                        "type": "number",
                    },
                    {
                        "id": "growth",
                        "header": "Growth",
                        "field": "growth",
                        "type": "string",
                    },
                ],
                "rows": large_rows,
            }
        ],
        "charts": [
            {
                "id": "revenue_pie",
                "title": "Revenue by Category",
                "chart_type": "pie",
                "mapping": {"label": "category", "value": "amount"},
                "data": [
                    {"category": "Product A", "amount": 400000},
                    {"category": "Product B", "amount": 500000},
                    {"category": "Product C", "amount": 300000},
                ],
            },
            {
                "id": "quarterly_bar",
                "title": "Quarterly Performance",
                "chart_type": "bar",
                "mapping": {"x": "quarter", "y": ["revenue"]},
                "data": [
                    {"quarter": "Q1", "revenue": 250000},
                    {"quarter": "Q2", "revenue": 300000},
                    {"quarter": "Q3", "revenue": 350000},
                    {"quarter": "Q4", "revenue": 300000},
                ],
            },
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Executive Summary"},
                {
                    "type": "metric-row",
                    "metric_ids": ["revenue", "growth", "customers"],
                },
                {"type": "header", "text": "Revenue Breakdown"},
                {"type": "chart", "ref_id": "revenue_pie"},
                {"type": "header", "text": "Quarterly Trends"},
                {"type": "chart", "ref_id": "quarterly_bar"},
                {"type": "header", "text": "Regional Performance"},
                {"type": "table", "ref_id": "regional_data"},
            ]
        },
        "r2": {"bucket_prefix": "reports/test", "file_key": "annual-report.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Annual Business Report"
    assert data["size_bytes"] > 10000  # Should be substantial


def test_report_for_user():
    """Test report generated for a specific user"""
    payload = {
        "title": "Monthly Activity Report",
        "report_period": "January 2025",
        "details": {
            "generated_date": "January 31, 2025",
            "generated_for": "John Doe (User ID: 12345)",
            "generated_by": "Agrisync Reporting System",
        },
        "template_path": "agrisync/request_report",
        "metrics": [
            {
                "id": "total_requests",
                "label": "Total Requests",
                "value": "45",
                "unit": "",
                "variant": "neutral",
            },
            {
                "id": "approved",
                "label": "Approved",
                "value": "38",
                "unit": "",
                "variant": "success",
            },
            {
                "id": "pending",
                "label": "Pending",
                "value": "7",
                "unit": "",
                "variant": "warning",
            },
        ],
        "tables": [
            {
                "id": "activity_table",
                "title": "Recent Activity",
                "columns": [
                    {"id": "date", "header": "Date", "field": "date", "type": "string"},
                    {
                        "id": "action",
                        "header": "Action",
                        "field": "action",
                        "type": "string",
                    },
                    {
                        "id": "status",
                        "header": "Status",
                        "field": "status",
                        "type": "string",
                    },
                ],
                "rows": [
                    {
                        "date": "2025-01-28",
                        "action": "Loan Request",
                        "status": "Approved",
                    },
                    {
                        "date": "2025-01-25",
                        "action": "Profile Update",
                        "status": "Completed",
                    },
                    {
                        "date": "2025-01-20",
                        "action": "Document Upload",
                        "status": "Approved",
                    },
                ],
            }
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Summary"},
                {
                    "type": "metric-row",
                    "metric_ids": ["total_requests", "approved", "pending"],
                },
                {"type": "header", "text": "Activity Details"},
                {"type": "table", "ref_id": "activity_table"},
            ]
        },
        "r2": {
            "bucket_prefix": "reports/users/12345",
            "file_key": "monthly-activity-jan-2025.pdf",
        },
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Monthly Activity Report"
    assert "users/12345" in data["key"]


def test_report_for_agrisync_internal():
    """Test report generated for Agrisync internal team"""
    payload = {
        "title": "Platform Analytics Report",
        "report_period": "Q1 2025",
        "details": {
            "generated_date": "March 31, 2025",
            "generated_for": "Agrisync Internal Team",
            "generated_by": "Analytics Engine",
        },
        "template_path": "agrisync/request_report",
        "metrics": [
            {
                "id": "total_users",
                "label": "Total Users",
                "value": "5,420",
                "unit": "",
                "variant": "success",
            },
            {
                "id": "active_users",
                "label": "Active Users",
                "value": "3,890",
                "unit": "",
                "variant": "success",
            },
            {
                "id": "new_signups",
                "label": "New Signups",
                "value": "1,250",
                "unit": "",
                "variant": "neutral",
            },
            {
                "id": "churn_rate",
                "label": "Churn Rate",
                "value": "2.5",
                "unit": "%",
                "variant": "warning",
            },
        ],
        "charts": [
            {
                "id": "user_growth",
                "title": "User Growth Trend",
                "chart_type": "line",
                "mapping": {"x": "month", "y": ["users"]},
                "data": [
                    {"month": "Jan", "users": 4500},
                    {"month": "Feb", "users": 4900},
                    {"month": "Mar", "users": 5420},
                ],
            }
        ],
        "tables": [
            {
                "id": "top_regions",
                "title": "Top Performing Regions",
                "columns": [
                    {
                        "id": "region",
                        "header": "Region",
                        "field": "region",
                        "type": "string",
                    },
                    {
                        "id": "users",
                        "header": "Users",
                        "field": "users",
                        "type": "number",
                    },
                    {
                        "id": "growth",
                        "header": "Growth",
                        "field": "growth",
                        "type": "string",
                    },
                ],
                "rows": [
                    {"region": "North America", "users": 2100, "growth": "+15%"},
                    {"region": "Europe", "users": 1800, "growth": "+12%"},
                    {"region": "Asia Pacific", "users": 1520, "growth": "+20%"},
                ],
            }
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Platform Overview"},
                {"type": "metric-row", "metric_ids": ["total_users", "active_users"]},
                {"type": "metric-row", "metric_ids": ["new_signups", "churn_rate"]},
                {"type": "header", "text": "Growth Analysis"},
                {"type": "chart", "ref_id": "user_growth"},
                {"type": "header", "text": "Regional Performance"},
                {"type": "table", "ref_id": "top_regions"},
            ]
        },
        "r2": {
            "bucket_prefix": "reports/internal/analytics",
            "file_key": "platform-analytics-q1-2025.pdf",
        },
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Platform Analytics Report"
    assert "internal/analytics" in data["key"]


def test_report_with_details():
    """Test report with full details metadata"""
    payload = {
        "title": "User Report with Details",
        "report_period": "January 2025",
        "details": {
            "generated_date": "January 15, 2025",
            "generated_for": "Jane Smith",
            "generated_by": "Agrisync Reporting System",
        },
        "template_path": "agrisync/request_report",
        "metrics": [
            {
                "id": "m1",
                "label": "Total Items",
                "value": "150",
                "unit": "",
                "variant": "neutral",
            }
        ],
        "layout": {"sections": [{"type": "metric-row", "metric_ids": ["m1"]}]},
        "r2": {"bucket_prefix": "reports/test", "file_key": "report-with-details.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "User Report with Details"


def test_report_with_partial_details():
    """Test report with partial details (only generated_date)"""
    payload = {
        "title": "Internal Report",
        "details": {
            "generated_date": "January 2025",
            "generated_for": "Agrisync Internal",
        },
        "template_path": "agrisync/request_report",
        "metrics": [
            {
                "id": "m1",
                "label": "Count",
                "value": "50",
                "unit": "",
                "variant": "neutral",
            }
        ],
        "layout": {"sections": [{"type": "metric-row", "metric_ids": ["m1"]}]},
        "r2": {"bucket_prefix": "reports/test", "file_key": "partial-details.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200


def test_report_with_all_metric_variants():
    """Test report with all metric variant styles"""
    payload = {
        "title": "Metric Variants Report",
        "template_path": "agrisync/request_report",
        "metrics": [
            {
                "id": "m1",
                "label": "Success Metric",
                "value": "95",
                "unit": "%",
                "variant": "success",
            },
            {
                "id": "m2",
                "label": "Danger Metric",
                "value": "5",
                "unit": "%",
                "variant": "danger",
            },
            {
                "id": "m3",
                "label": "Warning Metric",
                "value": "15",
                "unit": "%",
                "variant": "warning",
            },
            {
                "id": "m4",
                "label": "Neutral Metric",
                "value": "100",
                "unit": "",
                "variant": "neutral",
            },
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "All Metric Variants"},
                {"type": "metric-row", "metric_ids": ["m1", "m2"]},
                {"type": "metric-row", "metric_ids": ["m3", "m4"]},
            ]
        },
        "r2": {"bucket_prefix": "reports/test", "file_key": "metric-variants.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200


def test_invalid_chart_reference():
    """Test error handling for invalid chart reference"""
    payload = {
        "title": "Invalid Report",
        "template_path": "agrisync/request_report",
        "charts": [
            {
                "id": "chart1",
                "title": "Chart",
                "chart_type": "pie",
                "mapping": {"label": "x", "value": "y"},
                "data": [{"x": "A", "y": 10}],
            }
        ],
        "layout": {"sections": [{"type": "chart", "ref_id": "nonexistent_chart"}]},
        "r2": {"bucket_prefix": "reports/test", "file_key": "invalid.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 400
    assert "Unknown chart ref_id" in response.json()["detail"]


def test_invalid_table_reference():
    """Test error handling for invalid table reference"""
    payload = {
        "title": "Invalid Report",
        "template_path": "agrisync/request_report",
        "tables": [
            {
                "id": "table1",
                "title": "Table",
                "columns": [
                    {"id": "c1", "header": "Col", "field": "f", "type": "string"}
                ],
                "rows": [{"f": "value"}],
            }
        ],
        "layout": {"sections": [{"type": "table", "ref_id": "nonexistent_table"}]},
        "r2": {"bucket_prefix": "reports/test", "file_key": "invalid.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 400
    assert "Unknown table ref_id" in response.json()["detail"]


def test_invalid_metric_reference():
    """Test error handling for invalid metric reference"""
    payload = {
        "title": "Invalid Report",
        "template_path": "agrisync/request_report",
        "metrics": [
            {
                "id": "m1",
                "label": "Metric",
                "value": "10",
                "unit": "",
                "variant": "neutral",
            }
        ],
        "layout": {
            "sections": [{"type": "metric-row", "metric_ids": ["nonexistent_metric"]}]
        },
        "r2": {"bucket_prefix": "reports/test", "file_key": "invalid.pdf"},
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 400
    assert "Unknown metric id" in response.json()["detail"]


def test_multi_page_charts_and_tables():
    """Test multi-page report with multiple large tables and charts interspersed"""
    # Create 3 large tables with 40 rows each
    table1_rows = [
        {
            "id": i,
            "product": f"Product {i}",
            "sales": i * 100,
            "region": f"Region {i % 5}",
        }
        for i in range(1, 41)
    ]
    table2_rows = [
        {"id": i, "customer": f"Customer {i}", "orders": i * 5, "revenue": i * 500}
        for i in range(1, 41)
    ]
    table3_rows = [
        {
            "id": i,
            "employee": f"Employee {i}",
            "department": f"Dept {i % 8}",
            "performance": f"{i}%",
        }
        for i in range(1, 41)
    ]

    payload = {
        "title": "Multi-Page Charts and Tables Report",
        "report_period": "Q4 2025",
        "details": {
            "generated_date": "December 31, 2025",
            "generated_for": "Executive Team",
            "generated_by": "Analytics Department",
        },
        "template_path": "agrisync/request_report",
        "tables": [
            {
                "id": "sales_table",
                "title": "Product Sales Data (40 rows)",
                "columns": [
                    {"id": "id", "header": "ID", "field": "id", "type": "number"},
                    {
                        "id": "product",
                        "header": "Product",
                        "field": "product",
                        "type": "string",
                    },
                    {
                        "id": "sales",
                        "header": "Sales",
                        "field": "sales",
                        "type": "number",
                    },
                    {
                        "id": "region",
                        "header": "Region",
                        "field": "region",
                        "type": "string",
                    },
                ],
                "rows": table1_rows,
            },
            {
                "id": "customer_table",
                "title": "Customer Orders Data (40 rows)",
                "columns": [
                    {"id": "id", "header": "ID", "field": "id", "type": "number"},
                    {
                        "id": "customer",
                        "header": "Customer",
                        "field": "customer",
                        "type": "string",
                    },
                    {
                        "id": "orders",
                        "header": "Orders",
                        "field": "orders",
                        "type": "number",
                    },
                    {
                        "id": "revenue",
                        "header": "Revenue",
                        "field": "revenue",
                        "type": "number",
                    },
                ],
                "rows": table2_rows,
            },
            {
                "id": "employee_table",
                "title": "Employee Performance Data (40 rows)",
                "columns": [
                    {"id": "id", "header": "ID", "field": "id", "type": "number"},
                    {
                        "id": "employee",
                        "header": "Employee",
                        "field": "employee",
                        "type": "string",
                    },
                    {
                        "id": "department",
                        "header": "Department",
                        "field": "department",
                        "type": "string",
                    },
                    {
                        "id": "performance",
                        "header": "Performance",
                        "field": "performance",
                        "type": "string",
                    },
                ],
                "rows": table3_rows,
            },
        ],
        "charts": [
            {
                "id": "sales_pie",
                "title": "Sales Distribution by Region",
                "chart_type": "pie",
                "mapping": {"label": "region", "value": "amount"},
                "data": [
                    {"region": "North", "amount": 25000},
                    {"region": "South", "amount": 30000},
                    {"region": "East", "amount": 20000},
                    {"region": "West", "amount": 25000},
                ],
            },
            {
                "id": "revenue_line",
                "title": "Monthly Revenue Trend",
                "chart_type": "line",
                "mapping": {"x": "month", "y": ["revenue", "target"]},
                "data": [
                    {"month": "Jan", "revenue": 50000, "target": 45000},
                    {"month": "Feb", "revenue": 55000, "target": 50000},
                    {"month": "Mar", "revenue": 60000, "target": 55000},
                    {"month": "Apr", "revenue": 58000, "target": 60000},
                    {"month": "May", "revenue": 65000, "target": 62000},
                    {"month": "Jun", "revenue": 70000, "target": 65000},
                ],
            },
            {
                "id": "orders_bar",
                "title": "Orders by Category",
                "chart_type": "bar",
                "mapping": {"x": "category", "y": ["orders"]},
                "data": [
                    {"category": "Electronics", "orders": 150},
                    {"category": "Clothing", "orders": 200},
                    {"category": "Food", "orders": 180},
                    {"category": "Books", "orders": 120},
                    {"category": "Toys", "orders": 90},
                ],
            },
            {
                "id": "performance_donut",
                "title": "Employee Performance Distribution",
                "chart_type": "donut",
                "mapping": {"label": "rating", "value": "count"},
                "data": [
                    {"rating": "Excellent", "count": 15},
                    {"rating": "Good", "count": 20},
                    {"rating": "Average", "count": 10},
                    {"rating": "Needs Improvement", "count": 5},
                ],
            },
        ],
        "metrics": [
            {
                "id": "total_sales",
                "label": "Total Sales",
                "value": "100K",
                "unit": "",
                "variant": "success",
            },
            {
                "id": "total_orders",
                "label": "Total Orders",
                "value": "740",
                "unit": "",
                "variant": "neutral",
            },
            {
                "id": "avg_revenue",
                "label": "Avg Revenue",
                "value": "59.7K",
                "unit": "",
                "variant": "success",
            },
        ],
        "layout": {
            "sections": [
                {"type": "header", "text": "Executive Summary"},
                {
                    "type": "metric-row",
                    "metric_ids": ["total_sales", "total_orders", "avg_revenue"],
                },
                {"type": "header", "text": "Sales Analysis"},
                {"type": "chart", "ref_id": "sales_pie"},
                {"type": "table", "ref_id": "sales_table"},
                {"type": "header", "text": "Revenue Trends"},
                {"type": "chart", "ref_id": "revenue_line"},
                {"type": "header", "text": "Customer Orders"},
                {"type": "chart", "ref_id": "orders_bar"},
                {"type": "table", "ref_id": "customer_table"},
                {"type": "header", "text": "Employee Performance"},
                {"type": "chart", "ref_id": "performance_donut"},
                {"type": "table", "ref_id": "employee_table"},
            ]
        },
        "r2": {
            "bucket_prefix": "reports/test",
            "file_key": "multi-page-charts-tables.pdf",
        },
    }

    response = client.post("/generate-report", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Multi-Page Charts and Tables Report"
    assert (
        data["size_bytes"] > 20000
    )  # Should be substantial with 3 tables (120 rows) + 4 charts
