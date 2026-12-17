#!/usr/bin/env bash
# Baixa os dados do perfil (inclui repositórios privados se o token do gh tiver acesso).
# Saída: generator/data/user.json e generator/data/commits.jsonl (só datas e autor, nada de nomes privados vai pro SVG).
set -euo pipefail
cd "$(dirname "$0")"
OWNER=felipedini
mkdir -p data
SINCE=$(date -u -d '1 year ago' +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || python -c "import datetime as d;print((d.datetime.utcnow()-d.timedelta(days=366)).strftime('%Y-%m-%dT%H:%M:%SZ'))")

gh api graphql -F query=@query.graphql > data/user.json

: > data/commits.jsonl
for r in $(gh repo list "$OWNER" -L 200 --source --json name,pushedAt,isEmpty \
           --jq ".[] | select(.isEmpty | not) | select(.pushedAt > \"$SINCE\") | .name"); do
  gh api --paginate "repos/$OWNER/$r/commits?since=$SINCE&per_page=100" \
    --jq '.[] | {d: .commit.author.date, l: (.author.login // "")}' >> data/commits.jsonl 2>/dev/null || true
done
echo "commits baixados: $(wc -l < data/commits.jsonl)"
