"""Builds goodlifenavigator.com into ./public from _build/tasks.json and ./static.

Run from the repository root:  python3 _build/build.py
Edit task text, prompts and checklists in _build/tasks.json, then run it again.
"""
import html, json, os, re, shutil
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'public')
SITE = 'https://goodlifenavigator.com'
AMAZON = 'https://www.amazon.com/dp/B0HRB4WB5Z'
D = json.load(open(os.path.join(ROOT, '_build', 'tasks.json'), encoding='utf-8'))
TASKS, CATS = D['tasks'], D['cats']
T = {t['id']: t for t in TASKS}
C = {c['id']: c for c in CATS}
e = lambda s: html.escape(str(s), quote=True)

# Home page rows. Change the chapter ids here to change what shows.
ROWS = [
    ('A fresh start for the New Year', 'Small, doable steps for feeling good, saving money and making room for what matters', ['ch29', 'ch28', 'ch9', 'ch36', 'ch17', 'ch38', 'ch35']),
    ('New to AI? Start here', 'Four short tasks that make everything else easier', ['ch1', 'ch2', 'ch3', 'ch6']),
    ('Get organized for the year ahead', 'Set things up once and enjoy an easier year', ['ch26', 'ch8', 'ch25', 'ch11', 'ch10']),
    ('Popular this week', 'What people are working on right now', ['ch7', 'ch9', 'ch24', 'ch37', 'ch33', 'ch11', 'ch23']),
]
# Order of the topic rows on the home page only. The menu keeps the order in tasks.json.
HOME_TOPICS = ['health', 'money', 'home', 'purpose', 'ai', 'safety', 'legacy', 'travel']
MOSAIC = ['ch7', 'ch37', 'ch12', 'ch33', 'ch28', 'ch24', 'ch10', 'ch15', 'ch30', 'ch1', 'ch38', 'ch9', 'ch25', 'ch14', 'ch39', 'ch19']


def url(t): return f"/tasks/{t['slug']}/"
def img(t, sm=False): return f"/img/cards/{t['slug']}{'-sm' if sm else ''}.jpg"


def meta(t):
    n, p = len(t['check']), len(t['prompts'])
    return f"{p} prompt{'s' * (p != 1)} · {n} step{'s' * (n != 1)}"


def tile(t):
    return (f'<a class="tile" href="{url(t)}" data-slug="{t["slug"]}" data-n="{len(t["check"])}">'
            f'<div class="art"><img src="{img(t, True)}" alt="" loading="lazy" width="640" height="360"><span>{e(C[t["cat"]]["name"])}</span></div>'
            f'<div class="tb"><h3>{e(t["t"])}</h3><span class="meta">{meta(t)}</span></div></a>')


_rid = [0]
def row(h, p, items, see=None):
    _rid[0] += 1
    i = f'r{_rid[0]}'
    arrows = (f'<button class="arrow" type="button" data-s="{i}" data-d="-1" aria-label="Scroll {e(h)} left"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>'
              f'<button class="arrow" type="button" data-s="{i}" data-d="1" aria-label="Scroll {e(h)} right"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>')
    see_link = f'<a class="see" href="{see}">See all</a>' if see else ''
    return (f'<section class="row pad"><div class="row-h"><div><h2>{e(h)}</h2>{f"<p>{e(p)}</p>" if p else ""}</div>'
            f'<div class="ctl">{see_link}{arrows}</div></div><div class="strip" id="{i}">{"".join(items)}</div></section>')


def page(title, desc, body, path, active=None, og=None, extra_head=''):
    full = title if 'Good Life' in title else f'{title} | Good Life Navigator'
    cats = ''.join(f'<a class="pill{" on" if active == c["id"] else ""}" href="/{c["id"]}/">{e(c["name"])}</a>' for c in CATS)
    og_img = SITE + (og or img(T['ch7']))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{og_img}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d2420">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><circle cx='50' cy='50' r='42' fill='%23ef6a3c'/></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Fraunces:opsz,wght@9..144,700;9..144,900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">{extra_head}
