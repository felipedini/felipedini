#!/usr/bin/env bash
# Baixa os dados do perfil (inclui repositórios privados e TODAS as branches se o token tiver acesso).
# Saída em generator/data/: user.json, commits.jsonl, trees.jsonl. Nada de nome privado vai pro SVG.
set -euo pipefail
cd "$(dirname "$0")"
OWNER=felipedini
mkdir -p data
SINCE=$(date -u -d '1 year ago' +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || python -c "import datetime as d;print((d.datetime.utcnow()-d.timedelta(days=366)).strftime('%Y-%m-%dT%H:%M:%SZ'))")

gh api graphql -F query=@query.graphql > data/user.json

: > data/commits.jsonl
: > data/trees.jsonl
for line in $(gh repo list "$OWNER" -L 200 --source --json name,pushedAt,isEmpty,defaultBranchRef \
              --jq '.[] | select(.isEmpty | not) | "\(.name)|\(.defaultBranchRef.name)|\(.pushedAt)"'); do
  IFS='|' read -r r def pushed <<< "$line"
  for b in $(gh api --paginate "repos/$OWNER/$r/branches?per_page=100" --jq '.[].name' 2>/dev/null); do
    # commits de cada branch (o gen.py tira os repetidos pelo sha)
    if [[ "$pushed" > "$SINCE" ]]; then
      gh api --paginate "repos/$OWNER/$r/commits?sha=$b&since=$SINCE&per_page=100" \
        --jq ".[] | {s: .sha, d: .commit.author.date, l: (.author.login // \"\")}" >> data/commits.jsonl 2>/dev/null || true
    fi
    # arquivos de todas as branches (sem pastas de bibliotecas, ver gen.py)
    if true; then
      gh api "repos/$OWNER/$r/git/trees/$b?recursive=1" \
        --jq "{r: \"$r\", files: [.tree[] | select(.type == \"blob\") | [.path, .size]]}" >> data/trees.jsonl 2>/dev/null || true
    fi
  done
done
echo "commits: $(wc -l < data/commits.jsonl)  branches extras: $(wc -l < data/trees.jsonl)"
