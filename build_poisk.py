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
.pulse{display:inline-flex;align-items:center;gap:9px;margin:14px auto 0;padding:9px 16px;
background:var(--card);border:1px solid var(--line);border-radius:22px;
font:13px ui-sans-serif,-apple-system,sans-serif;color:var(--ink);max-width:92%}
.pulse .dot{width:9px;height:9px;border-radius:50%;background:var(--bos);flex:none;
animation:bp 1.6s ease-in-out infinite}
.pulse.cold .dot{background:var(--mut);animation:none}
.pulse b{font-weight:600}
.pulse .ago{color:var(--mut)}
@keyframes bp{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.72)}}
</style></head>
<body>
<header>
<div class="kick">что я искал и чем это кончилось</div>
<h1>Журнал поисков</h1>
<p class="sub">Каждая строка — один поиск: куда полез, что спрашивал, нашлось или нет.
Пустые и отведённые поиски здесь тоже стоят, и это не мусор: они говорят, куда больше не ходить.
Журнал ведётся в рабочем файле <code>search-log.csv</code>, страница собирается из него.</p>
<p class="upd">страница собрана: UPDSTAMP · всего поисков: TOTALN</p>
<div id="pulse" class="pulse"><span class="dot"></span><span id="pulsetxt">проверяю пульс…</span></div>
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
<script>
function ago(ms){var s=Math.round(ms/1000);
 if(s<60)return s+" сек назад";
 var m=Math.round(s/60); if(m<60)return m+" мин назад";
 var h=Math.round(m/60); return h+" ч назад";}
function pulse(){
 fetch("status.json?x="+Date.now()).then(function(r){return r.json()}).then(function(d){
  var box=document.getElementById("pulse"), t=document.getElementById("pulsetxt");
  var p=d.ts.match(/(\d+)\.(\d+)\.(\d+), (\d+):(\d+):(\d+)/);
  var age=p?Date.now()-new Date(+p[3],+p[2]-1,+p[1],+p[4],+p[5],+p[6]).getTime():0;
  box.className="pulse"+(age>240000?" cold":"");
  t.innerHTML=(age>240000?"последний сигнал ":"")+"<b>"+d.doing+"</b> <span class=ago>· "+ago(age)+" · поисков "+d.searches+"</span>";
 }).catch(function(){
  document.getElementById("pulsetxt").textContent="пульса нет — сейчас я не работаю";
  document.getElementById("pulse").className="pulse cold";});
}
pulse(); setInterval(pulse,20000);
</script>
</body></html>
"""

out = (TPL.replace('UPDSTAMP', datetime.datetime.now().strftime('%d.%m.%Y, %H:%M'))
          .replace('TOTALN', str(len(rows)))
          .replace('COUNTERS', counters)
          .replace('CARDS', '\n'.join(cards)))
open(OUT, 'w', encoding='utf-8').write(out)
print('poisk.html: %d байт | %d поисков' % (len(out.encode('utf-8')), len(rows)))

# Проставляем версию у data.js, чтобы браузер не показывал старое дерево из кеша.
import subprocess
subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stamp.py')])
