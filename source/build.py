# -*- coding: utf-8 -*-
"""Génère dist/index.html (FR), dist/en/index.html, dist/de/index.html depuis content.py."""
import json, os, re, shutil
from content import L, CERT_CHIPS
from pathlib import Path
from case_study import home_heading, home_lead, project_card, write_case_pages

SITE_URL = ""  # ex. "https://harald-barske.ch" : active canonical + hreflang absolus
CV_FR = "cv/Harald-Barske-CV-FR.pdf"
CV_EN = "cv/Harald-Barske-CV-EN.pdf"
PHOTO = open("photo.b64").read().strip()
src = open("site.src.html", encoding="utf-8").read()
CSS = src.split("<style>", 1)[1].split("</style>", 1)[0]
CSS = CSS.replace("transform:translateY(14px);transition:opacity .6s ease,transform .6s ease",
                  "transform:translateY(26px);transition:opacity .7s ease,transform .7s cubic-bezier(.2,.7,.2,1)")
CSS += """
.lsw{display:flex;gap:4px;margin:18px 0 0;padding:3px;border:1px solid var(--line);border-radius:999px;width:max-content}
.lsw a{min-width:44px;min-height:34px;display:grid;place-items:center;border-radius:999px;font-size:14px;font-weight:600;color:var(--mute);text-decoration:none}
.lsw a:hover{color:var(--ink)}.lsw a[aria-current=page]{background:var(--ink);color:var(--bg)}
.top .lsw{margin:0;display:none}
@media (min-width:520px) and (max-width:999px){.top .lsw{display:flex}}
.cvline{margin-top:16px;font-size:15px;color:var(--mute);display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}
.cvline a{font-weight:600}
.meta-below{flex-basis:100%}
.stats{grid-template-columns:repeat(2,minmax(0,1fr))!important}@media(min-width:1180px){.stats{grid-template-columns:repeat(4,minmax(0,1fr))!important}}@media(max-width:480px){.stats{grid-template-columns:minmax(0,1fr)!important}}
.channels{grid-template-columns:repeat(2,minmax(0,1fr))!important}@media(max-width:640px){.channels{grid-template-columns:minmax(0,1fr)!important}}
.rail .btn{white-space:nowrap;font-size:15px;padding:0 12px}
.top .id,.top .btn{white-space:nowrap}footer{align-items:center}footer .lsw{margin:0;border-color:#3a4249}footer .lsw a{color:#b4bcc3}footer .lsw a[aria-current=page]{background:#eef0f1;color:#14181c}
"""

def esc_attr(s): return s.replace("&", "&amp;").replace('"', "&quot;")

