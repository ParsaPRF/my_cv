#!/usr/bin/env python3
"""Build the static GitHub Pages copy of the CV into ./_site/.

Needs the repo's own db.sqlite3, so run it from my_cv:
    python export_static.py
"""

import json
import os
import re
import shutil
import sys
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "_site"
SITE = "https://parsaprf.github.io"
GITHUB_USER = "ParsaPRF"
EMAIL = "parsatf98@gmail.com"

SNAPSHOT_FIELDS = (
    "name", "full_name", "description", "language", "topics",
    "stargazers_count", "forks_count", "pushed_at", "updated_at",
    "html_url", "homepage", "fork", "archived",
)


# این اسکریپت با دیتای خود پروژه رندر میگیره
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
os.environ["DJANGO_SETTINGS_MODULE"] = "my_cv.settings"
os.environ["DJANGO_DEBUG"] = "True"  # static urls stay unhashed
os.environ["DJANGO_ALLOWED_HOSTS"] = "*"

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402


def fetch_repos():
    # public repos of GITHUB_USER, goes into the page as a snapshot
    url = (
        f"https://api.github.com/users/{GITHUB_USER}/repos"
        "?per_page=100&sort=pushed&type=owner"
    )
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{GITHUB_USER}-cv-static-export",
        },
    )
    # dont let the build go through a git proxy
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=45) as response:
            data = json.load(response)
    except Exception as error:  # noqa: BLE001
        print(f"  ! could not fetch repos ({error}); snapshot will be empty")
        return []
    if not isinstance(data, list):
        return []
    trimmed = [{key: repo.get(key) for key in SNAPSHOT_FIELDS} for repo in data]
    print(f"  snapshot: {len(trimmed)} public repos")
    return trimmed


def render(lang):
    client = Client()
    client.cookies["lang"] = lang
    response = client.get("/")
    if response.status_code != 200:
        raise SystemExit(f"render / failed for lang={lang}: {response.status_code}")
    return response.content.decode("utf-8")


MAILTO_JS = """
<script>
/* Static-site contact form: open the visitor's mail client instead of POSTing. */
(function () {
  var form = document.getElementById('contactForm');
  if (!form) return;
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var name = form.querySelector('[name=name]').value;
    var email = form.querySelector('[name=email]').value;
    var subject = form.querySelector('[name=subject]').value;
    var message = form.querySelector('[name=message]').value;
    var body = 'Name: ' + name + '\\nEmail: ' + email + '\\n\\n' + message;
    window.location.href = 'mailto:__EMAIL__?subject=' + encodeURIComponent(subject) +
      '&body=' + encodeURIComponent(body);
    var msg = document.getElementById('msgSubmit');
    if (msg) {
      msg.textContent = 'Opening your email app\\u2026 If nothing happens, write to __EMAIL__';
      msg.classList.remove('hidden');
    }
  });
})();
</script>
"""


def snapshot_tag(repos):
    payload = json.dumps(repos, ensure_ascii=False, separators=(",", ":"))
    # keep </script> out of the json payload
    payload = payload.replace("</", "<\\/")
    return (
        '<script type="application/json" id="gh-repos-data">'
        f"{payload}"
        "</script>\n"
    )