</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="bar pad">
<a class="logo" href="/">Good Life Navigator<i></i></a>
<form class="search" action="/" role="search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg><input id="q" name="q" type="search" placeholder="What do you want to get done?" aria-label="Search tasks" autocomplete="off"></form>
<nav class="links" aria-label="Main"><a class="pill hide" href="/#how">How it works</a><a class="pill hide" href="/#organizations">For organizations</a><a class="pill" href="{AMAZON}">The book</a></nav>
</div><nav class="cats pad" aria-label="Topics"><a class="pill{" on" if active == "all" else ""}" href="/">All tasks</a>{cats}</nav></header>
<main id="main">
{body}
</main>
<footer class="foot pad"><p><b>You drive. AI navigates.</b></p>
<nav aria-label="Footer"><a href="/">All tasks</a><a href="/videos/">Stories</a><a href="/#organizations">For organizations</a><a href="/about/">About</a><a href="{AMAZON}">The book on Amazon</a></nav>
<p>Never type passwords, account numbers, your Social Security number or your Medicare number into AI.</p>
<p>© {date.today().year} Goodlife Navigator, LLC</p></footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="/assets/site.js" defer></script>
</body></html>
'''


SIGNUP = f'''<div id="join"><h2>Get the free Scam Alert</h2>
<p>One short email a month: the newest scams going around, plus one handy AI prompt. You also get our free guide, <a href="/5-ai-prompts-everyone-should-try.pdf">5 AI Prompts Everyone Should Try</a>.</p>
<form class="f" name="updates" method="POST" action="/thanks/" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="updates"><input type="hidden" name="source" value="{{src}}">
<p class="hp"><label>Leave this empty <input name="bot-field"></label></p>
<label for="em-{{src}}">Your email address</label><input id="em-{{src}}" type="email" name="email" required autocomplete="email" placeholder="you@example.com">
<button class="btn" type="submit">Yes, send it to me</button><p class="small">Free. We never share your email. Stop anytime.</p></form></div>'''


def signup(src): return SIGNUP.replace('{src}', src)


BOOK = f'''<div class="book"><img src="/field-guide-cover.jpg" alt="Cover of The Good Life Navigator: 2027 Field Guide" width="150" loading="lazy"><div>
<h2>Every task here is in the 2027 Field Guide</h2><p>All 40 everyday tasks, every AI prompt and a checklist for each one, in a big, easy-to-read color paperback.</p>
<a class="btn" href="{AMAZON}">Get the book on Amazon</a></div></div>'''

ORGS = '''<section class="band pad" id="organizations"><div class="band-in">
<div><h2>Bring Simple AI to your community</h2>
<p>Hands-on sessions where everyone leaves having used AI on their own phone, safely.</p>
<ul><li>Simple AI Day: a friendly, hands-on session for residents and members, from spotting scams to a first prompt on their own phone.</li>
<li>Talks and keynotes on how people really adopt AI, what helps and what holds them back.</li>
<li>AI training for staff and teams, bulk copies of the book, and sponsorship of sessions in communities.</li></ul></div>
<div><h2>Let's talk</h2>
<form class="f" name="organizations" method="POST" action="/thanks-org/" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="organizations"><p class="hp"><label>Leave this empty <input name="bot-field"></label></p>
<label for="o-name">Your name</label><input id="o-name" name="name" required autocomplete="name">
<label for="o-org">Organization</label><input id="o-org" name="organization" autocomplete="organization">
<label for="o-em">Email</label><input id="o-em" type="email" name="email" required autocomplete="email">
<label for="o-msg">What are you looking for?</label><textarea id="o-msg" name="message" rows="4"></textarea>
<button class="btn" type="submit">Send</button></form></div></div></section>'''


def write(path, content):
    p = os.path.join(OUT, path.strip('/'), 'index.html') if not path.endswith('.html') and not path.endswith('.xml') and not path.endswith('.txt') else os.path.join(OUT, path.strip('/'))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(content)


def home():
    assert sorted(HOME_TOPICS) == sorted(C), 'HOME_TOPICS must list every topic once'
    _rid[0] = 0
    nprompts = sum(len(t['prompts']) for t in TASKS)
    intro = f'''<section class="intro pad" id="how"><div class="intro-in one"><div>
