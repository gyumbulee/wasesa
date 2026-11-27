"""Create (or reset) a staff user for the portal with a random one-time password."""
import secrets

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create or reset a staff login for the demo portal. Prints a random password once."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="demo")

    def handle(self, *args, **opts):
        User = get_user_model()
        user, created = User.objects.get_or_create(username=opts["username"], defaults={"is_staff": True, "is_superuser": True})
        password = secrets.token_urlsafe(9)
        user.is_staff = True
        user.set_password(password)
        user.save()
        self.stdout.write(self.style.SUCCESS(f"{'Created' if created else 'Reset'} staff user."))
        self.stdout.write(f"Username: {user.username}\nPassword: {password}\n(Shown once. Run the command again to reset it.)")
