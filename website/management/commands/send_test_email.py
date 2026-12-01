from django.conf import settings
from django.core.mail import EmailMessage
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = (
        'Send a test email with the configured SMTP settings. Use this to '
        'verify the contact form email path without submitting the form.'
    )

    def handle(self, *args, **options):
        recipient = settings.CONTACT_RECIPIENT
        if not recipient:
            raise CommandError(
                'CONTACT_RECIPIENT (or EMAIL_HOST_USER) is not set. '
                'Copy .env.example to .env and fill in the SMTP credentials.'
            )

        self.stdout.write(f'transport: {getattr(settings, "EMAIL_TRANSPORT", "?")}')
        self.stdout.write(f'backend: {settings.EMAIL_BACKEND}')
        self.stdout.write(
            f'host:    {settings.EMAIL_HOST}:{settings.EMAIL_PORT} '
            f'(TLS={settings.EMAIL_USE_TLS}, SSL={settings.EMAIL_USE_SSL})'
        )
        self.stdout.write(f'from:    {settings.DEFAULT_FROM_EMAIL}')
        self.stdout.write(f'to:      {recipient}')

        # خطای SMTP رو میفرستیم بالا که تو ترمینال واضح باشه
        try:
            EmailMessage(
                subject='[CV] SMTP test message',
                body=(
                    'This is a test message sent by '
                    '`python manage.py send_test_email` from the my_cv project.\n'
                    'If you can read it, the contact form email path works.'
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[recipient],
            ).send(fail_silently=False)
        except Exception as exc:  # noqa: BLE001
            raise CommandError(f'Email could not be sent: {exc}') from exc

        self.stdout.write(self.style.SUCCESS('OK: test email sent.'))
