#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Собирает report.html из people.json по шаблону assets/report.template.html
   проекта ex-ussr-kinship-research. Скрипт-проводник в шаблоне не трогаем:
   его хеш прописан в Content-Security-Policy."""
import json, re, html, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
TPL  = sys.argv[1] if len(sys.argv) > 1 else "/private/tmp/claude-501/s/945722840131/scratchpad/kinship/report.template.html"
SRC  = sys.argv[2] if len(sys.argv) > 2 else "/private/tmp/claude-501/s/945722840131/scratchpad/kinship/people.json"
OUT  = os.path.join(HERE, "report.html")

E = lambda s: html.escape(str(s or ""), quote=True)

d = json.load(open(SRC, encoding="utf-8"))
PEOPLE, UPDATED, FINDINGS = d["people"], d["updated"], d.get("findings", [])

GROUP = {"tur": "Туры", "bar": "Барташуки", "bos": "Босаки",
         "koz": "Козелы", "oth": "Другие фамилии"}
STATUS = {"doc": ("ok", "по документу"), "hyp": ("maybe", "гипотеза"),
          "dna": ("ok", "подтверждено ДНК"), "hid": ("fam", "живой человек, данные не публикуются")}

def years(p):
    if p.get("st") == "hid":
        return None, None
    ys = re.findall(r"\b(1[5-9]\d\d|20[0-2]\d)\b", p.get("sub", ""))
    b = ys[0] if ys else None
    e = ys[1] if len(ys) > 1 and ys[1] != b else None
    return b, e

def card(pid, p, subject=False):
    a = ['class="person-card subject"' if subject else 'class="person-card' + (" uncertain" if p["st"] == "hyp" else "") + '"']
    a.append('id="p-%s"' % E(pid))
    if not subject:
        a.append('data-via="%s"' % ("p-" + E(p["via"]) if p["via"] else "subject"))
        a.append('data-step="%s"' % E(p["step"]))
    a.append('data-group="%s"' % E(GROUP.get(p["line"], "Другие фамилии")))
    b, e = years(p)
    if b: a.append('data-born="%s"' % b)
    if e: a.append('data-died="%s"' % e)
    a.append('href="%s"' % ("#findings" if subject else "#rel-" + E(pid)))
    tag, word = STATUS.get(p["st"], ("ok", "по документу"))
    role = p["rel"] or ("предмет исследования" if subject else "родство не установлено")
    name = E(p["n"])
    if p.get("pl"):
        name += "<br>\n" + E(p["pl"])
    return ("<a %s>\n"
            "  <span class=\"person-role\">%s</span>\n"
            "  <bdi class=\"person-name\" dir=\"auto\">%s</bdi>\n"
            "  <span class=\"person-years\">%s</span>\n"
            "  <span class=\"person-status\">%s</span>\n"
            "</a>") % (" ".join(a), E(role), name, E(p.get("sub") or "годы неизвестны"), E(word))

# ---------- древо: ряды по коленам, сверху самые старшие ----------
lvls = sorted({p["lvl"] for p in PEOPLE.values()}, reverse=True)
rows = []
ME = next(k for k, v in PEOPLE.items() if v["via"] is None)
for L in lvls:
    ids = [i for i, p in PEOPLE.items() if p["lvl"] == L]
    ids.sort(key=lambda i: (PEOPLE[i]["line"], PEOPLE[i]["n"]))
    cards = "\n".join(card(i, PEOPLE[i], subject=(i == ME)) for i in ids)
    rows.append('<div class="tree-row">\n%s\n</div>' % cards)
    if L != lvls[-1]:
        rows.append('<div class="tree-connectors" aria-hidden="true"><span class="mother-branch"></span></div>')
TREE_ROWS = "\n".join(rows)

# ---------- таблица родства ----------
ev = []
for pid, p in sorted(PEOPLE.items(), key=lambda kv: (-kv[1]["lvl"], kv[1]["n"])):
    tag, word = STATUS.get(p["st"], ("ok", "по документу"))
    srcs = " ".join('<a href="%s">%s</a>' % (E(s["u"]), E(s["t"]))
                    for s in p.get("src", []) if s.get("u"))
    fact = " ".join(E(f) for f in p.get("facts", [])[:2]) or "Связь взята из метрических книг Черевачицкого прихода."
    rel = E(p["rel"] or "родство не установлено")
    ev.append('<tr id="rel-%s"><td>%s — %s</td><td>%s %s</td><td class="t"><span class="tag %s">%s</span></td></tr>'
              % (E(pid), E(p["n"]), rel, fact, srcs, tag, E(word)))
EVID = "\n".join(ev)

# ---------- хронология ----------
tl = []
for pid, p in PEOPLE.items():
    b, e = years(p)
    if b:
        tl.append((int(b), '<tr id="ev-b-%s" data-person="p-%s" data-year="%s"><td class="d">%s</td>'
                           '<td>Рождение: %s · <span class="place">%s</span></td>'
                           '<td class="t"><span class="tag %s">%s</span></td></tr>'
                   % (E(pid), E(pid), b, b, E(p["n"]), E(p.get("pl") or "приход Черевачицы"),
                      STATUS.get(p["st"], ("ok", ""))[0], E(STATUS.get(p["st"], ("ok", "по документу"))[1]))))
    if e:
        tl.append((int(e), '<tr id="ev-d-%s" data-person="p-%s" data-year="%s"><td class="d">%s</td>'
                           '<td>Смерть: %s · <span class="place">%s</span></td>'
                           '<td class="t"><span class="tag ok">по документу</span></td></tr>'
                   % (E(pid), E(pid), e, e, E(p["n"]), E(p.get("pl") or "приход Черевачицы"))))
tl.sort(key=lambda x: x[0])
TIME = "\n".join(t[1] for t in tl)

# ---------- находки ----------
fi = []
for f in FINDINGS[:12]:
    k = {"plus": "ok", "fix": "no", "minus": "no", "note": "maybe"}.get(f.get("k"), "maybe")
    lab = {"ok": "по документу", "no": "поправка", "maybe": "гипотеза"}[k]
    fi.append('<li><b>%s</b> %s <span class="tag %s">%s</span></li>'
              % (E(f.get("t", "")), E((f.get("x", "") or "")[:700]), k, lab))
FIND = "\n".join(fi)

# ---------- источники ----------
seen, srcs = set(), []
for pid, p in PEOPLE.items():
    for s in p.get("src", []):
        u = s.get("u")
        if u and u not in seen:
            seen.add(u)
            srcs.append('<li id="source-%d">%s <a href="%s">familysearch.org</a></li>' % (len(seen), E(s["t"]), E(u)))
SRC_LI = "\n".join(srcs)

tpl = open(TPL, encoding="utf-8").read()
head = tpl[: tpl.index("<body>") + len("<body>")]
tail = tpl[tpl.index('<script id="family-explorer">'):]
head = head.replace('<html lang="&lt;report language tag&gt;" dir="&lt;ltr or rtl&gt;">', '<html lang="ru" dir="ltr">')
head = re.sub(r"<title>.*?</title>", "<title>Род Туров: отчёт по родству</title>", head, flags=re.S)

BODY = f"""
<a class="skip-link" href="#report-content">К тексту отчёта</a>
<div class="report-shell">
<div class="report-topline"><span>Черевачицкий приход · Кобринский уезд · исследование рода</span><span>Обновлено: {E(UPDATED)}</span></div>
<header class="report-header" id="top">
  <div class="report-intro">
    <p class="eyebrow">История рода по метрическим книгам</p>
    <h1><bdi dir="auto">Тур, Барташук, Босак, Копыл, Козел</bdi></h1>
    <p class="subtitle">Кто кому кем приходится в роду Валентина Тура: {len(PEOPLE)} человек, восемь колен, от Василия Тура из Песков до сегодняшнего дня.</p>
    <dl class="report-meta">
      <div><dt>Охват</dt><dd>1827–1915 по церковным книгам, далее по семейной памяти</dd></div>
      <div><dt>Источники</dt><dd>Метрические книги Гродненской губернии, плёнки 007765690, 007765700, 007765701</dd></div>
    </dl>
    <p class="report-note">В древе показаны только те, чья связь с Валентином прослеживается по записям. Ещё около 460 однофамильцев того же прихода лежат в основном каталоге: их родство не доказано.</p>
  </div>
  <figure class="family-tree"
    data-title="Род Туров"
    data-family="Семья" data-tree="Колена" data-time="Время" data-places="Места"
    data-overview="Все места" data-local="Вблизи" data-area="Шире" data-unplaced="Место не определено"
    data-modern="Современная география" data-schematic="Приблизительно · схема"
    data-kilometres="км" data-metres="м"
    data-records="Записи" data-groups="Линии" data-search="Поиск" data-report="Читать отчёт ↓"
    data-close="Закрыть" data-filter="Выберите линию, чтобы увидеть её людей и путь до Валентина."
    data-all="Все" data-query="Поиск по людям, событиям и источникам" data-empty="Ничего не найдено"
    data-evidence="Смотреть доказательство" data-reset="Сброс" data-in="Приблизить" data-out="Отдалить"
    data-year="События до" data-all-years="Все годы" data-play="Проиграть годы" data-pause="Пауза"
    data-history-back="Назад" data-history-forward="Вперёд"
    data-birth-years="Известные годы рождения в этом колене"
    aria-labelledby="tree-title" aria-describedby="tree-description">
    <div class="tree-heading"><h2 id="tree-title">Древо</h2><span>Сверху самые дальние предки, внизу Валентин</span></div>
{TREE_ROWS}
    <figcaption class="tree-caption" id="tree-description">Каждая карточка подписана тем, кем этот человек приходится Валентину. Цвет — линия рода, он нужен только для навигации и ничего не доказывает. Пунктирная рамка — связь не доказана документом.<span>Матери выведены по правилу: жена записанного отца считается матерью его детей, только если жена в книгах одна.</span></figcaption>
  </figure>
