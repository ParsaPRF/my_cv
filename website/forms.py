from django import forms

from website.models import Contact, Newsletter

# حداکثر طول پیام فرم تماس. کسی که پیام واقعی دارد بیشتر از این نمی‌نویسد و
# این سقف جلوی پر شدن دیتابیس با متن‌های چنده‌مگابایتی را می‌گیرد.
MAX_MESSAGE_LENGTH = 5000


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        # created_date را خود مدل پر می‌کند، پس داخل فرم نیست
        fields = ('name', 'email', 'subject', 'message')

    def clean_message(self):
        message = self.cleaned_data.get('message') or ''
        if len(message) > MAX_MESSAGE_LENGTH:
            raise forms.ValidationError(
                'پیام خیلی طولانی است (حداکثر ۵۰۰۰ کاراکتر) / '
                'Message is too long (max 5000 characters).'
            )
        return message


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = Newsletter
        fields = ('email',)

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        # یک ایمیل دوبار ذخیره نشود
        if Newsletter.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'این ایمیل قبلاً ثبت شده است / This email is already subscribed.'
            )
        return email