def transform(html, lang, repos):
    # server side urls become the static ones
    html = html.replace("/set-language/fa/", "/fa/")
    html = html.replace("/set-language/en/", "/")
    html = html.replace(
        'href="/download-cv/"',
        f'href="/cv-{lang}.pdf" target="_blank" rel="noopener"',
    )
    # no server on github pages, so the csrf field is pointless
    html = re.sub(r'\s*<input type="hidden" name="csrfmiddlewaretoken"[^>]*>', "", html)
    # contact form opens the mail client instead
    html = html.replace('action="/contact/"', f'action="mailto:{EMAIL}" enctype="text/plain"')
    # same for the js that posts the form
    html = re.sub(
        r'\s*<script src="/static/js/(?:form-validator|contact-form-script)\.min\.js"></script>',
        "",
        html,
    )
    # google analytics placeholder is dead weight here
    html = re.sub(
        r"\s*<!-- Google Analytics -->.*?gtag\('config'.*?</script>", "", html, flags=re.S
    )
    # absolute urls for social previews + canonical
    html = html.replace('content="/static/', f'content="{SITE}/static/')
    canonical = f"{SITE}/" if lang == "en" else f"{SITE}/fa/"
    head_extra = (
        f'    <link rel="canonical" href="{canonical}">\n'
        f'    <meta property="og:url" content="{canonical}">\n'
        f'    <meta property="og:site_name" content="Amir Parsa Fatholahi">\n'
        f'    <meta property="og:locale" content="{"fa_IR" if lang == "fa" else "en_US"}">\n'
    )
    html = html.replace("</head>", head_extra + "  </head>")
    # snapshot has to be in the page before the script that reads it
    script_tag = '<script src="/static/js/github-projects.js"></script>'
    if script_tag in html:
        html = html.replace(script_tag, snapshot_tag(repos) + script_tag)
    else:  # no script tag, just dump the data at the end
        html = html.replace("</body>", snapshot_tag(repos) + "</body>")
    html = html.replace("</body>", MAILTO_JS.replace("__EMAIL__", EMAIL) + "</body>")
    return html


PAGES_README = """# ParsaPRF.github.io

Static build of [ParsaPRF/my_cv](https://github.com/ParsaPRF/my_cv) for GitHub Pages.

- English: https://parsaprf.github.io/
- Persian: https://parsaprf.github.io/fa/
- `cv-en.pdf` / `cv-fa.pdf`: generated by the original Django `download_cv` view

The projects section is filled at runtime by `static/js/github-projects.js` from the
public GitHub API (`api.github.com/users/ParsaPRF/repos`), with a build-time snapshot
baked into the page as `#gh-repos-data` so it renders instantly and survives API
rate limits. The Django source stays in `my_cv`; this repository holds only the
exported HTML, CSS, JS, images and PDFs.

Rebuild: `python export_static.py` in `my_cv`, then publish `_site/` here.
"""


def main():
    print("fetching GitHub repositories for the baked snapshot ...")
    repos = fetch_repos()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # assets, verbatim
    shutil.copytree(ROOT / "static", OUT / "static")
    shutil.copytree(ROOT / "media", OUT / "media")

    # pages
    (OUT / "fa").mkdir()
    (OUT / "index.html").write_text(transform(render("en"), "en", repos), encoding="utf-8")
    (OUT / "fa" / "index.html").write_text(transform(render("fa"), "fa", repos), encoding="utf-8")

    # pdf ها از ویو واقعی جنگو ساخته میشن
    for lang in ("en", "fa"):
        client = Client()
        client.cookies["lang"] = lang
        response = client.get("/download-cv/")
        if response.status_code != 200:
            raise SystemExit(f"PDF render failed for {lang}: {response.status_code}")
        (OUT / f"cv-{lang}.pdf").write_bytes(response.content)
        print(f"  cv-{lang}.pdf: {len(response.content)} bytes")

    # github pages plumbing / seo
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8"
    )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{SITE}/</loc><priority>1.0</priority></url>\n"
        f"  <url><loc>{SITE}/fa/</loc><priority>0.9</priority></url>\n"
        "</urlset>\n",
        encoding="utf-8",
    )
    (OUT / "404.html").write_text(
        '<!doctype html><html><head><meta charset="utf-8">'
        '<meta http-equiv="refresh" content="2;url=/"><title>Page not found</title>'
        "</head><body style=\"font-family:system-ui;text-align:center;margin-top:20vh\">"
        "<h1>404</h1><p>Redirecting to the CV\u2026</p>"
        '<p><a href="/">Amir Parsa Fatholahi \u2014 CV</a></p></body></html>\n',
        encoding="utf-8",
    )
    (OUT / "README.md").write_text(PAGES_README, encoding="utf-8")

    total = sum(1 for path in OUT.rglob("*") if path.is_file())
    print(f"built {OUT} ({total} files)")


if __name__ == "__main__":
    main()
