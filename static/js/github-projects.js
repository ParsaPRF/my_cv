/*
 * Dynamic GitHub projects for the CV site.
 *
 * Renders the public repositories of a GitHub user into #github-projects.
 * Data sources, in order of preference:
 *   1. a snapshot baked into the page at build time  (instant, works offline,
 *      keeps the portfolio meaningful if the API is rate-limited/blocked)
 *   2. the GitHub REST API, refreshed live             (always current)
 *   3. a localStorage cache (1 h TTL)                  (saves API quota)
 *
 * The section markup lives in templates/website/index.html.
 */
(function () {
  'use strict';

  var mount = document.getElementById('github-projects');
  if (!mount) return;

  var filtersEl = document.getElementById('project-filters');
  var apiUrl = mount.getAttribute('data-github-api');
  var exclude = (mount.getAttribute('data-exclude') || '')
    .split(',')
    .map(function (s) { return s.trim(); })
    .filter(Boolean);

  var isFa = (mount.getAttribute('data-lang') || 'en') === 'fa';

  var labels = {
    all: mount.getAttribute('data-label-all') || 'All',
    updated: mount.getAttribute('data-label-updated') || 'Updated',
    ago: mount.getAttribute('data-label-ago') || 'ago',
    fork: mount.getAttribute('data-label-fork') || 'fork',
    empty: mount.getAttribute('data-label-empty') || 'No projects to show.',
    error: mount.getAttribute('data-label-error') || 'Could not refresh from GitHub.',
    units: {
      y: mount.getAttribute('data-unit-y') || 'y',
      mo: mount.getAttribute('data-unit-mo') || 'mo',
      w: mount.getAttribute('data-unit-w') || 'w',
      d: mount.getAttribute('data-unit-d') || 'd',
      h: mount.getAttribute('data-unit-h') || 'h',
      m: mount.getAttribute('data-unit-m') || 'm',
      now: mount.getAttribute('data-unit-now') || 'now'
    }
  };

  var PERSIAN_DIGITS = '۰۱۲۳۴۵۶۷۸۹';

  function toDigits(value) {
    var text = String(value == null ? '' : value);
    if (!isFa) return text;
    return text.replace(/[0-9]/g, function (digit) {
      return PERSIAN_DIGITS.charAt(Number(digit));
    });
  }

  var CACHE_KEY = 'parsaprf-gh-projects-v1';
  var CACHE_TTL = 60 * 60 * 1000; // 1 hour

  var LANGUAGE_COLORS = {
    Python: '#3572a5',
    TypeScript: '#3178c6',
    JavaScript: '#e3b341',
    HTML: '#e34c26',
    CSS: '#8b5cf6',
    GDScript: '#355570',
    Shell: '#89e051',
    Go: '#00add8',
    'C++': '#f34b7d',
    Dockerfile: '#384d54',
    Java: '#b07219',
    Other: '#8b95a5'
  };

  // Display-only names for repositories whose raw name is noisy.
  var TITLE_OVERRIDES = {
    'This-is-a-calculator-built-in-Python-without-using-the-eval-function': 'Calculator Without eval',
    'Python-GUI-Weather-Application': 'GUI Weather App',
    'Software-Engineering-Obsidian-Vault': 'SW Engineering Vault',
    'engineering-issue-tracker': 'Engineering Issue Tracker',
    'knight-slime-platformer': 'Knight Slime Platformer',
    'yt-downloader': 'YouTube Downloader',
    'vpngate-linux': 'VPNGate for Linux',
    'my_cv': 'CV Website'
  };

  // Persian display names for the portfolio cards (repo names stay as they are
  // on GitHub, so the link/tooltip still points at the real repository).
  var TITLE_FA = {
    'This-is-a-calculator-built-in-Python-without-using-the-eval-function': 'ماشین‌حساب بدون eval',
    'Python-GUI-Weather-Application': 'اپلیکیشن گرافیکی آب‌وهوا',
    'Software-Engineering-Obsidian-Vault': 'والت مهندسی نرم‌افزار',
    'engineering-issue-tracker': 'سامانهٔ پیگیری مسائل مهندسی',
    'knight-slime-platformer': 'پلتفرمر شوالیه و اسلایم',
    'yt-downloader': 'دانلودر یوتیوب',
    'vpngate-linux': 'VPNGate برای لینوکس',
    'my_cv': 'وب‌سایت رزومه',
    'arion-studio': 'Arion Studio',
    'NEXUS': 'NEXUS',
    'OpenFrontIO': 'OpenFront.io',
    'travelo': 'Travelo',
    'Vira-online-shop': 'فروشگاه آنلاین ویرا',
    'project_manager': 'سامانهٔ مدیریت پروژه'
  };

  // GitHub stores a single (English) description per repository, so the Persian
  // page keeps its own copy of the blurbs.
  var DESC_FA = {
    'vpngate-linux': 'کلاینت دسکتاپ دوزبانه (انگلیسی/فارسی) برای رله‌های عمومی VPN Gate روی لینوکس — اتصال یک‌کلیکی با OpenVPN روی NetworkManager، تعویض لحظه‌ای سرور و بازگشت خودکار.',
    'ParsaPRF.github.io': 'رزومه و نمونه‌کار من — نسخهٔ ایستا که روی GitHub Pages منتشر می‌شود',
    'my_cv': 'این اولین وب‌سایت رزومهٔ خودساختهٔ من است.',
    'ParsaPRF': 'مخزن پروفایل گیت‌هاب — README معرفی و نمای کلی فعالیت‌های من.',
    'engineering-issue-tracker': 'سامانهٔ ثبت و پیگیری مسائل و تیکت‌های مهندسی: یک مونولیت ماژولار با Django REST Framework (PostgreSQL، Redis، Celery و MinIO) به‌همراه SPA ساخته‌شده با React و TypeScript. معماری Service/Selector، ۱۶ ADR و ۲۲۸ تست موفق شامل ماتریس جامع ماشین‌حالت گردش‌کار.',
    'Software-Engineering-Obsidian-Vault': 'یک والت کامل و آمادهٔ آزمون به زبان فارسی برای درس اصول و طراحی مهندسی نرم‌افزار در Obsidian — یادداشت‌های هم‌سو با کتاب مهندسی نرم‌افزار پرسمن (ویرایش نهم)، همراه با ۳۷ شکل، واژه‌نامهٔ فنی و جعبه‌ابزار آمادگی آزمون. با مجوز MIT.',
    'NEXUS': 'پلتفرم QA خصوصی و local-first: مدیریت پروکسی مجاز، صندوق‌های ایمیل آزمایشی یک‌بارمصرف با Mailpit و آزمون خودکار ثبت‌نام روی برنامه‌های تحت مالکیت یا لیست سفید.',
    'arion-studio': 'Arion Studio — رابط گرافیکی دسکتاپ با CustomTkinter که موتور ربات تلگرام Arion را به‌صورت محلی اجرا می‌کند: زیرنویس (Groq/Gemini)، دانلود از یوتیوب و ترجمهٔ زیرنویس SRT',
    'Vira-online-shop': 'یک فروشگاه اینترنتی مدرن ساخته‌شده با Django، HTML، CSS و JavaScript. دارای مدیریت محصولات، سبد خرید، احراز هویت کاربر و طراحی واکنش‌گرا.',
    'yt-downloader': 'دانلود انبوه ویدیوها، پلی‌لیست‌ها و زیرنویس‌های یوتیوب با yt-dlp. فهرست لینک خودپاک‌شونده، ادامهٔ دانلود، مدیریت کوکی و پشتیبانی از deno.',
    'knight-slime-platformer': 'یک بازی پلتفرمر پیکسلی دوبعدی کوچک ساخته‌شده با Godot 4.7: دویدن، پرش، فرار از اسلایم گشت‌زن، سواری روی سکوهای متحرک، جمع‌کردن سکه و زنده ماندن در مناطق مرگ. اولین پروژهٔ کامل بازی من، نوشته‌شده با GDScript.',
    'project_manager': 'یک سامانهٔ حرفه‌ای مدیریت پروژه ساخته‌شده با Django و Tailwind CSS',
    'travelo': 'وب‌سایت وبلاگ سفر ساخته‌شده با Django — بر پایهٔ قالب Travelo از Colorlib',
    'OpenFrontIO': 'بازی استراتژی هم‌زمان (RTS) آنلاین و مرورگری',
    'Python-GUI-Weather-Application': 'یک اپلیکیشن واقعی و کامل پایتون که اطلاعات آب‌وهوای گرافیکی شهرهای سراسر جهان را دریافت و نمایش می‌دهد. رابط کاربری تمیز با Tkinter و یکپارچه‌سازی چند کتابخانهٔ کلیدی پایتون',
    'This-is-a-calculator-built-in-Python-without-using-the-eval-function': 'هدف فقط پرهیز از eval به‌دلیل ناامن‌بودنش نیست — این پروژه یک چالش شخصی برای آزمودن و عمیق‌ترکردن درک من از پایتون است: پیاده‌سازی خودِ تجزیهٔ عبارت و منطق محاسبه به‌جای تکیه بر یک میانبر آماده.'
  };

  // Labels that are words rather than proper nouns.
  var LANG_LABELS_FA = { Other: 'سایر' };

  function langLabel(language) {
    return (isFa && LANG_LABELS_FA[language]) || language;
  }

  var WORD_CAPS = {
    cv: 'CV', gui: 'GUI', io: 'IO', api: 'API', ai: 'AI', ui: 'UI',
    cli: 'CLI', db: 'DB', ci: 'CI', os: 'OS', vpn: 'VPN', qa: 'QA'
  };

  var state = { repos: [], lang: 'all' };

  /* ---------- helpers ---------- */

  function esc(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch];
    });
  }

  function plainTitle(repo) {
    if (TITLE_OVERRIDES[repo.name]) return TITLE_OVERRIDES[repo.name];
    return repo.name
      .replace(/[-_]+/g, ' ')
      .trim()
      .split(/\s+/)
      .map(function (word) {
        var lower = word.toLowerCase();
        if (WORD_CAPS[lower]) return WORD_CAPS[lower];
        if (word === word.toUpperCase() && word.length > 1) return word; // keep NEXUS
        return word.charAt(0).toUpperCase() + word.slice(1);
      })
      .join(' ');
  }

  function prettyTitle(repo) {
    return (isFa && TITLE_FA[repo.name]) || plainTitle(repo);
  }

  function timeAgo(iso) {
    var then = iso ? new Date(iso).getTime() : 0;
    if (!then) return '';
    var seconds = Math.max(0, (Date.now() - then) / 1000);
    var units = [
      [31536000, 'y'], [2592000, 'mo'], [604800, 'w'],
      [86400, 'd'], [3600, 'h'], [60, 'm']
    ];
    for (var i = 0; i < units.length; i += 1) {
      var amount = Math.floor(seconds / units[i][0]);
      if (amount >= 1) {
        var unit = labels.units[units[i][1]] || units[i][1];
        // Persian reads "۲ ساعت پیش"; English keeps the compact "2h ago".
        return isFa ? toDigits(amount) + ' ' + unit : amount + units[i][1];
      }
    }
    return isFa ? labels.units.now : '0m';
  }

  function normalize(list) {
    return (Array.isArray(list) ? list : [])
      .filter(function (repo) {
        return repo && repo.name && !repo.archived && exclude.indexOf(repo.name) === -1;
      })
      .map(function (repo) {
        return {
          name: repo.name,
          fullName: repo.full_name || 'ParsaPRF/' + repo.name,
          url: repo.html_url || 'https://github.com/ParsaPRF/' + repo.name,
          description: (isFa && DESC_FA[repo.name]) || (repo.description || '').trim(),
          language: repo.language || 'Other',
          topics: Array.isArray(repo.topics) ? repo.topics : [],
          stars: repo.stargazers_count || 0,
          forks: repo.forks_count || 0,
          isFork: !!repo.fork,
          pushedAt: repo.pushed_at || repo.updated_at || '',
          homepage: repo.homepage || ''
        };
      })
      .sort(function (a, b) {
        return new Date(b.pushedAt) - new Date(a.pushedAt);
      });
  }

  /* ---------- rendering ---------- */

  function hexToRgba(hex, alpha) {
    var value = String(hex).replace('#', '');
    if (value.length === 3) {
      value = value[0] + value[0] + value[1] + value[1] + value[2] + value[2];
    }
    var number = parseInt(value, 16);
    if (isNaN(number)) return 'rgba(108, 92, 231, ' + alpha + ')';
    return 'rgba(' + (number >> 16 & 255) + ', ' + (number >> 8 & 255) + ', ' + (number & 255) + ', ' + alpha + ')';
  }

  function cardHTML(repo) {
    var title = prettyTitle(repo);
    var color = LANGUAGE_COLORS[repo.language] || LANGUAGE_COLORS.Other;
    // Covers keep a Latin monogram: a lone Persian letter (e.g. «و») reads like a digit.
    var initial = (plainTitle(repo) || title || repo.name).charAt(0).toUpperCase();
    var links =
      '<a href="' + esc(repo.url) + '" target="_blank" rel="noopener" title="GitHub">' +
        '<i class="fa fa-github"></i></a>';
    if (repo.homepage) {
      links += '<a href="' + esc(repo.homepage) + '" target="_blank" rel="noopener" title="Live">' +
        '<i class="fa fa-external-link"></i></a>';
    }

    var meta = [];
    if (repo.stars) {
      meta.push('<span><i class="fa fa-star"></i>' + toDigits(repo.stars) + '</span>');
    }
    if (repo.pushedAt) {
      var when = timeAgo(repo.pushedAt);
      meta.push('<span><i class="fa fa-clock-o"></i>' +
        (isFa
          ? esc(labels.updated) + ' ' + esc(when)
          : esc(labels.updated) + '&nbsp;<span dir="ltr">' + esc(when) + '</span>&nbsp;' + esc(labels.ago)) +
        '</span>');
    }

    var tags = repo.topics.slice(0, 4).map(function (topic) {
      return '<span class="project-tag">' + esc(topic) + '</span>';
    }).join('');

    return '' +
      '<article class="col-lg-4 col-md-6 project-item" data-lang="' + esc(repo.language) + '">' +
        '<div class="project-card">' +
          '<div class="project-img-wrap project-cover" style="--cover-color:' + esc(color) + ';' +
            '--cover-glow:' + hexToRgba(color, 0.42) + ';">' +
            '<span class="project-monogram">' + esc(initial) + '</span>' +
            '<span class="project-lang"><i class="lang-dot" style="background:' + color + '"></i>' +
              esc(langLabel(repo.language)) + '</span>' +
            '<div class="project-overlay">' + links + '</div>' +
          '</div>' +
          '<div class="project-info">' +
            '<h4 dir="auto" title="' + esc(repo.fullName) + '">' +
              '<span class="project-title">' + esc(title) + '</span>' +
              (repo.isFork ? '<span class="project-fork">' + esc(labels.fork) + '</span>' : '') +
            '</h4>' +
            (repo.description ? '<p dir="auto">' + esc(repo.description) + '</p>' : '') +
            (meta.length ? '<div class="project-meta" dir="auto">' + meta.join('') + '</div>' : '') +
            (tags ? '<div class="project-tags" dir="ltr">' + tags + '</div>' : '') +
          '</div>' +
        '</div>' +
      '</article>';
  }

  function visibleRepos() {
    return state.repos.filter(function (repo) {
      return state.lang === 'all' || repo.language === state.lang;
    });
  }

  function render() {
    var repos = visibleRepos();
    mount.innerHTML = repos.length
      ? repos.map(cardHTML).join('')
      : '<div class="col-12"><p class="projects-note">' + esc(labels.empty) + '</p></div>';
    updateStats();
  }

  function renderFilters() {
    if (!filtersEl) return;
    var counts = {};
    state.repos.forEach(function (repo) {
      counts[repo.language] = (counts[repo.language] || 0) + 1;
    });
    var languages = Object.keys(counts).sort(function (a, b) {
      return counts[b] - counts[a] || a.localeCompare(b);
    });

    var html = '<button type="button" class="filter-btn' +
      (state.lang === 'all' ? ' active' : '') + '" data-lang="all">' +
      esc(labels.all) + '<span class="filter-count">' + toDigits(state.repos.length) + '</span></button>';
    languages.forEach(function (language) {
      html += '<button type="button" class="filter-btn' +
        (state.lang === language ? ' active' : '') + '" data-lang="' + esc(language) + '">' +
        esc(langLabel(language)) + '<span class="filter-count">' + toDigits(counts[language]) + '</span></button>';
    });
    filtersEl.innerHTML = html;

    var buttons = filtersEl.querySelectorAll('.filter-btn');
    for (var i = 0; i < buttons.length; i += 1) {
      buttons[i].addEventListener('click', function () {
        state.lang = this.getAttribute('data-lang');
        renderFilters();
        render();
      });
    }
  }

  function updateStats() {
    var stat = document.querySelector('[data-stat="projects"]');
    if (!stat || !state.repos.length) return;
    stat.textContent = toDigits(state.repos.length) + '+';
    stat.setAttribute('data-count', state.repos.length);
  }

  /* ---------- data sources ---------- */

  function readSnapshot() {
    var el = document.getElementById('gh-repos-data');
    if (!el) return [];
    try {
      var parsed = JSON.parse(el.textContent || '[]');
      return Array.isArray(parsed) ? parsed : [];
    } catch (error) {
      return [];
    }
  }

  function readCache() {
    try {
      var raw = window.localStorage.getItem(CACHE_KEY);
      if (!raw) return null;
      var parsed = JSON.parse(raw);
      if (!parsed || !Array.isArray(parsed.repos)) return null;
      return parsed;
    } catch (error) {
      return null;
    }
  }

  function writeCache(repos) {
    try {
      window.localStorage.setItem(CACHE_KEY, JSON.stringify({ savedAt: Date.now(), repos: repos }));
    } catch (error) { /* storage disabled — ignore */ }
  }

  function applyRepos(repos) {
    var normalized = normalize(repos);
    if (!normalized.length) return;
    state.repos = normalized;
    if (state.lang !== 'all' && !normalized.some(function (r) { return r.language === state.lang; })) {
      state.lang = 'all';
    }
    renderFilters();
    render();
  }

  function showError() {
    if (state.repos.length) return;
    mount.innerHTML = '<div class="col-12"><p class="projects-note">' + esc(labels.error) +
      ' <a href="https://github.com/ParsaPRF?tab=repositories" target="_blank" rel="noopener">github.com/ParsaPRF</a></p></div>';
  }

  function boot() {
    var snapshot = normalize(readSnapshot());
    if (snapshot.length) {
      state.repos = snapshot;
      renderFilters();
      render();
    }

    var cached = readCache();
    if (cached && Date.now() - cached.savedAt < CACHE_TTL) {
      applyRepos(cached.repos);
      return;
    }
    if (!apiUrl) return;

    fetch(apiUrl, { headers: { Accept: 'application/vnd.github+json' }, cache: 'no-store' })
      .then(function (response) {
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
      })
      .then(function (data) {
        if (!Array.isArray(data)) throw new Error('unexpected payload');
        writeCache(data);
        applyRepos(data);
      })
      .catch(showError);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();