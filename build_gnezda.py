# -*- coding: utf-8 -*-
import json, html, collections, io
F=json.load(open('/private/tmp/claude-501/s/945722840131/scratchpad/tur_fathers.json'))
import re
def root(p): return re.sub(r'(ов|ев|ин|иев|ьев)$','',p)
g=collections.defaultdict(list)
for k,v in F.items():
    given,patr=k.split(' ',1)
    yrs=sorted(x[1] for x in v if x[1])
    g[root(patr)].append((given,patr,len(v),yrs[0] if yrs else '',yrs[-1] if yrs else ''))
NOTE={
 'Васил':('НАША ВЕТКА','Григорий Васильевич Тур — прямой предок Валентина, отец Саввы, родившегося 5 декабря 1860 года. Рядом в тех же книгах стоят Трофим Васильевич и Фома Васильевич. Одно отчество, один приход, одно поколение — похоже, это братья нашего Григория, то есть сыновья Василия Тура. Доказательства пока нет: нужны их собственные метрики рождения или венчания, где назван отец. ПОПРАВКА 31 ДЕКАБРЯ: Поликарп Васильевич, который сначала попал в этот же двор, сюда НЕ относится. Прочитан скан его венчания 19 мая 1913 года — он «деревни Шиповичъ крестьянинъ», то есть из шиповичского гнезда Туров, а не из Песок. Его отец Василий — другой Василий, родившийся около 1860-х.'),
 'Григор':('ДВОР МИРОНА','Мирон Григорьевич Тур из Песок, умерший в 1867 году, стоит здесь не один: в тех же книгах Никита Григорьевич и Фёдор Григорьевич. Значит, у Григория, родившегося где-то в 1780-х, было не меньше трёх сыновей. Это НЕ наш Григорий Васильевич — тот на полвека моложе.'),
 'Пантелеимон':('ДВОР ПАНТЕЛЕЙМОНА','Василий и Григорий Пантелеймоновичи — сыновья Пантелея Никитича Тура, который сам записан в книгах 1855 года. А рядом Иван Никитич: похоже, брат Пантелея. Эта ветка тянется от Никиты, родившегося около 1780 года.'),
 'Трофим':('ЗАГАДКА','Осип (он же Иосиф) Трофимович Тур — самый частый в книгах 1854-1868 годов, восемь записей. Соблазнительно сделать его сыном Трофима Васильевича, брата нашего Григория. Но Трофим Васильевич венчался только в 1842 году, а Осип к 1854-му уже имел детей. Либо у Трофима был более ранний брак, либо Трофимов было двое. Не домысливаю.'),
 'Конон':('ЧЕРЕДОВАНИЕ ИМЁН','Конон Дамянович и Дамян Кононович в одних и тех же книгах — классическое крестьянское чередование: дед, внук, снова дед. Такие пары легко спутать, поэтому они держатся порознь.'),
 'Демян':('ЧЕРЕДОВАНИЕ ИМЁН','То же чередование Конон-Дамян, записанное другим писарем.'),
}
rows=[]
for gr,ch in sorted(g.items(), key=lambda x:(-len(x[1]), x[0])):
    tag,note=NOTE.get(gr,('',''))
    kids=''.join('<tr><td class="n">%s</td><td class="p">%s</td><td class="c">%d</td><td class="y">%s</td></tr>'%(
        html.escape(a),html.escape(b),c,(d+'–'+e) if d else '—') for a,b,c,d,e in sorted(ch))
    rows.append('''<div class="nest%s">
 <h3>%s<span class="cnt">сыновей в книгах: %d</span>%s</h3>
 %s
 <table><thead><tr><th>имя</th><th>отчество, как записано</th><th>записей</th><th>годы</th></tr></thead><tbody>%s</tbody></table>
</div>'''%(' hot' if tag else '', 'Предок по имени '+html.escape(gr), len(ch),
   ('<span class="tag">'+html.escape(tag)+'</span>') if tag else '',
   ('<p>'+html.escape(note)+'</p>') if note else '', kids))
single=[c for gr,ch in g.items() if len(ch)==1 for c in ch]
sr=''.join('<tr><td class="n">%s</td><td class="p">%s</td><td class="c">%d</td><td class="y">%s</td></tr>'%(
    html.escape(a),html.escape(b),c,(d+'–'+e) if d else '—') for a,b,c,d,e in sorted(single))
HTML='''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Гнёзда Туров Черевачицкого прихода</title>
<link rel="stylesheet" href="style.css">
<style>
.nest{border:1px solid var(--line);border-radius:12px;padding:4px 20px 16px;margin:18px 0;max-width:72ch}
.nest.hot{border-color:#8a6d3b;background:rgba(214,178,92,.06)}
.nest h3{font:600 16px/1.4 Georgia,serif;margin:16px 0 6px}
.nest p{font-size:14.5px;line-height:1.7;color:#4a4740}
.cnt{font:400 12px ui-sans-serif,sans-serif;color:var(--mut);margin-left:10px}
.tag{display:inline-block;font:600 11px ui-sans-serif,sans-serif;letter-spacing:.08em;
 background:#8a6d3b;color:#fff;border-radius:4px;padding:2px 7px;margin-left:10px;vertical-align:2px}
.nest table{width:100%;border-collapse:collapse;margin-top:10px;font-size:13.5px}
.nest th{text-align:left;font:600 11px ui-sans-serif,sans-serif;letter-spacing:.07em;
 color:var(--mut);border-bottom:1px solid var(--line);padding:4px 8px 4px 0}
.nest td{padding:4px 8px 4px 0;border-bottom:1px solid rgba(0,0,0,.05)}
td.n{font-weight:600} td.p,td.y{color:#5a564e} td.c{text-align:right;width:62px;color:var(--mut)}
</style></head><body>
<nav><a href="index.html">&larr; Древо и находки</a> <a href="istoriya.html">История родов</a>
<a href="report.html">Проводник по родству</a> <a href="sverka.html">Сверка доказательств</a></nav>
<main>
<h1>Гнёзда Туров</h1>
<p class="kicker">Тур в Черевачицком приходе — фамилия массовая, и по ней одной родства не докажешь.
Зато отчество выдаёт деда. Я собрал из метрических книг 1842–1915 годов всех мужчин по фамилии Тур,
которые записаны как отцы, и разложил их по отчествам: кто с кем делит деда. Получилось DVOROV дворов.
Ниже — карта. Совпадение отчества само по себе родства не доказывает, поэтому ни одна из этих связок
в древо не перенесена, кроме тех, где есть запись.</p>
NESTS
<h2>Дворы, от которых пока по одному сыну</h2>
<p class="kicker">Эти отчества в книгах встретились однажды. Либо двор был маленький,
либо остальные записи приходятся на пропуск 1869–1897 годов, по которому книг не сохранилось.</p>
<div class="nest"><table><thead><tr><th>имя</th><th>отчество</th><th>записей</th><th>годы</th></tr></thead><tbody>SINGLES</tbody></table></div>
<p class="upd">Собрано из указателя FamilySearch по плёнкам 007765690, 007765700 и 007765701.
Отчества приведены ровно так, как их записал писарь: «Григориев» и «Григорьев» — один человек, но две руки.</p>
</main></body></html>'''
HTML=(HTML.replace('DVOROV',str(len(g)))
          .replace('NESTS',''.join(rows))
          .replace('SINGLES',sr))
io.open('gnezda.html','w',encoding='utf-8').write(HTML)
print('gnezda.html:',len(HTML),'байт |',len(g),'дворов |',sum(len(v) for v in g.values()),'отцов')
