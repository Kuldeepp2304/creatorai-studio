from django.conf import settings
from django.db import models


class ResearchReport(models.Model):
    """Stores Trend Research and Competitor Research reports with clear data provenance."""

    REPORT_TYPES = [
        ("trend", "Trend Research"),
        ("competitor", "Competitor Research"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="research_reports",
    )
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES, db_index=True)
    title = models.CharField(max_length=255)
    query_params = models.JSONField(default=dict, blank=True)
    external_sources_data = models.JSONField(default=list, blank=True)
    ai_analysis_data = models.JSONField(default=dict, blank=True)
    data_provenance_note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"[{self.get_report_type_display()}] {self.title}"
