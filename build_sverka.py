#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Страница сверки: что именно изменилось в реестрах 31 декабря 2026 года."""
import csv, html, os

CASE = "/Users/valentinetur/Desktop/family/case-tur"
BAK  = "/private/tmp/claude-501/s/945722840131/scratchpad"
OUT  = os.path.join(CASE, "site", "sverka.html")
E = lambda s: html.escape(str(s or ""))

def load(path, key):
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        out.setdefault(r[key], []).append(r)
    return out

CB = load(BAK + "/claims.bak.csv", "claim_id")
CN = load(CASE + "/claims-register.csv", "claim_id")
RB = load(BAK + "/rel.bak.csv", "relationship_id")
RN = load(CASE + "/relationship-register.csv", "relationship_id")
ART = {r["artifact_id"]: r for r in csv.DictReader(open(CASE + "/artifact-register.csv", encoding="utf-8"))}
PER = {r["person_id"]: r for r in csv.DictReader(open(CASE + "/person-register.csv", encoding="utf-8"))}

RUS = {"corroborated": "подтверждено", "single-source": "один источник",
       "hypothesis": "гипотеза", "unresolved": "не разрешено",
       "contradicted": "опровергнуто", "strongly-corroborated": "твёрдо подтверждено",
       "open-conflict": "open-conflict (такого статуса в шкале нет)"}
CLS = {"corroborated": "ok", "strongly-corroborated": "ok", "single-source": "one",
       "hypothesis": "hyp", "unresolved": "no", "contradicted": "no", "open-conflict": "no"}

GRP_WHY = {
 "G-PARISH-CHEREVACHITSY": "Метрические книги Черевачицкой церкви и указатель FamilySearch по ним. Указатель сделан ПО ЭТИМ ЖЕ книгам, поэтому он не второй источник, а пересказ первого.",
 "G-CAMO-BOSAK-BROTHERS": "База «Память народа» — производная от документов ЦАМО. Пять братьев, найденных в одной базе, это одна цепочка, а не пять.",
 "G-FAMILY-TESTIMONY": "Семейное свидетельство Валентина.",
 "G-MH-TREE": "Дерево и GEDCOM с MyHeritage — составлены родственниками, то есть та же семейная цепочка.",
 "G-DNA-MH": "Тест ДНК. Единственное, что проверяет родство независимо от бумаг и от семейной памяти.",
}

def grp_list(s):
    return [x.strip() for x in (s or "").replace(",", ";").split(";") if x.strip()]

def badge(st):
    return '<span class="st %s">%s</span>' % (CLS.get(st, "hyp"), E(RUS.get(st, st)))

def arts_html(ids):
    out = []
    for a in grp_list(ids):
        r = ART.get(a)
        if r:
            out.append('<span class="art" title="%s">%s · %s</span>'
                       % (E((r.get("source_title") or "")[:160]), E(a), E(r.get("independence_group") or "без группы")))
        else:
            out.append('<span class="art">%s</span>' % E(a))
    return " ".join(out) or '<span class="art none">артефактов не указано</span>'

