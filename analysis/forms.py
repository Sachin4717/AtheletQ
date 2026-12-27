from django import forms
from django.conf import settings

from .services import SPORTS


def choices(*values):
    return [(v, v.title()) for v in values]


class ProfileForm(forms.Form):
    sport = forms.ChoiceField(choices=[(s, s) for s in SPORTS])
    age = forms.IntegerField(min_value=10, max_value=100, initial=25)
    gender = forms.ChoiceField(choices=choices("male", "female", "other"))
    height = forms.IntegerField(min_value=100, max_value=250, initial=170, label="Height (cm)")
    weight = forms.IntegerField(min_value=30, max_value=200, initial=70, label="Weight (kg)")
    stamina = forms.ChoiceField(choices=choices("low", "medium", "high"), initial="medium", label="Stamina level")
    experience = forms.ChoiceField(choices=choices("beginner", "intermediate", "advanced"), initial="intermediate", label="Experience level")
    previous_injuries = forms.CharField(required=False, max_length=500, label="Previous injuries (if any)", widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if select else "form-control"


class VideoForm(forms.Form):
    video = forms.FileField()

    def clean_video(self):
        video = self.cleaned_data["video"]
        if not video.name.lower().endswith((".mp4", ".webm", ".mov", ".m4v", ".avi", ".mkv", ".ogv")):
            raise forms.ValidationError("Please choose a video file (MP4, WebM or MOV).")
        if video.size > settings.MAX_VIDEO_MB * 1024 * 1024:
            raise forms.ValidationError(f"Video must be under {settings.MAX_VIDEO_MB} MB.")
        return video
