from django.contrib import admin

from .models import Analysis


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ("__str__", "created_at", "fitness_potential", "risk_level")
    list_filter = ("risk_level",)
    exclude = ("pose_frames",)