<h1>Navigate everyday life with AI &amp; Tech. Here are the shortcuts.</h1>
<p class="lead">Free, simple help for {len(TASKS)} everyday tasks. Every task gives you ready-made AI prompts and a checklist, all in one place.</p>
<ul class="how"><li><b>Pick a task</b><span>Browse the rows below or search for what you want to get done.</span></li><li><b>Copy the prompt</b><span>Fill in the orange boxes, then paste it into ChatGPT, Gemini or any AI.</span></li><li><b>Check it off</b><span>Follow the checklist until the job is done.</span></li></ul>
<p class="why">Life keeps getting more complicated. You don't have to figure it out alone. <b>You drive. AI navigates.</b></p></div>
</div></div></section>'''
    rows = ''.join(row(h, p, [tile(T[i]) for i in ids]) for h, p, ids in ROWS)
    rows += ''.join(row(c['name'], '', [tile(t) for t in TASKS if t['cat'] == c['id']], f'/{c["id"]}/') for c in (C[i] for i in HOME_TOPICS))
    rows += '<section class="breathe pad"><div><p>AI and tech can sometimes be frustrating for everyone. Don\'t let it steal your joy.</p><p>Take a breath and step away. It can be a lot.</p></div></section>'
    index = [{'hay': ' '.join([t['t'], t['job'], C[t['cat']]['name'], t.get('dyk', '')] + t['check'] + t.get('tips', []) + [p['name'] + ' ' + p['text'] for p in t['prompts']]).lower(), 'html': tile(t)} for t in TASKS]
    body = (intro + f'<div id="results" hidden></div><div id="rows"><div id="sections">{rows}</div></div>'
            + f'<section class="band pad" style="margin-top:50px"><div class="band-in">{signup("home")}{BOOK}</div></section>' + ORGS
            + '<script>window.GLN_INDEX=' + json.dumps(index, ensure_ascii=False).replace('</', '<\\/') + '</script>')
    write('/', page('Good Life Navigator: simple AI shortcuts for everyday tasks',
                    'Free, simple help for 40 everyday tasks. Each one gives you ready-made AI prompts and a checklist, from spotting scams to planning a trip.',
                    body, '/', 'all'))


def topic(c):
    ts = [t for t in TASKS if t['cat'] == c['id']]
    body = (f'<div class="pagehead pad"><h1>{e(c["name"])}</h1><p>{e(c["lead"])}</p>'
            f'<p class="meta">Reading the book? Every prompt from this section is here, ready to copy.</p></div>'
            f'<section class="row pad"><div class="grid">{"".join(tile(t) for t in ts)}</div></section>'
            f'<section class="band pad" style="margin-top:50px"><div class="band-in">{signup(c["id"])}{BOOK}</div></section>')
    write(f'/{c["id"]}/', page(c['name'], c['lead'], body, f'/{c["id"]}/', c['id'], og=img(ts[0])))


def prompt_html(p):
    txt = e(p['text'])
    txt = re.sub(r'\[([^\]]+)\]', lambda m: f'<mark>[{m.group(1)}]</mark>', txt)
    return (f'<article class="pr"><h3>AI PROMPT: <b>{e(p["name"])}</b></h3><p class="pr-t">{txt}</p>'
            f'<div class="pr-b"><button class="btn dark" type="button" data-copy>Copy this prompt</button>'
            f'<a class="btn line" data-gpt href="https://chatgpt.com/" target="_blank" rel="noopener">Open in ChatGPT</a></div></article>')


def task(t):
    c = C[t['cat']]
    steps = ''.join(f'<li><label><input type="checkbox"><span>{e(s)}</span></label></li>' for s in t['check'])
    more_note = f'<p class="sub" style="margin-top:12px">The full checklist is in Chapter {t["n"]} of the Field Guide.</p>' if t.get('more') else ''
    know = ''
    if t.get('dyk') or t.get('tips'):
        know = ('<section><h2>Good to know</h2>' + (f'<div class="dyk"><b>Did you know</b>{e(t["dyk"])}</div>' if t.get('dyk') else '')
                + (f'<ul class="know">{"".join(f"<li>{e(x)}</li>" for x in t["tips"])}</ul>' if t.get('tips') else '') + '</section>')
    others = [x for x in TASKS if x['cat'] == t['cat'] and x['id'] != t['id']]
    _rid[0] = 0
    body = f'''<div class="task" data-slug="{t["slug"]}">
