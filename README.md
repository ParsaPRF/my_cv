# Amir Parsa Fatholahi - CV Website

[![Live on GitHub Pages](https://img.shields.io/badge/live-parsaprf.github.io-36BCF7?style=flat-square&logo=githubpages&logoColor=white)](https://parsaprf.github.io/)
[![Persian version](https://img.shields.io/badge/فارسی-parsaprf.github.io%2Ffa%2F-8A2BE2?style=flat-square)](https://parsaprf.github.io/fa/)

**Live site:** <https://parsaprf.github.io/> (Persian: <https://parsaprf.github.io/fa/>) — a static export of this Django app published from [ParsaPRF/ParsaPRF.github.io](https://github.com/ParsaPRF/ParsaPRF.github.io).

A professional resume/CV website built with Django 5.2, featuring a modern design with dark mode support.

## Features

- **Database-Driven Content**: All content managed through Django admin panel
- **Dark Mode**: Toggle between light and dark themes with persistent preference
- **PDF Download**: Export resume as PDF document
- **Responsive Design**: Optimized for mobile, tablet, and desktop
- **SEO Optimized**: Meta tags, Open Graph, and Twitter Card support
- **Google Analytics**: Track visitor statistics
- **Smooth Scroll**: Enhanced navigation experience
- **Summernote Editor**: Rich text editing in admin panel

## Tech Stack

- **Backend**: Python, Django 5.2
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap
- **Database**: SQLite
- **Libraries**: Summernote, ReportLab, Pillow

## Installation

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

## Admin Panel

Access the admin panel at `/admin` to manage:
- Profile information
- Skills and categories
- Education history
- Work experience
- Projects with images
- Programming languages
- Language certificates
- Contact messages

## Contact form email (SMTP)

The contact form (`/contact/`) stores every submission in the `Contact` table
**and** emails it to `CONTACT_RECIPIENT`. Credentials are read from environment
variables or from a local `.env` file; without them the app falls back to
Django's console backend (messages are printed in the terminal instead of sent).

1. Copy the template and fill in the credentials:

   ```bash
   cp .env.example .env
   ```

   `.env` is git-ignored — never commit it.

2. Gmail requires an **App Password** (16 characters), not the account password:

   - Google Account → Security → turn on **2-Step Verification**
   - Then: Security → **App passwords** → app "Mail", device "Other" → copy the
     16-character password into `EMAIL_HOST_PASSWORD`
   - `EMAIL_HOST_USER` and `CONTACT_RECIPIENT` are the Gmail address itself
     (`parsatf98@gmail.com`)

   Any other provider works too: adjust `EMAIL_HOST`, `EMAIL_PORT`,
   `EMAIL_USE_TLS` / `EMAIL_USE_SSL` (e.g. Yahoo: `smtp.mail.yahoo.com:465`,
   `EMAIL_USE_SSL=True`).

3. Verify the SMTP path without using the form:

   ```bash
   python manage.py send_test_email
   ```

   It prints the transport/backend/host/recipient and sends a test message.

### If outbound SMTP is blocked (Resend HTTPS API)

Many Iranian ISPs (and some corporate networks) reset the TLS handshake to
`smtp.gmail.com:587`, so Gmail SMTP cannot be used from that machine even with a
valid app password. HTTPS still works, so the project also ships a Resend
backend selected automatically when `RESEND_API_KEY` is set:

1. Sign up at <https://resend.com> (free tier: 100 e-mails/day) and verify the
   destination mailbox.
2. Create an API key with **Sending access** and put it in `.env`:

   ```bash
   RESEND_API_KEY=re_xxxxxxxx_xxxxxxxxxxxxxxxx
   RESEND_FROM=CV Contact <onboarding@resend.dev>
   ```

   Without a verified custom domain, Resend only allows `onboarding@resend.dev`
   as the sender and your own verified address as the recipient — enough for a
   personal contact form.

3. `python manage.py send_test_email` — the transport line should read
   `transport: resend`.

`EMAIL_TRANSPORT` can force one of `resend`, `smtp`, `console` explicitly.

4. Submit the form from `/` or `/contact/`: the message is saved in the admin
   panel (Contact messages) and a copy is emailed with `Reply-To` set to the
   visitor's address, so you can reply directly.

When deployed (e.g. Render), set the same variables in the platform's
environment/dashboard instead of shipping a `.env` file.

> The **published GitHub Pages site is static**: it has no server, so the
> exported form uses a `mailto:` handler that opens the visitor's mail client.
> Only a running Django instance (local or hosted) can send the mail itself.

## Project Structure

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
