from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import logging

from .models import (
    GenerateReportRequest,
    GenerateReportResponse,
    ListObjectsRequest,
    ListObjectsResponse,
)
from .services import report_builder
from .services import storage

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Agrisync Report Generator",
    version="1.0.0",
    description="Production-grade PDF report generation microservice",
)


@app.get("/")
async def root():
    return {"message": "Agrisync Report Generator is running"}


@app.post("/generate-report", response_model=GenerateReportResponse)
async def generate_report(request: GenerateReportRequest):
    """
    Generate a PDF report from JSON payload and upload to R2
    """
    try:
        logger.info(f"Generating report: {request.title}")

        # Validate layout references
        table_ids = {t.id for t in request.tables}
        chart_ids = {c.id for c in request.charts}
        metric_ids = {m.id for m in request.metrics}

        for section in request.layout.sections:
            if section.type == "table" and section.ref_id not in table_ids:
                raise HTTPException(400, f"Unknown table ref_id: {section.ref_id}")
            if section.type == "chart" and section.ref_id not in chart_ids:
                raise HTTPException(400, f"Unknown chart ref_id: {section.ref_id}")
            if section.type == "metric-row":
                for mid in section.metric_ids or []:
                    if mid not in metric_ids:
                        raise HTTPException(400, f"Unknown metric id: {mid}")

        # Build components
        tables = report_builder.build_tables_from_request(request)
        charts = report_builder.build_charts_from_request(request)
        metrics = report_builder.build_metrics_from_request(request)

        # Prepare template context
        context = {
            "title": request.title,
            "report_period": request.report_period,
            "details": request.details,
            "template_path": request.template_path,
            "tables": tables,
            "charts": charts,
            "metrics": metrics,
            "layout": request.layout,
        }

        # Render HTML
        html = report_builder.render_report_html(context)

        # Convert to PDF and save locally
        local_path = f"output/{request.r2.file_key}"
        pdf_bytes = report_builder.html_to_pdf_bytes(html, save_path=local_path)

        # Upload to R2
        bucket, key, url, size_bytes = storage.upload_pdf(
            pdf_bytes, request.r2.bucket_prefix, request.r2.file_key
        )

        return GenerateReportResponse(
            bucket=bucket, key=key, url=url, title=request.title, size_bytes=size_bytes
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating report: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to generate report: {str(e)}")


@app.post("/list-objects", response_model=ListObjectsResponse)
async def list_objects(request: ListObjectsRequest):
    """
    List R2 objects with pagination
    """
    try:
        result = storage.list_objects(
            request.bucket_prefix, request.page_size, request.continuation_token
        )
        return ListObjectsResponse(**result)

    except Exception as e:
        logger.error(f"Error listing objects: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to list objects: {str(e)}")
