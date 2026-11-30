"""HTTPS e-mail transports.

Some networks (Gmail SMTP is a common example) block outbound mail ports while
plain HTTPS still works. ``ResendEmailBackend`` plugs Resend's HTTPS API into
Django's normal e-mail API, so ``EmailMessage(...).send()`` keeps working — the
contact form does not need to know which transport is in use.
"""
import json
import urllib.error
import urllib.request

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class ResendEmailBackend(BaseEmailBackend):
    """Send mail through https://resend.com (``POST /emails``)."""

    endpoint = 'https://api.resend.com/emails'

    def send_messages(self, email_messages):
        if not email_messages:
            return 0
        if not getattr(settings, 'RESEND_API_KEY', ''):
            raise ValueError(
                'RESEND_API_KEY is not configured; set it in .env or the '
                'hosting platform environment.'
            )

        sent = 0
        for message in email_messages:
            self._send_one(message)
            sent += 1
        return sent

    def _send_one(self, message):
        payload = {
            'from': message.from_email or settings.DEFAULT_FROM_EMAIL,
            'to': list(message.to),
            'subject': message.subject or '',
            'text': message.body or '',
        }
        if message.reply_to:
            payload['reply_to'] = list(message.reply_to)
        if message.cc:
            payload['cc'] = list(message.cc)
        if message.bcc:
            payload['bcc'] = list(message.bcc)

        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode('utf-8'),
            method='POST',
            headers={
                'Authorization': f'Bearer {settings.RESEND_API_KEY}',
                'Content-Type': 'application/json',
                # Cloudflare in front of api.resend.com rejects the default
                # "Python-urllib/x.y" agent with HTTP 403 / error 1010.
                'User-Agent': 'my-cv-contact-form/1.0 (+https://parsaprf.github.io)',
            },
        )
        try:
            with urllib.request.urlopen(
                request, timeout=getattr(settings, 'EMAIL_TIMEOUT', 15)
            ) as response:
                if response.status >= 300:
                    raise RuntimeError(
                        f'Resend API returned HTTP {response.status}'
                    )
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode('utf-8', 'replace')[:300]
            raise RuntimeError(f'Resend API error {exc.code}: {detail}') from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f'Could not reach the Resend API: {exc.reason}'
            ) from exc