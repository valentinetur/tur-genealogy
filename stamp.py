#!/usr/bin/env python3
"""Проставляет версию у data.js во всех страницах, чтобы браузер не брал старый файл из кеша."""
import re, hashlib, pathlib, sys
root = pathlib.Path(__file__).parent
ver = hashlib.sha1((root/'data.js').read_bytes()).hexdigest()[:10]
changed = []
for f in root.glob('*.html'):
    t = f.read_text(encoding='utf-8')
    n = re.sub(r'(src=")data\.js(\?v=[0-9a-f]+)?(")', r'\g<1>data.js?v=' + ver + r'\g<3>', t)
    if n != t:
        f.write_text(n, encoding='utf-8'); changed.append(f.name)
print('версия data.js:', ver, '| обновлено страниц:', len(changed), changed)
