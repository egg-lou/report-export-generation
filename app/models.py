from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Literal


class TableColumn(BaseModel):
    id: str
    header: str
    field: str
    type: Literal["string", "number", "date"]
    format: Optional[str] = None


class TableDefinition(BaseModel):
    id: str
    title: str
    columns: List[TableColumn]
    rows: List[Dict[str, Any]]


class ChartMapping(BaseModel):
    label: Optional[str] = None
    value: Optional[str] = None
    x: Optional[str] = None
    y: Optional[List[str]] = None


class ChartDefinition(BaseModel):
    id: str
    title: str
    chart_type: Literal["bar", "line", "pie", "donut"]
    mapping: ChartMapping
    data: List[Dict[str, Any]]


class MetricDefinition(BaseModel):
    id: str
    label: str
    value: str
    unit: str = ""
    variant: Literal["success", "danger", "neutral", "warning"] = "neutral"


class LayoutSection(BaseModel):
    type: Literal["header", "chart", "table", "metric-row"]
    text: Optional[str] = None
    ref_id: Optional[str] = None
    metric_ids: Optional[List[str]] = None


class Layout(BaseModel):
    sections: List[LayoutSection]


class R2Config(BaseModel):
    bucket_prefix: str
    file_key: str


class ReportDetails(BaseModel):
    generated_date: str  # e.g., "January 2025" or "2025-01-15"
    generated_for: Optional[str] = None  # e.g., "John Doe" or "Agrisync Internal"
    generated_by: Optional[str] = None  # e.g., "Agrisync System"


class GenerateReportRequest(BaseModel):
    title: str
    report_period: Optional[str] = None
    details: Optional[ReportDetails] = None
    template_path: str = "agrisync/request_report"
    template_type: Literal["table", "chart", "mixed"] = "mixed"
    tables: List[TableDefinition] = []
    charts: List[ChartDefinition] = []
    metrics: List[MetricDefinition] = []
    layout: Layout
    r2: R2Config


class GenerateReportResponse(BaseModel):
    bucket: str
    key: str
    url: str
    title: str
    size_bytes: int


class ListObjectsRequest(BaseModel):
    bucket_prefix: str
    page_size: int = Field(default=50, ge=1, le=1000)
    continuation_token: Optional[str] = None


class ListedObject(BaseModel):
    key: str
    size: int
    last_modified: str


class ListObjectsResponse(BaseModel):
    prefix: str
    objects: List[ListedObject]
    next_token: Optional[str] = None