<div class="hero pad" style="--pic:url({img(t)})"><div class="hero-in">
<a class="crumb" href="/{c["id"]}/">{e(c["name"])} · Chapter {t["n"]} in the Field Guide</a>
<h1>{e(t["t"])}</h1><p class="job">{e(t["job"])}</p>
<p class="byline">By <a href="/about/">Michael Phillips</a></p>
<div class="btns"><a class="btn" href="#prompts">Get the prompts</a><a class="btn alt" href="#checklist">See the checklist</a></div></div></div>
<div class="body pad">
<section id="prompts"><h2>AI prompts</h2><p class="sub">Fill in the orange boxes, then copy the prompt into ChatGPT, Gemini or any AI you use.</p>
<p class="safe">Never type passwords, account numbers, your Social Security number or your Medicare number into AI.</p>
<div class="prompts">{"".join(prompt_html(p) for p in t["prompts"])}</div></section>
<section id="checklist"><h2>Your checklist</h2><p class="sub">Tick each one off as you go. This device remembers your progress.</p>
<ul class="steps">{steps}</ul>{more_note}<p class="done" id="done" hidden>All done. Nicely navigated.</p></section>
{know}
</div></div>
<div class="more">{row("More in " + c["name"], "", [tile(x) for x in others], f"/{c['id']}/")}</div>
<section class="band pad"><div class="band-in">{BOOK}{signup(t["slug"])}</div></section>'''
    write(url(t), page(t['t'], t['job'], body, url(t), c['id'], og=img(t)))


def simple(path, title, desc, inner):
    write(path, page(title, desc, f'<section class="band pad" style="min-height:60vh"><div class="band-in" style="grid-template-columns:minmax(0,760px)">{inner}</div></section>', path))


def build():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, 'static'), OUT)
    home()
    for c in CATS:
        topic(c)
    for t in TASKS:
        task(t)
    simple('/videos/', 'Real people, real tasks', 'Short stories of people getting everyday things done with a little help from AI.', f'''<div>
<h1 style="font-size:clamp(34px,4.4vw,52px);margin-bottom:14px">Real people, real tasks</h1>
<p>Short stories of people getting everyday things done in new ways, with the steps so you can do it too. We are gathering them now, and yours could be one.</p>
<p>Did AI help you get something done, big or small? Tell us about it. We may feature your story, but only with your permission, and we always check with you first.</p>
<form class="f" name="stories" method="POST" action="/thanks-story/" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="stories"><p class="hp"><label>Leave this empty <input name="bot-field"></label></p>
<label for="s-name">Your first name</label><input id="s-name" name="name" required autocomplete="given-name">
<label for="s-em">Email</label><input id="s-em" type="email" name="email" required autocomplete="email">
<label for="s-story">What did you get done?</label><textarea id="s-story" name="story" rows="5" required></textarea>
<label class="check"><input type="checkbox" name="ok-to-contact" value="yes" required><span>It's OK to contact me about sharing my story.</span></label>
<button class="btn" type="submit">Send my story</button></form>
<p style="margin-top:28px"><a href="/">Browse all {len(TASKS)} tasks</a></p></div>''')
    simple('/about/', 'About and masthead', 'Good Life Navigator is an online publication about using AI and everyday technology. Michael Phillips is the founder, editor and writer.', f'''<div class="about">