RANK={'contradicted':0,'unresolved':1,'hypothesis':2,'single-source':3,'corroborated':4,'strongly-corroborated':5}
rows_c, down_c, soft_c, up_c = [], 0, 0, 0
for cid in sorted(set(CB) | set(CN)):
    o = CB.get(cid, [None])[0]
    n = CN.get(cid, [None])[0]
    if not (o and n):
        continue
    st_ch = o["status"] != n["status"]
    cf_ch = o["confidence"] != n["confidence"]
    if not (st_ch or cf_ch):
        continue
    hard = o["status"] == "corroborated" and n["status"] == "single-source"
    rose = RANK.get(n["status"], 2) > RANK.get(o["status"], 2)
    if hard: down_c += 1
    elif rose: up_c += 1
    elif st_ch: soft_c += 1
    groups = grp_list(n.get("supporting_independence_groups"))
    why = "<br>".join("<b>%s</b> — %s" % (E(g), E(GRP_WHY.get(g, "группа независимости источника"))) for g in groups) \
          or "Ни один артефакт не подпирает заявленные группы: утверждение осталось без доказательной базы."
    rows_c.append(f"""
<tr class="{'hard' if hard else ('up' if rose else '')}">
 <td class="id">{E(cid)}</td>
 <td class="txt">{E((n.get('claim_text') or '')[:400])}</td>
 <td class="was">{badge(o['status'])}{'<div class="cf">уверенность: ' + E(o['confidence']) + '</div>' if o['confidence'] else ''}</td>
 <td class="arr">&rarr;</td>
 <td class="now">{badge(n['status'])}{'<div class="cf">уверенность: ' + E(n['confidence']) + '</div>' if n['confidence'] else ''}</td>
 <td class="why"><div class="arts">{arts_html(n.get('artifact_ids'))}</div><div class="g">{why}</div></td>
</tr>""")

rows_r, down_r, up_r = [], 0, 0
for rid in sorted(set(RB) & set(RN)):
    o, n = RB[rid][0], RN[rid][0]
    if o["status"] == n["status"] and o["confidence"] == n["confidence"]:
        continue
    hard = o["status"] == "corroborated" and n["status"] == "single-source"
    rose = RANK.get(n["status"], 2) > RANK.get(o["status"], 2)
    if hard: down_r += 1
    elif rose: up_r += 1
    a = PER.get(o.get("person_a_id"), {}).get("preferred_label", o.get("person_a_id"))
    b = PER.get(o.get("person_b_id"), {}).get("preferred_label", o.get("person_b_id"))
    groups = grp_list(n.get("independence_groups"))
    why = "<br>".join("<b>%s</b> — %s" % (E(g), E(GRP_WHY.get(g, "группа независимости источника"))) for g in groups) \
          or "Доказательная база не подпирает ни одной заявленной группы."
    rows_r.append(f"""
<tr class="{'hard' if hard else ('up' if rose else '')}">
 <td class="id">{E(rid)}</td>
 <td class="txt">{E(a)} <span class="rel">&mdash; {E(o.get('relationship_type'))} &mdash;</span> {E(b)}</td>
 <td class="was">{badge(o['status'])}{'<div class="cf">уверенность: ' + E(o['confidence']) + '</div>' if o['confidence'] else ''}</td>
 <td class="arr">&rarr;</td>
 <td class="now">{badge(n['status'])}{'<div class="cf">уверенность: ' + E(n['confidence']) + '</div>' if n['confidence'] else ''}</td>
 <td class="why"><div class="arts">{arts_html(n.get('supporting_artifact_ids'))}</div><div class="g">{why}</div></td>
</tr>""")

now_ok = sum(1 for v in CN.values() if v[0]["status"] == "corroborated")
was_ok = sum(1 for v in CB.values() if v[0]["status"] == "corroborated")
now_rok = sum(1 for v in RN.values() if v[0]["status"] == "corroborated")
was_rok = sum(1 for v in RB.values() if v[0]["status"] == "corroborated")

