import io
import base64
import logging
from typing import Dict, Any, List
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML
from pathlib import Path

from ..models import (
    GenerateReportRequest,
    TableDefinition,
    ChartDefinition,
    MetricDefinition,
)

logger = logging.getLogger(__name__)


def build_tables_from_request(req: GenerateReportRequest) -> Dict[str, Dict[str, Any]]:
    """Build table data structures indexed by table ID"""
    tables = {}
    for table in req.tables:
        df = pd.DataFrame(table.rows)
        tables[table.id] = {
            "title": table.title,
            "columns": table.columns,
            "rows": table.rows,
            "df": df,
        }
    return tables


def build_charts_from_request(req: GenerateReportRequest) -> Dict[str, Dict[str, Any]]:
    """Build charts and return metadata with base64 image URIs"""
    charts = {}
    for chart in req.charts:
        img_uri = _render_chart_to_base64(chart)
        charts[chart.id] = {"title": chart.title, "image_uri": img_uri}
    return charts


def _render_chart_to_base64(chart: ChartDefinition) -> str:
    """Render a chart using matplotlib and return base64 data URI"""
    df = pd.DataFrame(chart.data)

    fig, ax = plt.subplots(figsize=(8, 6))

    if chart.chart_type in ["pie", "donut"]:
        labels = df[chart.mapping.label]
        values = df[chart.mapping.value]

        wedgeprops = {"width": 0.4} if chart.chart_type == "donut" else {}
        ax.pie(
            values,
            labels=labels,
            autopct="%1.1f%%",
            startangle=90,
            wedgeprops=wedgeprops,
        )
        ax.axis("equal")

    elif chart.chart_type == "bar":
        x_data = df[chart.mapping.x]
        for y_col in chart.mapping.y:
            ax.bar(x_data, df[y_col], label=y_col)
        ax.set_xlabel(chart.mapping.x)
        ax.set_ylabel("Value")
        ax.legend()

    elif chart.chart_type == "line":
        x_data = df[chart.mapping.x]
        for y_col in chart.mapping.y:
            ax.plot(x_data, df[y_col], marker="o", label=y_col)
        ax.set_xlabel(chart.mapping.x)
        ax.set_ylabel("Value")
        ax.legend()

    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=100, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)

    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    return f"data:image/png;base64,{img_base64}"


def build_metrics_from_request(
    req: GenerateReportRequest,
) -> Dict[str, MetricDefinition]:
    """Build metrics indexed by metric ID"""
    return {metric.id: metric for metric in req.metrics}


def render_report_html(context: Dict[str, Any]) -> str:
    """Render HTML from Jinja2 template"""
    templates_dir = Path(__file__).parent.parent / "templates"
    static_dir = Path(__file__).parent.parent / "static"

    # Convert logo to base64 if it exists
    logo_path = static_dir / "logo.png"
    logo_base64 = None
    if logo_path.exists():
        with open(logo_path, "rb") as f:
            logo_base64 = base64.b64encode(f.read()).decode("utf-8")
            logo_base64 = f"data:image/png;base64,{logo_base64}"

    context["logo_base64"] = logo_base64

    env = Environment(
        loader=FileSystemLoader(templates_dir),
        autoescape=select_autoescape(["html", "xml"]),
    )

    template_path = f"{context['template_path']}.html"
    template = env.get_template(template_path)
    return template.render(**context)


def html_to_pdf_bytes(html: str, save_path: str = None) -> bytes:
    """Convert HTML string to PDF bytes using WeasyPrint"""
    pdf_io = io.BytesIO()
    HTML(string=html).write_pdf(pdf_io)
    pdf_io.seek(0)
    pdf_bytes = pdf_io.read()

    # Save locally if path provided
    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, "wb") as f:
            f.write(pdf_bytes)
        logger.info(f"Saved PDF locally to: {save_path}")

    return pdf_bytes
