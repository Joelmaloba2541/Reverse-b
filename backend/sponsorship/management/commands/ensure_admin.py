"""Create/ensure an admin account for local demo or Render deployment."""

import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Ensure an admin superuser using env vars (pilot) or admin/admin (local demo).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force', action='store_true',
            help='Create the local demo admin even when ALLOW_DEMO_ADMIN=false.',
        )

    def handle(self, *args, **options):
        username = os.environ.get('DJANGO_SUPERUSER_USERNAME', '').strip()
        email = os.environ.get('DJANGO_SUPERUSER_EMAIL', '').strip()
        password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', '').strip()

        if username and password:
            user, created = get_user_model().objects.get_or_create(
                username=username,
                defaults={
                    'email': email or f'{username}@reverse-browse.local',
                    'is_staff': True,
                    'is_superuser': True,
                },
            )
            user.is_staff = True
            user.is_superuser = True
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.SUCCESS(
                f"{'Created' if created else 'Updated'} superuser '{username}' from environment."
            ))
            return

        if not (settings.ALLOW_DEMO_ADMIN or options['force']):
            self.stdout.write(
                'Skipped demo admin creation (ALLOW_DEMO_ADMIN=false). '
                'Set DJANGO_SUPERUSER_USERNAME and DJANGO_SUPERUSER_PASSWORD, '
                'or run: python manage.py createsuperuser'
            )
            return

        User = get_user_model()
        user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@safaricom-simulation.local',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        user.is_staff = True
        user.is_superuser = True
        if not user.email:
            user.email = 'admin@safaricom-simulation.local'
        user.set_password('admin')
        user.save()
        self.stdout.write(self.style.SUCCESS(
            "Created/ensured local demo superuser 'admin' with password 'admin' (demo only)."
        ))
