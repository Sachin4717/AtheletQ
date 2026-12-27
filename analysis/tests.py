import tempfile
from unittest.mock import patch

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings

from . import pose, services
from .models import Analysis

PROFILE = {"sport": "Cricket", "age": 25, "gender": "male", "height": 170, "weight": 70,
           "stamina": "medium", "experience": "intermediate", "previous_injuries": ""}
CLIP = (settings.BASE_DIR / "static" / "videos" / "ref2.mp4").read_bytes()


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class FlowTests(TestCase):
    def upload(self, data=CLIP, name="a.mp4", **changes):
        return self.client.post("/api/analyze/", {**PROFILE, **changes, "video": SimpleUploadedFile(name, data)})

    def test_real_analysis_matches_the_same_clip(self):
        url = self.upload().json()["url"]
        item = Analysis.objects.get()
        self.assertEqual(item.reference_number, 2)
        self.assertGreaterEqual(item.total_score, 95)
        self.assertContains(self.client.get(url), "Analysis Report")
        part = self.client.get(url + "video/", headers={"Range": "bytes=2-5"})
        self.assertEqual((part.status_code, b"".join(part.streaming_content)), (206, CLIP[2:6]))
        self.assertEqual(Client().get(url).status_code, 404)

    def test_every_sport_and_level_builds_a_plan(self):
        ratio = dict.fromkeys(services.MAX_SCORES, 0.5)
        for sport in services.SPORTS:
            for level in ("beginner", "intermediate", "advanced"):
                plan = services.training_plan({**PROFILE, "sport": sport, "experience": level}, ratio)
                self.assertTrue(plan["schedule"] and plan["diet"])

    def test_bad_input(self):
        self.assertEqual(self.upload(name="a.txt").status_code, 400)
        self.assertEqual(self.upload(data=b"").status_code, 400)
        self.assertEqual(self.upload(age=5).status_code, 400)
        self.assertEqual(self.upload(data=b"not a video").status_code, 422)
        self.assertFalse(Analysis.objects.exists())

    def test_hidden_body_part_is_explained(self):
        angles = dict.fromkeys(pose.JOINTS, [1, 2, 3])
        with patch.object(pose, "measure", return_value=({**angles, "hip": None}, [])):
            self.assertIn("hip", self.upload().json()["error"])