def page(c):
    sub = c["path"].count("/")
    pre = "../" * sub
    ids = dict(zip(["home","proof","work","exp","skills","meth","about","edu","contact"], c["ids"]))
    def lsw(cls=""):
        out = []
        for k, lab in (("fr","FR"),("en","EN"),("de","DE")):
            cur = ' aria-current="page"' if k == c["lang"] else ""
            name = {"fr":"Français","en":"English","de":"Deutsch"}[k]
            out.append(f'<a href="{pre}{L[k]["path"]}" hreflang="{k}" lang="{k}" aria-label="{name}"{cur}>{lab}</a>')
        return f'<div class="lsw {cls}" role="group" aria-label="{c["lang_label"]}">' + "".join(out) + "</div>"
    alt = ""
    if SITE_URL:
        alt = f'<link rel="canonical" href="{SITE_URL}/{c["path"].replace("index.html","")}">' + "".join(
            f'<link rel="alternate" hreflang="{k}" href="{SITE_URL}/{L[k]["path"].replace("index.html","")}">' for k in L) + \
            f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">'
    ld = {"@context":"https://schema.org","@type":"Person","name":"Harald Barske","jobTitle":c["job"],
          "email":"mailto:harald.barske@mail.ch","telephone":"+41791349719",
          "address":{"@type":"PostalAddress","addressLocality":"Genève","addressCountry":"CH"},
          "alumniOf":{"@type":"CollegeOrUniversity","name":"EPFL"},
          "sameAs":["https://www.linkedin.com/in/harald-barske-8126623/","https://github.com/hbarske"],
          "knowsLanguage":["fr","en","de"]}
    nav = "".join(f'<li><a href="#{i}">{n}</a></li>' for i, n in zip(c["ids"], c["nav"]))
    stats = "".join(f'<div class="stat"><b>{a}</b><span>{b}</span></div>' for a, b in c["stats"])
    chips = "".join(f'<span class="chip">{x}</span>' for x in CERT_CHIPS)
    def card(p):
        res = "".join(f"<li>{r}</li>" for r in p["res"])
        tech = "".join(f'<span class="chip">{t}</span>' for t in p["tech"])
        dl = "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in p["dl"])
        big = " big" if p.get("big") else ""
        return (f'<article class="card{big} rv"><p class="tag">{p["tag"]}</p><h3>{p["title"]}</h3>'
                f'<ul class="res">{res}</ul><div class="tech">{tech}</div>'
                f'<details><summary>{c["more_label"]}</summary><dl>{dl}</dl></details></article>')
    cards = project_card(c["lang"], pre) + "".join(card(p) for p in c["projects"])
    jobs = "".join(f'<li class="job rv"><div class="when">{w}</div><div><h3>{t}</h3><p class="co">{co}</p><ul>'
                   + "".join(f"<li>{x}</li>" for x in xs) + "</ul></div></li>" for w, t, co, xs in c["jobs"])
    def skill(s):
        h, p, fw, links = s
        lk = ", ".join(f'<a href="#{ids[t]}">{lab}</a>' for t, lab in links)
        fw = f"{fw} · " if fw else ""
        return f'<div class="sk rv"><h3>{h}</h3><p>{p}</p><p class="proof">{fw}{c["proof_word"]} {lk}</p></div>'
    skills = "".join(skill(s) for s in c["skills"])
    langs = "".join(f"<span><strong>{a}</strong> {b}</span>" for a, b in c["langs"])
    meth = "".join(f'<div class="mstep rv"><div class="n"><i></i></div><h3>{a}</h3><p>{b}</p><p class="pf">{d}</p></div>' for a, b, d in c["method"])
    about = "".join(f"<p>{x}</p>" for x in c["about"])
    facts = "".join(f"<li>{x}</li>" for x in c["facts"])
    degs = "".join(f'<li><b>{y}</b><div>{t}<small>{s}</small></div></li>' for y, t, s in c["degrees"])
    certs = "".join(f'<li><b>{y}</b><div>{t}' + (f"<small>{s}</small>" if s else "") + "</div></li>" for y, t, s in c["certs"])
    steps = "".join(f"<li><b>{a}</b> <span>{b}</span></li>" for a, b in c["steps"])
    years = [1999, 2000, 2015, 2019, 2023, 2024]
    traj = [dict(y=y, n=n, s=s) for y, (n, s) in zip(years, c["traj"])]
    jsdata = json.dumps(dict(traj=traj, next=c["traj_next"], copied=c["copied"], fail=c["copy_fail"],
                             open=c["menu_open"], close=c["menu_close"]), ensure_ascii=False)
    cvfr, cven = pre + CV_FR, pre + CV_EN
    meta_html = "".join(
        f'<span class="meta-below">{m}</span>' if i == len(c["meta"]) - 1 else f"<span>{m}</span>"
        for i, m in enumerate(c["meta"])
    )
    return f"""<!DOCTYPE html>
<html lang="{c['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{c['title']}</title>
<meta name="description" content="{esc_attr(c['desc'])}">
{alt}
<meta property="og:type" content="profile">
<meta property="og:title" content="{esc_attr(c['og_title'])}">
<meta property="og:description" content="{esc_attr(c['og_desc'])}">
<meta property="og:locale" content="{c['locale']}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc_attr(c['og_title'])}">
<meta name="twitter:description" content="{esc_attr(c['og_desc'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Semi+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#contenu">{c['skip']}</a>
<header class="top">
 <a class="id" href="#{ids['home']}">Harald Barske</a>
 {lsw()}
 <a class="btn pri" href="#{ids['contact']}">{c['cta_short']}</a>
 <button class="menu" id="menuBtn" aria-expanded="false" aria-controls="rail" aria-label="{c['menu_open']}"><svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 6h14M3 10h14M3 14h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>
</header>
<nav class="rail" id="rail" aria-label="{c['nav_label']}">
 <a class="id" href="#{ids['home']}">Harald Barske<small>{c['rail_sub']}</small></a>
 {lsw()}
 <ol>{nav}</ol>
 <a class="btn pri" href="#{ids['contact']}">{c['cta']}</a>
</nav>
<main id="contenu">

<section class="band hero" id="{ids['home']}" aria-labelledby="h-name"><div class="wrap">
 <div class="hero-head"><div><h1 id="h-name">Harald Barske</h1><p class="role">{c['role']}</p></div>
  <img class="portrait" src="data:image/jpeg;base64,{PHOTO}" width="127" height="133" alt="{c['portrait_alt']}"></div>
 <p class="claim">{c['claim']}</p>
 <p class="lead">{c['lead']}</p>
 <div class="meta">{meta_html}</div>
 <div class="ctas"><a class="btn pri" href="#{ids['contact']}">{c['cta']}</a><a class="btn sec" href="#{ids['work']}">{c['cta2']}</a></div>
 <p class="cvline"><span>{c['cv_line']}</span><a href="{cvfr}" hreflang="fr" type="application/pdf" download="Harald-Barske-CV-FR.pdf">{c['cv_fr']}</a><a href="{cven}" hreflang="en" type="application/pdf" download="Harald-Barske-CV-EN.pdf">{c['cv_en']}</a></p>
 <div class="traj"><div class="traj-cap"><span>{c['traj_cap'][0]}</span><span>{c['traj_cap'][1]}</span></div>
  <div class="fig" id="fig" aria-hidden="true"><svg id="trajSvg"></svg></div>
  <ol class="steps-list" aria-label="{c['steps_label']}">{steps}</ol></div>
</div></section>

<section class="band panel" id="{ids['proof']}" aria-labelledby="h-proof"><div class="wrap rv">
 <p class="kicker">{c['k_proof']}</p><h2 id="h-proof">{c['h_proof']}</h2>
 <div class="stats">{stats}</div>
 <div class="certs" aria-label="{c['certs_label']}">{chips}</div>
</div></section>

<section class="band" id="{ids['work']}" aria-labelledby="h-work"><div class="wrap">
 <p class="kicker">{c['k_work']}</p><h2 id="h-work">{home_heading(c['lang'])}</h2><p class="lead">{home_lead(c['lang'])}</p>
 <div class="projects">{cards}</div>
 <p class="more">{c['more']}</p>
</div></section>

<section class="band panel" id="{ids['exp']}" aria-labelledby="h-exp"><div class="wrap">
 <p class="kicker">{c['k_exp']}</p><h2 id="h-exp">{c['h_exp']}</h2>
 <ol class="tl">{jobs}</ol>
</div></section>

<section class="band" id="{ids['skills']}" aria-labelledby="h-skills"><div class="wrap">
 <p class="kicker">{c['k_skills']}</p><h2 id="h-skills">{c['h_skills']}</h2>
 <div class="skills">{skills}</div>
 <div class="langs">{langs}</div>
</div></section>

<section class="band deep" id="{ids['meth']}" aria-labelledby="h-meth"><div class="wrap">
 <p class="kicker">{c['k_meth']}</p><h2 id="h-meth">{c['h_meth']}</h2><p class="lead">{c['lead_meth']}</p>
 <div class="method">{meth}</div>
</div></section>

<section class="band" id="{ids['about']}" aria-labelledby="h-about"><div class="wrap">
 <p class="kicker">{c['k_about']}</p><h2 id="h-about">{c['h_about']}</h2>
 <div class="about"><div class="story rv">{about}</div>
 <aside class="facts rv"><h3>{c['facts_h']}</h3><ul>{facts}</ul></aside></div>
</div></section>

<section class="band panel" id="{ids['edu']}" aria-labelledby="h-edu"><div class="wrap">
 <p class="kicker">{c['k_edu']}</p><h2 id="h-edu">{c['h_edu']}</h2>
 <div class="edu"><div class="rv"><h3>{c['deg_h']}</h3><ul class="rows">{degs}</ul></div>
 <div class="rv"><h3>{c['cert_h']}</h3><ul class="rows">{certs}</ul></div></div>
</div></section>

<section class="band deep contact" id="{ids['contact']}" aria-labelledby="h-contact"><div class="wrap">
 <p class="kicker">{c['k_contact']}</p><h2 id="h-contact">{c['h_contact']}</h2><p class="lead">{c['lead_contact']}</p>
 <div class="channels">
  <div class="ch rv"><span>{c['c_mail']}</span><strong>harald.barske@mail.ch</strong>
   <div class="row"><a class="btn pri" href="mailto:harald.barske@mail.ch">{c['b_mail']}</a><button class="btn sec" type="button" id="copyMail">{c['b_copy']}</button></div>
   <p class="copied" id="copyMsg" role="status" aria-live="polite"></p></div>
  <div class="ch rv"><span>{c['c_phone']}</span><strong>+41 79 134 97 19</strong>
   <div class="row"><a class="btn sec" href="tel:+41791349719">{c['b_call']}</a></div></div>
  <div class="ch rv"><span>{c['c_cv']}</span>
   <div class="row"><a class="btn sec" href="{cvfr}" hreflang="fr" type="application/pdf" download="Harald-Barske-CV-FR.pdf">{c['b_cvfr']}</a><a class="btn sec" href="{cven}" hreflang="en" type="application/pdf" download="Harald-Barske-CV-EN.pdf">{c['b_cven']}</a></div></div>
  <div class="ch rv"><span>{c['c_net']}</span><a href="https://www.linkedin.com/in/harald-barske-8126623/" rel="noopener">LinkedIn ↗</a><a href="https://github.com/hbarske" rel="noopener">GitHub · hbarske ↗</a></div>
 </div>
</div></section>
</main>
<footer><span>{c['foot']}</span>{lsw()}<a href="#{ids['home']}" style="color:inherit">{c['top']}</a></footer>
<script id="pd" type="application/json">{jsdata}</script>
<script>{JS}</script>
</body>
</html>
"""

