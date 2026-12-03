#!/usr/bin/env bash
# Publish the Markdown files in wiki/ to the repository wiki.
#
# GitHub wikis are a separate git repository. The first page must be created
# once from the web interface; after that this script can replace all pages.

set -euo pipefail

owner="albi9702"
repo="assetlens"
source_dir="$(cd "$(dirname "$0")/../wiki" && pwd)"
workdir="$(mktemp -d)"
trap 'rm -rf "$workdir"' EXIT

if ! git clone "https://github.com/${owner}/${repo}.wiki.git" "${workdir}/wiki" 2>/dev/null; then
  cat >&2 <<EOF
The wiki repository does not exist yet.
Open https://github.com/${owner}/${repo}/wiki once, create the first page
(any title is fine), then run this script again. It will replace that page.
EOF
  exit 1
fi

find "${workdir}/wiki" -maxdepth 1 -name '*.md' -delete
cp "${source_dir}"/*.md "${workdir}/wiki/"

cd "${workdir}/wiki"
git add -A
if git diff --cached --quiet; then
  echo "Wiki already up to date."
  exit 0
fi

git -c user.name="Alberto" -c user.email="albi9702@users.noreply.github.com" \
  commit -m "docs: publish the project wiki"
git push origin HEAD

echo "Published: https://github.com/${owner}/${repo}/wiki"
