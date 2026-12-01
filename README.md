# Amir Parsa Fatholahi - CV Website

Live site: <https://parsaprf.github.io/>
نسخه فارسی: <https://parsaprf.github.io/fa/>

This is my CV website. It's a Django 5.2 app: profile, skills, education, work experience,
projects, programming languages and language certificates all come from the database and are
edited from the Django admin, which uses Summernote for rich text. The frontend is plain
HTML/CSS/JS with Bootstrap, the database is SQLite, the PDF download is made with ReportLab
and Pillow, and the page also has dark mode (the choice is saved), a responsive layout, a
smooth scroll nav, SEO meta tags (Open Graph and Twitter Card) and Google Analytics.

The published GitHub Pages site is a static export of this same Django app, published from
[ParsaPRF/ParsaPRF.github.io](https://github.com/ParsaPRF/ParsaPRF.github.io).

## Running it locally

```bash
# Clone the repository
git clone https://github.com/ParsaPRF/my_cv.git
cd my_cv

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Populate database with sample data
python populate_db.py

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
```

من خودم روی ویندوز با همین venv اجراش میکنم؛ اگه لینوکس یا مک داری فقط خط source رو از کامنت در بیار.

## Admin panel

Go to `/admin` and log in with the superuser you just created. There you can manage the
profile info, skills and categories, education history, work experience, projects with
images, programming languages, language certificates and the contact messages.

## Contact form email

The form at `/contact/` stores every submission in the `Contact` table and also emails it to
`CONTACT_RECIPIENT`. Credentials are read from environment variables or from a local `.env`
file; without them the app falls back to Django's console backend, which prints the message
in the terminal instead of sending it.

Copy the example file and fill in your credentials:

```bash
cp .env.example .env
```

`.env` is git-ignored, so don't commit it.

Gmail needs an app password (16 characters), not the account password. In your Google
Account turn on 2-Step Verification, then go to Security > App passwords, pick app "Mail" and
device "Other", and put the 16 characters in `EMAIL_HOST_PASSWORD`. Both `EMAIL_HOST_USER`
and `CONTACT_RECIPIENT` are the Gmail address itself (`parsatf98@gmail.com`).

Any other provider works too: adjust `EMAIL_HOST`, `EMAIL_PORT` and
`EMAIL_USE_TLS` / `EMAIL_USE_SSL` (for example Yahoo: `smtp.mail.yahoo.com:465` with
`EMAIL_USE_SSL=True`).

You can test the SMTP path without using the form:

```bash
python manage.py send_test_email
```

It prints the transport/backend/host/recipient and sends a test message.

### If outbound SMTP is blocked (Resend)

Many Iranian ISPs (and some corporate networks) reset the TLS handshake to
`smtp.gmail.com:587`, so Gmail SMTP can't be used from that machine even with a valid app
password. HTTPS still works, so the project also ships a Resend backend, selected
automatically when `RESEND_API_KEY` is set.

Sign up at <https://resend.com> (free tier: 100 e-mails/day) and verify the destination
mailbox. Then create an API key with sending access and put it in `.env`:

```bash
RESEND_API_KEY=re_xxxxxxxx_xxxxxxxxxxxxxxxx
RESEND_FROM=CV Contact <onboarding@resend.dev>
```

Without a verified custom domain, Resend only allows `onboarding@resend.dev` as the sender
and your own verified address as the recipient, which is enough for a personal contact form.

Run `python manage.py send_test_email` and the transport line should read
`transport: resend`.

`EMAIL_TRANSPORT` can force one of `resend`, `smtp` or `console`.

Submit the form from `/` or `/contact/`: the message is saved in the admin panel (Contact
messages) and a copy is emailed with `Reply-To` set to the visitor's address, so you can
reply directly.

When deployed (for example on Render), set the same variables in the platform's
environment/dashboard instead of shipping a `.env` file.

### نکات امنیتی روی سرور

- `DJANGO_DEBUG=False` را فراموش نکن. اگر `DJANGO_SECRET_KEY` ست نشده باشد و DEBUG هم خاموش
  باشد، برنامه بالا نمی‌آید (عمداً، که با کلید ناامن بالا نیاید).
- `DJANGO_ALLOWED_HOSTS` را با کاما پر کن. روی Render لازم نیست، چون
  `RENDER_EXTERNAL_HOSTNAME` را خودش ست می‌کند.
- اگر دامنهٔ https جدا داری و خطای CSRF گرفتی، `DJANGO_CSRF_TRUSTED_ORIGINS` را ست کن.
- `db.sqlite3` داخل گیت است چون محتوای رزومه از آن ساخته می‌شود، ولی پیام‌های فرم تماس و
  ایمیل‌های خبرنامه هم همان‌جا ذخیره می‌شوند. قبل از کامیت کردن:

```bash
python manage.py purge_submissions --yes
```

The published GitHub Pages site is static, so there is no server there and the exported form
uses a `mailto:` handler that opens the visitor's mail client. Only a running Django instance
(local or hosted) can send the mail itself. برای آپدیت سایت هم خروجی استاتیک رو توی ریپوی
ParsaPRF.github.io میذارم و پوش میکنم، بقیهاش کار خود GitHub Pages است.

## Project structure

```
my_cv/
├── my_cv/              # Project settings
├── website/            # Main application
│   ├── models.py       # Database models
│   ├── views.py        # View functions
│   ├── admin.py        # Admin configuration
│   └── urls.py         # URL routing
├── templates/          # HTML templates
├── static/             # CSS, JS, images
├── media/              # Uploaded files
└── manage.py           # Django management
```

## Author

**Amir Parsa Fatholahi**
- GitHub: [ParsaPRF](https://github.com/ParsaPRF)
- LinkedIn: [amir-parsa-fatholahi](https://www.linkedin.com/in/amir-parsa-fatholahi/)
- Email: parsatf98@gmail.com

## License

This project is open source and available under the MIT License.