</header>
<nav class="report-nav" aria-label="Разделы отчёта"><a href="#findings">Находки</a><a href="#family-connections">Как мы родня</a><a href="#chronology">Хронология</a><a href="#sources">Источники</a></nav>
<main id="report-content">
<div class="lead" id="findings">
  <h2>Находки</h2>
  <ul>
{FIND}
  </ul>
</div>

<aside class="evidence-guide" aria-labelledby="evidence-guide-title">
  <h3 id="evidence-guide-title">Как читать пометки</h3>
  <div class="legend">
    <div><span class="tag ok">по документу</span> Связь прочитана в метрической книге, скан есть.</div>
    <div><span class="tag ok">подтверждено ДНК</span> Совпадение по тесту MyHeritage.</div>
    <div><span class="tag fam">семейная память</span> Со слов родни, документа пока нет.</div>
    <div><span class="tag maybe">гипотеза</span> Связь правдоподобна, но записью не доказана.</div>
    <div><span class="tag no">поправка</span> Прежняя версия оказалась неверной и исправлена.</div>
    <div><span class="tag no">не установлено</span> Записей не хватает.</div>
  </div>
</aside>

<h2 id="family-connections">Как мы родня</h2>
<div class="table-wrap" tabindex="0" role="region" aria-label="Таблица родства, при нехватке места прокручивается"><table>
  <thead><tr><th scope="col">Человек и кто он Валентину</th><th scope="col">На чём это держится</th><th scope="col">Пометка</th></tr></thead>
  <tbody>
{EVID}
  </tbody>
