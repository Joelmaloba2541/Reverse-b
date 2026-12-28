from django.apps import AppConfig


class SponsorshipConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sponsorship'
    verbose_name = 'Reverse Browse (Safaricom Simulation)'

    def ready(self):
        # Only auto-create the local demo superuser when explicitly permitted.
        # On shared/pilot deployments set ALLOW_DEMO_ADMIN=false and create a
        # real admin via `manage.py createsuperuser` or DJANGO_SUPERUSER_* env.
        from django.conf import settings
        from django.db.models.signals import post_migrate

        if not getattr(settings, 'ALLOW_DEMO_ADMIN', False):
            return

        def create_default_admin(sender=None, **kwargs):
            from django.db import connection
            try:
                tables = connection.introspection.table_names()
            except Exception:
                return
            if 'auth_user' not in tables:
                return
            from django.contrib.auth import get_user_model

            User = get_user_model()
            user, _created = User.objects.get_or_create(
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

        post_migrate.connect(
            create_default_admin,
            dispatch_uid='sponsorship.create_default_admin',
        )