<h1 style="font-size:clamp(34px,4.4vw,52px);margin-bottom:14px">About Good Life Navigator</h1>
<p>Good Life Navigator is an online publication about using AI and technology to get everyday things done with confidence, from spotting scams to planning a trip. Every guide, prompt and checklist on this site is free to read.</p>
<h2>Masthead</h2>
<div class="mast"><img src="/michael-phillips.jpg" alt="Michael Phillips" width="180" height="180"><div>
<h3>Michael Phillips</h3><p class="role">Founder, Editor and Writer</p>
<p>Michael writes and edits Good Life Navigator, and is the author of <a href="{AMAZON}">The Good Life Navigator: 2027 Field Guide</a>. He spent more than 24 years at AARP, working at the intersection of technology, innovation and the common good. He also writes about technology for Venture Inward magazine and is a frequent speaker on AI and how people adopt new technology.</p></div></div>
<p><b>Publisher:</b> Goodlife Navigator, LLC, Maryland</p>
<h2>What we cover</h2>
<ul><li><a href="/ai/">AI and everyday tech</a>: choosing AI tools, writing better prompts and fixing common technology problems.</li>
<li><a href="/tasks/prevent-online-scams/">Scams and online safety</a>: how to spot a scam and protect your accounts.</li>
<li><a href="/home/">Technology at home</a>: making a home safer, easier to use and <a href="/tasks/improve-my-home-security/">more secure</a>.</li>
<li><a href="/health/">Health and accessibility</a>: preparing for appointments, hearing, and <a href="/tasks/use-accessibility-features-on-my-phone-and-tv/">accessibility features on phones and TVs</a>.</li>
<li><a href="/money/">Money</a>, <a href="/travel/">travel</a>, <a href="/legacy/">family stories</a> and <a href="/purpose/">purpose</a>: practical ways AI can help.</li></ul>
<h2>How we work</h2>
<p>We write in plain language and put the steps first. Our guides grew out of the 2027 Field Guide. AI tools helped research and draft parts of the book, and Michael reviewed and edited all of it.</p>
<p>The mission is simple: help people spend less time on life's complexities and more time living the Good Life.</p>
<p><a class="btn" href="/">Browse all {len(TASKS)} guides</a></p>
<p>To reach Michael or invite him to speak, <a href="/#organizations">send us a note</a>.</p>
<p class="small">Good Life Navigator is not affiliated with or endorsed by AARP.</p></div>''')
    for path, h, p in [('/thanks/', 'You are on the list.', 'Check your inbox for your free guide. You can also <a href="/5-ai-prompts-everyone-should-try.pdf">download 5 AI Prompts Everyone Should Try</a> right now.'),
                       ('/thanks-org/', 'Thank you. We will be in touch soon.', 'We usually reply within two business days.'),
                       ('/thanks-story/', 'Thank you for sharing.', 'We read every story. If we would like to feature yours, we will contact you first.')]:
        simple(path, 'Thank you', 'Thank you.', f'<div><h1 style="font-size:clamp(34px,4.4vw,52px);margin-bottom:14px">{h}</h1><p>{p}</p><p><a class="btn" href="/">Back to all tasks</a></p></div>')
    nf = page('Page not found', 'Page not found.', '<section class="band pad" style="min-height:60vh"><div class="band-in" style="grid-template-columns:minmax(0,760px)"><div><h1 style="font-size:44px;margin-bottom:14px">We could not find that page.</h1><p>Try searching above, or browse all the tasks.</p><p><a class="btn" href="/">See all tasks</a></p></div></div></section>', '/404.html')
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(nf)
    urls = ['/'] + [f'/{c["id"]}/' for c in CATS] + [url(t) for t in TASKS] + ['/videos/', '/about/']
    write('/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    write('/robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    print('built', len(urls), 'pages into', OUT)


if __name__ == '__main__':
    build()
