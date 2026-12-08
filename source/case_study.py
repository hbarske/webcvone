"""Build the ProjetIngIA case pages and their localized portfolio links."""
import json
from html import escape
from pathlib import Path


DATA = json.loads(Path(__file__).with_name('case_study.json').read_text(encoding='utf-8'))
LOCALES = {'fr': ('', 'realisations', 'contact', 'Français'),
           'en': ('en/', 'work', 'contact', 'English'),
           'de': ('de/', 'projekte', 'kontakt', 'Deutsch')}
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Semi+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap">'


def home_heading(lang):
    return escape(DATA[lang]['home_heading'])


def home_lead(lang):
    return escape(DATA[lang]['home_lead'])


def project_card(lang, pre=''):
    d = DATA[lang]
    return f'''<article class="card big" id="projetingia-card">
  <p class="tag">Digitalizers · ProjetIngIA</p>
  <h3>{escape(d['title'])}</h3>
  <p>{escape(d['card'])}</p>
  <div class="tech"><span class="chip">Python</span> <span class="chip">XGBoost</span> <span class="chip">GitHub Actions</span></div>
  <div class="ctas"><a class="btn sec" href="{pre}{LOCALES[lang][0]}projetingia/index.html">{escape(d['open_case'])}</a></div>
</article>'''


def render_case(lang):
    d = DATA[lang]
    prefix, work, contact, _ = LOCALES[lang]
    root = '../' * (1 + bool(prefix))
    portfolio = '../index.html'
    local_contact = f'{portfolio}#{contact}'
    title, card, intro, note, back, cta = map(escape, (d[k] for k in (
        'title', 'card', 'intro', 'note', 'back', 'contact')))
    labels = list(map(escape, d['nav']))
    ids = ('overview', 'flow', 'contributions', 'evidence')
    nav = ''.join(f'<li><a href="#{anchor}">{label}</a></li>' for anchor, label in zip(ids, labels))
    langs = ''.join(f'<a href="{root}{folder}projetingia/index.html" hreflang="{code}" lang="{code}"'
                    f' aria-label="{name}"' + (' aria-current="page"' if code == lang else '')
                    + f'>{code.upper()}</a>' for code, (folder, _, _, name) in LOCALES.items())
    langs = f'<div class="lsw" role="group" aria-label="{escape(d["language"])}">{langs}</div>'
    stats = ''.join(f'<div class="stat"><b>{number}</b><span>{escape(text)}</span></div>'
                    for number, text in zip(('305 / 305', '386 / 390', '580'), d['stats']))
    stages = ''.join(f'''<li class="mstep">
      <div class="n" aria-hidden="true"><i></i></div>
      <h3>{escape(label)}</h3><p>{escape(summary)}</p>
      <details><summary>{escape(d['my_role'])}</summary><p>{escape(role)}</p></details>
    </li>''' for label, summary, role in d['stages'])
    families = []
    for name, contribution, jobs in d['families']:
        examples = ''.join(f'<div><dt>{escape(job)}</dt><dd>{escape(example)}</dd></div>' for job, example in jobs)
        families.append(f'''<article class="card">
          <h3>{escape(name)}</h3><p>{escape(contribution)}</p>
          <details><summary>{escape(d['cv_examples'])}</summary><dl>{examples}</dl></details>
        </article>''')
    proof_title, proof_story, proof_action, proof_context = map(escape, d['proof'])
    ui = json.dumps(dict(zip(('open', 'close'), d['menu'])), ensure_ascii=False)
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>ProjetIngIA · {title} · Harald Barske</title>
  <meta name="description" content="{card}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="ProjetIngIA · {title}">
  <meta property="og:description" content="{card}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  {FONTS}
  <link rel="stylesheet" href="{root}styles.css">
  <link rel="stylesheet" href="{root}projetingia.css">
</head>
<body class="case-study">
  <a class="skip" href="#contenu">{escape(d['skip'])}</a>
  <header class="top">
    <a class="id" href="{portfolio}#projetingia-card">Harald Barske</a>
    {langs}
    <a class="btn pri" href="{local_contact}">{cta}</a>
    <button class="menu" id="menuBtn" aria-expanded="false" aria-controls="rail" aria-label="{escape(d['menu'][0])}">
      <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 6h14M3 10h14M3 14h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    </button>
  </header>
  <nav class="rail" id="rail" aria-label="{escape(d['navigation'])}">
    <a class="id" href="{portfolio}#projetingia-card">Harald Barske<small>Digitalizers · ProjetIngIA</small></a>
    {langs}<ol>{nav}</ol>
    <a class="btn sec" href="{portfolio}#{work}">{back}</a>
  </nav>
  <main id="contenu" tabindex="-1">
    <section class="band hero" id="overview" aria-labelledby="case-title">
      <div class="wrap">
        <p class="kicker">Digitalizers · ProjetIngIA</p>
        <h1 id="case-title">{title}</h1>
        <p class="lead">{intro}</p>
        <div class="ctas"><a class="btn pri" href="#flow">{labels[1]}</a>
          <a class="btn sec" href="#contributions">{labels[2]}</a></div>
        <div class="stats case-stats">{stats}</div>
        <p class="more">{note}</p>
      </div>
    </section>
    <section class="band panel" id="flow" aria-labelledby="flow-title">
      <div class="wrap">
        <h2 id="flow-title">{labels[1]}</h2>
        <ol class="method case-flow">{stages}</ol>
      </div>
    </section>
    <section class="band" id="contributions" aria-labelledby="contributions-title">
      <div class="wrap">
        <h2 id="contributions-title">{labels[2]}</h2>
        <div class="projects">{''.join(families)}</div>
        <div class="certs" aria-label="{escape(d['tech'])}"><span class="chip">Python</span>
          <span class="chip">pandas</span><span class="chip">scikit-learn</span><span class="chip">XGBoost</span>
          <span class="chip">GitHub Actions · Windows / Ubuntu</span></div>
      </div>
    </section>
    <section class="band deep" id="evidence" aria-labelledby="evidence-title">
      <div class="wrap">
        <p class="kicker">{labels[3]}</p>
        <h2 id="evidence-title">{proof_title}</h2>
        <p class="lead">{proof_story}</p>
        <p class="lead">{proof_action}</p>
        <p class="lead">{proof_context}</p>
        <div class="ctas"><a class="btn pri" href="{local_contact}">{cta}</a>
          <a class="btn sec" href="{portfolio}#projetingia-card">{back}</a></div>
      </div>
    </section>
  </main>
  <footer><span>© Harald Barske · Genève</span>{langs}<a href="#overview">{escape(d['top'])} ↑</a></footer>
  <script id="pd" type="application/json">{ui}</script>
  <script src="{root}script.js" defer></script>
</body>
</html>
'''


def write_case_pages(output):
    for lang, (folder, *_) in LOCALES.items():
        target = output / folder / 'projetingia' / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_case(lang), encoding='utf-8')
