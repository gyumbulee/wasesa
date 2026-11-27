"""Load every demo fixture found in /fixtures. Safe to run repeatedly."""
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Load demonstration data (clearly flagged as sample) from the fixtures folder."

    def handle(self, *args, **options):
        # "members" first: other fixtures (e.g. levies) reference member records.
        names = sorted((p.stem for p in settings.FIXTURE_DIRS[0].glob("*.json")), key=lambda n: (n != "members", n))
        if not names:
            self.stdout.write(self.style.WARNING("No fixtures found."))
            return
        for name in names:
            call_command("loaddata", name, verbosity=0)
            self.stdout.write(f"Loaded {name}")
        self.stdout.write(self.style.SUCCESS("Demo data ready."))
