from django.core.management.base import BaseCommand

from analysis import pose


class Command(BaseCommand):
    help = "Re-measure static/videos/ref1-8.mp4 (run after replacing a clip)."

    def handle(self, *args, **options):
        pose.CACHE.unlink(missing_ok=True)
        pose.references.cache_clear()
        pose.references()
        self.stdout.write("Reference poses rebuilt.")
