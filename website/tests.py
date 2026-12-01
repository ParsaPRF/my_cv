from django.core import mail
from django.test import TestCase

from website.models import Contact, Newsletter, Profile


class ContactFormTests(TestCase):
    def test_message_gets_saved_and_mailed(self):
        response = self.client.post('/contact/', {
            'name': 'Test User',
            'email': 'test@example.com',
            'subject': 'Hi',
            'message': 'سلام، این یک پیام تست است.',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Contact.objects.count(), 1)
        # در تست‌ها Django خودش ایمیل‌ها را در outbox نگه می‌دارد
        self.assertEqual(len(mail.outbox), 1)

    def test_long_message_is_rejected(self):
        response = self.client.post('/contact/', {
            'name': 'Spammer',
            'email': 'spam@example.com',
            'subject': 'long',
            'message': 'x' * 5001,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Contact.objects.count(), 0)

    def test_post_limit_per_session(self):
        data = {
            'name': 'Test User',
            'email': 'test@example.com',
            'subject': 'Hi',
            'message': 'hello',
        }
        for _ in range(3):
            self.client.post('/contact/', data)
        response = self.client.post('/contact/', data)
        self.assertEqual(response.status_code, 429)
        self.assertEqual(Contact.objects.count(), 3)


class NewsletterTests(TestCase):
    def test_duplicate_email_is_not_saved_twice(self):
        self.client.post('/newsletter/', {'email': 'me@example.com'})
        self.client.post('/newsletter/', {'email': 'ME@example.com'})
        self.assertEqual(Newsletter.objects.count(), 1)


class PagesTests(TestCase):
    def setUp(self):
        Profile.objects.create(
            name='Amir Parsa Fatholahi',
            title='Web Developer',
            bio='test bio',
            age=21,
            location='Tehran',
            email='parsatf98@gmail.com',
            phone='09192136163',
        )

    def test_home_page_works(self):
        self.assertEqual(self.client.get('/').status_code, 200)

    def test_persian_page_loads(self):
        self.client.cookies['lang'] = 'fa'
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_cv_pdf_downloads(self):
        response = self.client.get('/download-cv/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF'))