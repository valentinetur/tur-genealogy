#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Строит poisk.html — журнал поисков: что искалось, где, чем кончилось."""
import csv, html, datetime, os

CASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(CASE, 'search-log.csv')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poisk.html')

STATUS = {
    'found':      ('нашлось',        'ok'),
    'no-results': ('пусто',          'no'),
    'negative':   ('отведено',       'neg'),
    'partial':    ('частично',       'part'),
    'blocked':    ('не пустило',     'blk'),
    'pending':    ('ждём ответа',    'pend'),
}

rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
rows = [r for r in rows if r.get('search_id')]
rows.reverse()  # новое сверху

cnt = {}
for r in rows:
    cnt[r.get('result_status', '')] = cnt.get(r.get('result_status', ''), 0) + 1

def esc(x):
    return html.escape((x or '').strip())

cards = []
for r in rows:
    st = r.get('result_status', '')
    label, cls = STATUS.get(st, (st or '—', 'no'))
    bits = []
    if r.get('query'):
        bits.append('<div class="q"><span class="lab">запрос</span><code>%s</code></div>' % esc(r['query']))
    if r.get('source_or_domain'):
        bits.append('<div class="q"><span class="lab">где</span>%s</div>' % esc(r['source_or_domain']))
    if r.get('filters'):
        bits.append('<div class="q"><span class="lab">отбор</span>%s</div>' % esc(r['filters']))
    if r.get('artifact_ids'):
        bits.append('<div class="q"><span class="lab">скан</span>%s</div>' % esc(r['artifact_ids']))
    if r.get('blocker'):
        bits.append('<div class="q"><span class="lab">помеха</span>%s</div>' % esc(r['blocker']))
    nxt = ('<p class="nx">%s</p>' % esc(r['next_step'])) if r.get('next_step') else ''
    cards.append(
        '<article class="s">'
        '<div class="hd"><span class="id">%s</span><span class="dt">%s</span>'
        '<span class="st %s">%s</span></div>'
        '<h3>%s</h3>%s%s</article>'
        % (esc(r.get('search_id')), esc(r.get('timestamp')), cls, label,
           esc(r.get('research_goal')) or '—', ''.join(bits), nxt)
    )

counters = ''.join(
    '<div class="c"><b>%d</b><span>%s</span></div>' % (cnt.get(k, 0), STATUS[k][0])
    for k in ('found', 'negative', 'no-results', 'blocked', 'pending') if cnt.get(k)
)

TPL = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Журнал поисков — род Туров</title>
<link rel="stylesheet" href="style.css">
<style>
.c{display:inline-block;min-width:104px;margin:0 7px 10px;padding:11px 14px;background:var(--card);
border:1px solid var(--line);border-radius:7px;text-align:center}
.c b{display:block;font-size:25px;font-weight:600}
.c span{font:11px ui-sans-serif,-apple-system,sans-serif;color:var(--mut);
letter-spacing:.09em;text-transform:uppercase}
article.s{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--line);
border-radius:7px;padding:14px 17px;margin:0 0 13px}
article.s h3{margin:.3em 0 .55em;font-size:17px;font-weight:600;line-height:1.35}
.hd{display:flex;align-items:center;gap:11px;flex-wrap:wrap;
font:11px ui-sans-serif,-apple-system,sans-serif;color:var(--mut);letter-spacing:.06em}
.id{font-weight:700;color:var(--ink)}
.st{padding:2px 9px;border-radius:11px;text-transform:uppercase;font-weight:700}
.st.ok{background:#dfeee7;color:var(--bos)}
.st.neg{background:#f9f0d8;color:var(--bar)}
.st.no{background:#ece8e0;color:var(--mut)}
.st.part{background:#eae6f1;color:var(--koz)}
.st.blk,.st.pend{background:#f7e7db;color:var(--tur)}
.q{font:13px ui-sans-serif,-apple-system,sans-serif;color:var(--ink);margin:.22em 0}
.q .lab{display:inline-block;min-width:66px;color:var(--mut);font-size:11px;
text-transform:uppercase;letter-spacing:.08em}
.q code{font-size:12px;background:#f0ece3;padding:1px 5px;border-radius:3px;word-break:break-all}
.nx{margin:.6em 0 0;font-size:14px;color:var(--ink);border-top:1px dashed var(--line);padding-top:.55em}
</style></head>
<body>
<header>
<div class="kick">что я искал и чем это кончилось</div>
<h1>Журнал поисков</h1>
<p class="sub">Каждая строка — один поиск: куда полез, что спрашивал, нашлось или нет.
Пустые и отведённые поиски здесь тоже стоят, и это не мусор: они говорят, куда больше не ходить.
Журнал ведётся в рабочем файле <code>search-log.csv</code>, страница собирается из него.</p>
<p class="upd">обновлено: UPDSTAMP · всего поисков: TOTALN</p>
</header>
<nav>
<a href="index.html">&larr; Древо</a>
<a href="istoriya.html">История родов</a>
<a href="gnezda.html">Гнёзда Туров</a>
<a href="sverka.html">Сверка доказательств</a>
</nav>
<main>
<div style="text-align:center;margin:0 0 22px">COUNTERS</div>
CARDS
</main>
</body></html>
"""

out = (TPL.replace('UPDSTAMP', datetime.datetime.now().strftime('%d.%m.%Y, %H:%M'))
          .replace('TOTALN', str(len(rows)))
          .replace('COUNTERS', counters)
          .replace('CARDS', '\n'.join(cards)))
open(OUT, 'w', encoding='utf-8').write(out)
print('poisk.html: %d байт | %d поисков' % (len(out.encode('utf-8')), len(rows)))