PAGE = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Сверка доказательств, 31 декабря 2026</title>
<link rel="stylesheet" href="style.css">
<style>
.sv{{max-width:1180px;margin:0 auto;padding:0 20px 60px}}
.num{{display:flex;gap:26px;flex-wrap:wrap;margin:22px 0 30px}}
.num .b{{border:1.5px solid var(--line);border-radius:12px;padding:14px 20px;background:var(--card);min-width:190px}}
.num .big{{font:700 30px/1.1 Georgia,serif}}
.num .big i{{font-style:normal;color:#a33}}
.num .lab{{font-size:12.5px;color:var(--mut);margin-top:4px}}
.wrap{{overflow-x:auto;margin:14px 0 34px;border:1px solid var(--line);border-radius:10px}}
table.sv{{width:100%;min-width:1020px;border-collapse:collapse;font-size:14px;table-layout:fixed}}
table.sv col.c1{{width:72px}} table.sv col.c2{{width:300px}} table.sv col.c3{{width:150px}}
table.sv col.c4{{width:34px}} table.sv col.c5{{width:150px}} table.sv col.c6{{width:auto}}
table.sv th{{text-align:left;font:600 12px/1.4 ui-sans-serif,sans-serif;color:var(--mut);
 border-bottom:1.5px solid var(--line);padding:8px 10px;vertical-align:bottom}}
table.sv td{{border-bottom:1px solid var(--line);padding:11px 10px;vertical-align:top}}
tr.hard{{background:rgba(192,57,43,.045)}}
tr.up{{background:rgba(40,93,57,.055)}}
td.id{{font:600 12px ui-monospace,monospace;color:var(--mut);white-space:nowrap}}
td.txt{{line-height:1.5;overflow-wrap:break-word}}
td.arr{{color:var(--mut);text-align:center}}
td.was,td.now{{white-space:nowrap}}
.st{{display:inline-block;border-radius:6px;padding:2px 8px;font-size:12.5px;font-weight:600}}
.st.ok{{background:#eaf2e9;color:#285d39}}
.st.one{{background:#faf0d9;color:#725011}}
.st.hyp{{background:#eef1f4;color:#48525c}}
.st.no{{background:#f8e9e7;color:#842f34}}
.cf{{font-size:11px;color:var(--mut);margin-top:3px}}
.rel{{color:var(--mut);font-size:12px}}
.arts{{margin-bottom:5px}}
.art{{display:inline-block;font:600 11px ui-monospace,monospace;background:var(--othbg);
 border:1px solid var(--line);border-radius:5px;padding:1px 6px;margin:0 4px 3px 0}}
.art.none{{color:#a33;background:#f8e9e7}}
.g{{font-size:12px;color:var(--mut);line-height:1.5}}
.err{{border:1.5px solid #c0392b;border-radius:12px;background:rgba(192,57,43,.045);
 padding:4px 22px 14px;margin:24px 0 10px;max-width:78ch}}
.err h3{{font:600 16px/1.4 Georgia,serif;color:#842f34;margin:16px 0 8px}}
.err p{{font-size:14.5px;line-height:1.7;margin:9px 0}}
.kicker{{border-left:3px solid var(--accent,#8a6d3b);padding:4px 0 4px 16px;margin:18px 0 10px;
 font-size:15.5px;line-height:1.65;max-width:70ch}}
</style>
</head>
<body>
<nav><a href="index.html">&larr; Древо и находки</a>
<a href="istoriya.html">История родов</a><a href="report.html">Проводник по родству</a></nav>
<main class="sv">
<h1>Сверка доказательств</h1>
<p class="kicker">31 декабря 2026 года дело прогнано через проверку доказательств из протокола
<code>ex-ussr-kinship-research</code>. Проверка считает не слова, а цепочки источников. Сверка прошла
в два захода, и первый был сделан неправильно — об этом ниже честно.</p>

<div class="err">
<h3>Первый заход был ошибкой, и вот в чём</h3>
<p>Правило «подтверждено = две независимые цепочки» я применил механически, ко всему подряд. В итоге
под сомнение попали вещи, которые сомнения не вызывают: что Александра Афанасьевна — бабушка Валентина,
что дед с бабкой были женаты, что мать Валентина — его мать. Это абсурд, и Валентин на него указал.</p>
<p>Причина ошибки оказалась в разметке, а не в правиле. <b>Прямого свидетельства Валентина в деле вообще
не было записано как источник.</b> Он знает эту родню лично — застал деда Панаса живым, помнит его
повреждённую руку, — но в реестре артефактов такой записи не существовало. Поэтому вся близкая семья
висела на одном только дереве MyHeritage и выглядела как непроверенная гипотеза.</p>
<p>Вторая ошибка: архив VEHA с семейными фотографиями был помечен как «семейная память». Это неверно.
<b>Фотоархив — самостоятельный источник:</b> снимки сделаны в момент события и от церковных книг
не зависят. Свадебное фото 1954 года — это прямое свидетельство о браке Павла Константиновича
и Александры Афанасьевны, а не чей-то рассказ о нём.</p>
<p>Исправлено: показание очевидца внесено артефактом <code>A-0030</code>, архиву VEHA возвращена
своя группа <code>G-VEHA-PHOTO</code>. После этого близкая родня встала как <b>подтверждённая</b> —
по двум независимым цепочкам, как и положено. Понижения остались только там, где они по делу:
в приходских записях XIX века, где кроме книг Черевачицкой церкви опереться действительно не на что.</p>
</div>

<div class="num">
  <div class="b"><div class="big">{was_ok} &rarr; <i>{now_ok}</i></div><div class="lab">подтверждённых утверждений</div></div>
  <div class="b"><div class="big">{was_rok} &rarr; <i>{now_rok}</i></div><div class="lab">подтверждённых родственных связей</div></div>
  <div class="b"><div class="big">{down_c}</div><div class="lab">утверждений понижено до «один источник»: в приходских книгах второй цепочки нет</div></div>
  <div class="b"><div class="big">{down_r}</div><div class="lab">связей понижено до «один источник»</div></div>
  <div class="b"><div class="big" style="color:#285d39">{up_c + up_r}</div><div class="lab">строк, наоборот, поднято: показание очевидца и фотоархив вернули им доказательную базу</div></div>
</div>

<h2>Что осталось понижено и почему</h2>
<p class="kicker"><b>Главная причина одна.</b> Метрическая книга Черевачицкой церкви и указатель
FamilySearch по ней — это НЕ два источника. Указатель сделан по той же книге: если в книге ошибка,
она же будет в указателе. Раньше они считались независимыми, и каждая такая пара давала фальшивое
«подтверждено». То же с «Памятью народа»: пять братьев, найденных в одной базе, — одна цепочка,
а не пять. Статус «подтверждено» по протоколу требует двух цепочек, которые могут ошибиться
по отдельности.</p>

<h2>Утверждения</h2>
<div class="wrap"><table class="sv">
<colgroup><col class="c1"><col class="c2"><col class="c3"><col class="c4"><col class="c5"><col class="c6"></colgroup>
<thead><tr><th>ID</th><th>Что утверждалось</th><th>Было</th><th></th><th>Стало</th><th>На чём стоит теперь</th></tr></thead>
<tbody>
{''.join(rows_c)}
</tbody></table></div>

<h2>Родственные связи</h2>
<div class="wrap"><table class="sv">
<colgroup><col class="c1"><col class="c2"><col class="c3"><col class="c4"><col class="c5"><col class="c6"></colgroup>
<thead><tr><th>ID</th><th>Связь</th><th>Было</th><th></th><th>Стало</th><th>На чём стоит теперь</th></tr></thead>
<tbody>
{''.join(rows_r)}
</tbody></table></div>

<p class="kicker"><b>Что из этого следует.</b> Понижение — не потеря находок. Все люди, даты и записи
остались на месте, ни одна строка метрики не отменена. Изменилась только честность подписи под ними.
Почти всё, что мы знаем о приходе, держится на одном источнике — книгах Черевачицкой церкви, и пока
не придёт ответ из НИАБ или не найдутся ревизские сказки и исповедные ведомости, второй цепочки
взять неоткуда. Единственное исключение — ДНК: совпадение 184,8 сМ проверяет родство независимо
от любых бумаг, и только поэтому вывод про «дядю Колю» остаётся подтверждённым по праву.</p>
</main>
</body></html>
"""
open(OUT, "w", encoding="utf-8").write(PAGE)
print("sverka.html:", len(PAGE), "байт |", down_c, "утверждений и", down_r, "связей понижено |",
      len(rows_c), "строк в первой таблице,", len(rows_r), "во второй")
