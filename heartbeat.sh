#!/bin/zsh
# Пульс: раз в минуту обновляет status.json и пушит, чтобы на сайте было видно живую работу.
cd /Users/valentinetur/Desktop/family/case-tur/site || exit 1
while true; do
  D=$(cat .doing 2>/dev/null || echo "работаю")
  N=$(( $(wc -l < ../search-log.csv) - 1 ))
  printf '{"ts":"%s","doing":%s,"searches":%d}\n' \
    "$(date '+%d.%m.%Y, %H:%M:%S')" \
    "$(python3 -c 'import json,sys;print(json.dumps(sys.argv[1]))' "$D")" \
    "$N" > status.json
  git add status.json .doing >/dev/null 2>&1
  git -c user.name="Valentin Tur" -c user.email="valentine.tur.it@gmail.com" \
      commit -q -m "пульс $(date '+%H:%M')" >/dev/null 2>&1
  git push -q origin main >/dev/null 2>&1
  sleep 60
done
