import uuid

from django.db import models


class Analysis(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_key = models.CharField(max_length=40, db_index=True)
    video = models.FileField(upload_to="uploads/")
    profile = models.JSONField()
    total_score = models.PositiveSmallIntegerField()
    fitness_potential = models.PositiveSmallIntegerField()
    joint_scores = models.JSONField()
    feedback = models.JSONField()
    errors = models.JSONField()
    risk_level = models.CharField(max_length=6)
    risk_details = models.TextField()
    risks = models.JSONField()
    plan = models.JSONField()
    reference_number = models.PositiveSmallIntegerField()
    pose_frames = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name_plural = "analyses"

    def __str__(self):
        return f"{self.profile.get('sport')}: {self.total_score}/100"
