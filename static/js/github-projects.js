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

  var labels = {
    all: mount.getAttribute('data-label-all') || 'All',
    updated: mount.getAttribute('data-label-updated') || 'Updated',
    ago: mount.getAttribute('data-label-ago') || 'ago',
    fork: mount.getAttribute('data-label-fork') || 'fork',
    empty: mount.getAttribute('data-label-empty') || 'No projects to show.',
    error: mount.getAttribute('data-label-error') || 'Could not refresh from GitHub.'
  };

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

  function prettyTitle(repo) {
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
      if (amount >= 1) return amount + units[i][1];
    }
    return '0m';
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
          description: (repo.description || '').trim(),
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
    var initial = (title || repo.name).charAt(0).toUpperCase();
    var links =
      '<a href="' + esc(repo.url) + '" target="_blank" rel="noopener" title="GitHub">' +
        '<i class="fa fa-github"></i></a>';
    if (repo.homepage) {
      links += '<a href="' + esc(repo.homepage) + '" target="_blank" rel="noopener" title="Live">' +
        '<i class="fa fa-external-link"></i></a>';
    }

    var meta = [];
    if (repo.stars) {
      meta.push('<span><i class="fa fa-star"></i>' + repo.stars + '</span>');
    }
    if (repo.pushedAt) {
      meta.push('<span><i class="fa fa-clock-o"></i>' + esc(labels.updated) + '&nbsp;' +
        '<span dir="ltr">' + esc(timeAgo(repo.pushedAt)) + '</span>&nbsp;' + esc(labels.ago) + '</span>');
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
              esc(repo.language) + '</span>' +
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
      esc(labels.all) + '<span class="filter-count">' + state.repos.length + '</span></button>';
    languages.forEach(function (language) {
      html += '<button type="button" class="filter-btn' +
        (state.lang === language ? ' active' : '') + '" data-lang="' + esc(language) + '">' +
        esc(language) + '<span class="filter-count">' + counts[language] + '</span></button>';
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
    stat.textContent = state.repos.length + '+';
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