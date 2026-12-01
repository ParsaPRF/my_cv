from django.core.management.base import BaseCommand

from website.models import Contact, Newsletter


class Command(BaseCommand):
    help = (
        'پیام‌های فرم تماس و ایمیل‌های خبرنامه را پاک می‌کند. '
        'قبل از کامیت کردن db.sqlite3 این را بزن تا اطلاعات بازدیدکننده‌ها '
        'داخل گیت نرود.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--yes', action='store_true',
            help='بدون پرسیدن، مستقیم پاک کن',
        )

    def handle(self, *args, **options):
        contacts = Contact.objects.count()
        emails = Newsletter.objects.count()

        if contacts == 0 and emails == 0:
            self.stdout.write('چیزی برای پاک کردن نبود.')
            return

        if not options['yes']:
            self.stdout.write(
                f'{contacts} پیام و {emails} ایمیل خبرنامه هست. '
                'اگر مطمئنی --yes را هم بزن.'
            )
            return

        Contact.objects.all().delete()
        Newsletter.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f'{contacts + emails} رکورد پاک شد.'))