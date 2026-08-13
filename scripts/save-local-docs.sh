#!/usr/bin/env bash
# scripts/save-local-docs.sh
#
# 把 docs/*.local.md 存进**只在私有仓存在**的 `private-docs` 分支。
#
# 为什么需要它：`main` 会一字不差地推到两个公开镜像，所以"私有仓有、镜像没有"这件事
# 在同一个分支上做不到。这些附录因此被 `.gitignore` 挡在 `main` 之外——代价是它们
# 只存在于一台机器上，没有历史、没有备份。`private-docs` 是个**孤儿分支**（与 main
# 没有共同祖先，因而不可能被误 merge 进去），专门给它们一个有历史的落点。
#
# 本脚本不碰工作区：全程用 git 底层命令拼对象，`git status` 前后一样。
#
# 用法：
#   bash scripts/save-local-docs.sh            # 存一版并推私有仓
#   bash scripts/save-local-docs.sh --no-push  # 只在本地提交，不推
#
# 取回（换机器 / 重装后）：
#   git fetch private private-docs:private-docs
#   git show private-docs:docs/PRD.local.md > docs/PRD.local.md

set -eu
set -o pipefail

cd "$(dirname "$0")/.."

BRANCH=private-docs
DEV_REMOTE=private
PUSH=1

for arg in "$@"; do
  case "$arg" in
    --no-push) PUSH=0 ;;
    -h|--help) sed -n '2,22p' "$0"; exit 0 ;;
    *) echo "unknown argument: $arg (see --help)" >&2; exit 2 ;;
  esac
done

shopt -s nullglob
files=(docs/*.local.md)
shopt -u nullglob

if [ ${#files[@]} -eq 0 ]; then
  echo "[save-local-docs] 没找到 docs/*.local.md，无事可做" >&2
  exit 0
fi

# 分支可能只在远端（新机器 clone 下来的情况）。
if ! git rev-parse --verify --quiet "$BRANCH" >/dev/null; then
  if git ls-remote --exit-code --heads "$DEV_REMOTE" "$BRANCH" >/dev/null 2>&1; then
    git fetch "$DEV_REMOTE" "$BRANCH:$BRANCH"
  else
    echo "[save-local-docs] $BRANCH 分支不存在（本地和 $DEV_REMOTE 都没有）。" >&2
    echo "  它应当由首次建立时的提交创建；这里不自动新建，避免把孤儿分支建重。" >&2
    exit 1
  fi
fi

# README 说明分支的用途，沿用分支上已有的那份。
readme_blob="$(git rev-parse "$BRANCH:README.md")"

entries=""
for f in "${files[@]}"; do
  blob="$(git hash-object -w "$f")"
  entries="${entries}100644 blob ${blob}	$(basename "$f")
"
  echo "  + $f"
done

docs_tree="$(printf '%s' "$entries" | git mktree)"
root_tree="$(printf '040000 tree %s\tdocs\n100644 blob %s\tREADME.md\n' "$docs_tree" "$readme_blob" | git mktree)"

if [ "$root_tree" = "$(git rev-parse "$BRANCH^{tree}")" ]; then
  echo "[save-local-docs] 内容与 $BRANCH 顶端相同，跳过提交"
  exit 0
fi

commit="$(git commit-tree "$root_tree" -p "$BRANCH" -m "docs: update private appendix")"
git update-ref "refs/heads/$BRANCH" "$commit"
echo "[save-local-docs] $BRANCH → $(git rev-parse --short "$commit")"

if [ "$PUSH" -eq 1 ]; then
  git push "$DEV_REMOTE" "$BRANCH:$BRANCH"
else
  echo "[save-local-docs] 未推送（--no-push）。手动推：git push $DEV_REMOTE $BRANCH"
fi