JS = r"""
{
const D=JSON.parse(document.getElementById('pd').textContent);
const rail=document.getElementById('rail'),btn=document.getElementById('menuBtn'),foot=document.querySelector('footer');
const setMenu=o=>{rail.classList.toggle('open',o);btn.setAttribute('aria-expanded',o);btn.setAttribute('aria-label',o?D.close:D.open);document.body.style.overflow=o?'hidden':''};
btn.addEventListener('click',()=>setMenu(!rail.classList.contains('open')));
rail.addEventListener('click',e=>{const a=e.target.closest('a');if(a&&a.hash)setMenu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&rail.classList.contains('open')){setMenu(false);btn.focus()}});
const mq=matchMedia('(min-width:1000px)');const fix=()=>{foot.style.marginLeft=mq.matches?'232px':'0';if(mq.matches)setMenu(false)};mq.addEventListener('change',fix);fix();
const links=[...rail.querySelectorAll('ol a')];
const spy=new IntersectionObserver(es=>{for(const e of es)if(e.isIntersecting)links.forEach(a=>a.setAttribute('aria-current',a.hash==='#'+e.target.id))},{rootMargin:'-45% 0px -50% 0px'});
document.querySelectorAll('main section[id]').forEach(s=>spy.observe(s));
const rvObs=new IntersectionObserver(es=>{for(const e of es)if(e.isIntersecting){e.target.classList.add('in');rvObs.unobserve(e.target)}},{rootMargin:'0px 0px -8% 0px'});
document.querySelectorAll('.rv').forEach(el=>rvObs.observe(el));
document.getElementById('copyMail').addEventListener('click',async()=>{const m=document.getElementById('copyMsg');try{await navigator.clipboard.writeText('harald.barske@mail.ch');m.textContent=D.copied}catch(_){m.textContent=D.fail}});
const esc=t=>String(t).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const pos=[['b','start'],['t','start'],['b','middle'],['t','middle'],['b','middle'],['t','start']];
const s=document.getElementById('trajSvg'),fig=document.getElementById('fig');
const draw=()=>{const W=fig.clientWidth,H=fig.clientHeight;if(!W)return;
 const x0=12,x1=W-150,y0=H-58,y1=58,Y0=1999,Y1=2026;
 const X=y=>x0+(y-Y0)/(Y1-Y0)*(x1-x0),Yp=y=>{const t=(y-Y0)/(Y1-Y0);return y0-(y0-y1)*Math.pow(t,1.35)};
 let d='';for(let y=Y0;y<=Y1+0.001;y+=0.25)d+=(d?'L':'M')+X(y).toFixed(1)+' '+Yp(y).toFixed(1);
 const xe=X(Y1),ye=Yp(Y1);
 let g=`<path d="M${x0} ${y0+30}H${W}" stroke="var(--line)" stroke-dasharray="2 6"/>`;
 let r=`M${X(2000)} ${Yp(2000)}`;for(let y=2000;y<=2013;y+=0.25)r+=`L${X(y).toFixed(1)} ${Yp(y).toFixed(1)}`;
 g+=`<path d="${r}" stroke="var(--acc)" stroke-width="7" stroke-linecap="round" opacity=".22" fill="none"/>`;
 g+=`<path class="path-anim" d="${d}" stroke="var(--ink)" stroke-width="2" fill="none" style="--len:${Math.ceil(W*1.3)}"/>`;
 g+=`<path d="M${xe} ${ye}l-11 -2l4 8z" fill="var(--ink)" transform="rotate(-24 ${xe} ${ye})"/>`;
 g+=`<text x="${xe+14}" y="${ye+26}" font-size="14" font-weight="600" fill="var(--acc)">${esc(D.next[0])}</text><text x="${xe+14}" y="${ye+44}" font-size="12.5" fill="var(--mute)">${esc(D.next[1])}</text>`;
 g+=`<circle cx="${X(2013)}" cy="${Yp(2013)}" r="3.5" fill="var(--acc)"/>`;
 D.traj.forEach((p,i)=>{const px=X(p.y),py=Yp(p.y),[ps,an]=pos[i];
  g+=`<circle cx="${px}" cy="${py}" r="6" fill="var(--bg)" stroke="var(--acc)" stroke-width="2.5"/>`;
  const ty=ps==='t'?py-34:py+26,dx=an==='start'?-4:0;
  g+=`<text x="${px+dx}" y="${ty}" text-anchor="${an}" font-size="14.5" font-weight="600" fill="var(--ink)">${p.y} · ${esc(p.n)}</text><text x="${px+dx}" y="${ty+17}" text-anchor="${an}" font-size="12.5" fill="var(--mute)">${esc(p.s)}</text>`});
 s.innerHTML=g};
const ro=new ResizeObserver(draw);ro.observe(fig);
}
"""

if __name__ == "__main__":
    shutil.rmtree("dist", ignore_errors=True)
    for k, c in L.items():
        out = os.path.join("dist", c["path"])
        os.makedirs(os.path.dirname(out) or "dist", exist_ok=True)
        open(out, "w", encoding="utf-8").write(page(c))
        print("écrit", out)
    os.makedirs("dist/cv", exist_ok=True)
    for f in (CV_FR, CV_EN):  # placer les PDF dans source/cv/ pour qu'ils soient copiés
        if os.path.exists(f): shutil.copy(f, "dist/" + f)

    write_case_pages(Path("dist"))
    for asset in ("styles.css", "script.js", "projetingia.css"):
        shutil.copyfile(Path(__file__).resolve().parents[1] / asset, Path("dist") / asset)