</table></div>
<p>Степень родства считается по графу: ищется ближайший общий предок, от него отсчитываются колена в обе стороны. Положение на схеме и возраст на расчёт не влияют.</p>

<h2 id="chronology">Хронология</h2>
<div class="table-wrap" tabindex="0" role="region" aria-label="Хронология, при нехватке места прокручивается"><table>
  <thead><tr><th scope="col">Год</th><th scope="col">Что было и где</th><th scope="col">Пометка</th></tr></thead>
  <tbody>
{TIME}
  </tbody>
</table></div>

<h2>Места</h2>
<div class="table-wrap" tabindex="0" role="region" aria-label="Таблица мест"><table>
  <thead><tr><th scope="col">Как записано в книгах</th><th scope="col">Тогда</th><th scope="col">Сегодня</th></tr></thead>
  <tbody>
    <tr><td>Пески</td><td>Кобринский уезд, Гродненская губерния, Прусская волость</td><td>Пески, Хидринский с/с, Кобринский р-н</td></tr>
    <tr><td>Перки</td><td>там же</td><td>Перки, Хидринский с/с</td></tr>
    <tr><td>Суховичи</td><td>там же</td><td>Суховчицы, Хидринский с/с, 11 км юго-западнее Кобрина</td></tr>
    <tr><td>Ходосы</td><td>там же</td><td>Ходосы, Жабинковский район</td></tr>
    <tr><td>Батчи, Черевачицы, Шиповичи, Огородники, Полятичи</td><td>там же</td><td>Батчинский с/с, Кобринский р-н</td></tr>
    <tr><td>Литвинки</td><td>там же</td><td>Литвинки, Батчинский с/с</td></tr>
    <tr><td>Рыковичи, Пружки, Столпово, Богуславичи, Голубица</td><td>там же</td><td>в современных списках Брестской области не значатся</td></tr>
  </tbody>
</table></div>

<h2 id="sources">Источники</h2>
<ol class="src">
{SRC_LI}
</ol>
<p class="small">Ни одна связь пока не подтверждена двумя независимыми источниками. Сведения о ныне живущих не публикуются.</p>

</main>
<footer class="report-footer"><span>Род Туров · Черевачицкий приход</span><a href="#top">Наверх ↑</a></footer>
</div>
<div id="place-maps" hidden>
<!-- offline map images -->
<!-- end offline map images -->
</div>
"""

open(OUT, "w", encoding="utf-8").write(head + BODY + tail)
print("report.html:", len(head + BODY + tail), "байт,", len(PEOPLE), "человек,", len(tl), "событий,", len(srcs), "источников")
