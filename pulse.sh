#!/bin/zsh
# Один удар пульса: записать, чем занят, и опубликовать. Вызывается вручную на каждом шаге.
cd /Users/valentinetur/Desktop/family/case-tur/site || exit 1
D="$1"
N=$(( $(wc -l < ../search-log.csv) - 1 ))
printf '{"ts":"%s","doing":%s,"searches":%d}\n' \
  "$(date '+%d.%m.%Y, %H:%M:%S')" \
  "$(python3 -c 'import json,sys;print(json.dumps(sys.argv[1]))' "$D")" \
  "$N" > status.json
git add status.json >/dev/null 2>&1
git -c user.name="Valentin Tur" -c user.email="valentine.tur.it@gmail.com" \
    commit -q -m "пульс: $D" >/dev/null 2>&1
git push -q origin main >/dev/null 2>&1
echo "пульс: $D"
