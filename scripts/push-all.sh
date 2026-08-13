#!/usr/bin/env bash
# scripts/push-all.sh
#
# 拓扑（2026-08-11 起）：
#   private → GitHub 私有仓，**主仓库**。日常所有分支推这里，main 直推。
#   origin  → GitHub 公开仓，**单向发布镜像**，只收 main。
#   gitee   → Gitee 公开仓，同上；国内 registry 入口，访问比 GitHub 快得多。
#
# 为什么这么分：这个仓库开源，而它的文档要引用下游私有项目做论证。私有仓在前面挡一道，
# 让「写完就推」和「对外公开」变成两个动作。公开仓的 Ruleset 只留「禁删分支 + 禁
# force-push」两条防意外，不再强制 PR —— 真正的门禁在推送之前（validate.py + pre-push
# hook），而不是在公开仓的 PR 页面上。
#
# 用法：
#   bash scripts/push-all.sh               # 推当前分支到 private；在 main 上则顺带发布
#   bash scripts/push-all.sh --no-publish   # 只推 private，不发布（main 上也不发）
#   bash scripts/push-all.sh --publish      # 强制发布当前分支的 main（非 main 分支不允许）
#
# 发布的是本地 main，不是当前分支：镜像上只应存在 main 一个分支。

set -u
set -o pipefail

cd "$(dirname "$0")/.."

BRANCH="$(git rev-parse --abbrev-ref HEAD)"
SHA="$(git rev-parse --short HEAD)"
DEV_REMOTE=private
PUBLISH_REMOTES=(origin gitee)
PUBLISH_BRANCH=main
PUSH_TIMEOUT_SECONDS="${PUSH_TIMEOUT_SECONDS:-30}"
PUSH_RETRIES="${PUSH_RETRIES:-3}"
PUSH_RETRY_BACKOFF_SECONDS="${PUSH_RETRY_BACKOFF_SECONDS:-5}"
FAILED=()

PUBLISH_MODE=auto
for arg in "$@"; do
  case "$arg" in
    --no-publish) PUBLISH_MODE=never ;;
    --publish)    PUBLISH_MODE=force ;;
    -h|--help)    sed -n '2,22p' "$0"; exit 0 ;;
    *) echo "unknown argument: $arg (see --help)" >&2; exit 2 ;;
  esac
done

# 自动化脚本不能卡在交互式凭据提示；失败后进入总结区给修复建议。
export GIT_TERMINAL_PROMPT=0
export GCM_INTERACTIVE=never

mark_failed() {
  local item="$1"
  local existing=""

  for existing in "${FAILED[@]}"; do
    if [ "$existing" = "$item" ]; then
      return 0
    fi
  done

  FAILED+=("$item")
}

# GitHub / Gitee 经代理出口时偶发 TLS 握手挂死，重试比失败有用。
push_with_retry() {
  local remote="$1"
  local refspec="$2"
  local attempt=1
  local backoff=0

  while [ "$attempt" -le "$PUSH_RETRIES" ]; do
    if [ "$attempt" -gt 1 ]; then
      echo "    [$remote] 重试 $attempt/$PUSH_RETRIES..."
    fi
    if command -v timeout >/dev/null 2>&1; then
      timeout "$PUSH_TIMEOUT_SECONDS" git push "$remote" "$refspec" && return 0
    else
      git push "$remote" "$refspec" && return 0
    fi
    if [ "$attempt" -lt "$PUSH_RETRIES" ]; then
      backoff=$((attempt * PUSH_RETRY_BACKOFF_SECONDS))
      echo "    [$remote] push 失败，${backoff}s 后重试"
      sleep "$backoff"
    fi
    attempt=$((attempt + 1))
  done
  return 1
}

echo "==> Branch: $BRANCH @ $SHA"
echo ""

# ----- 1. 前置 validate（fail fast） -----
# 这是唯一一道内容门禁了。公开镜像不再强制 PR，所以推之前没跑过 validate.py
# 就等于没人拦 —— 公开仓的 CI 是事后校验，不是闸门。
echo "==> Running scripts/validate.py..."
if ! python scripts/validate.py; then
  echo "" >&2
  echo "[push-all] validate.py 失败。先修好上面的问题再 push。" >&2
  exit 2
fi
echo ""

# ----- 2. 推当前分支到私有主仓库 -----
echo "==> git push $DEV_REMOTE $BRANCH"
if push_with_retry "$DEV_REMOTE" "$BRANCH"; then
  echo "    [$DEV_REMOTE] OK"
else
  echo "    [$DEV_REMOTE] FAILED"
  mark_failed "$DEV_REMOTE"
fi
echo ""

# ----- 3. 发布到公开镜像 -----
should_publish=0
case "$PUBLISH_MODE" in
  never)
    echo "==> 跳过发布（--no-publish）"
    echo ""
    ;;
  force)
    if [ "$BRANCH" != "$PUBLISH_BRANCH" ]; then
      echo "==> 拒绝发布：--publish 只能在 $PUBLISH_BRANCH 上用（当前 $BRANCH）"
      echo "    镜像上只应存在 $PUBLISH_BRANCH 一个分支。"
      echo ""
      mark_failed "publish(分支不对)"
    else
      should_publish=1
    fi
    ;;
  auto)
    if [ "$BRANCH" = "$PUBLISH_BRANCH" ]; then
      should_publish=1
    else
      echo "==> 不发布：当前在 $BRANCH，不是 $PUBLISH_BRANCH"
      echo "    特性分支只进私有仓。合到 $PUBLISH_BRANCH 后再跑一次本脚本即可发布。"
      echo ""
    fi
    ;;
esac

if [ "$should_publish" -eq 1 ]; then
  # 发布前最后一道闸：本地附录（docs/*.local.md）只该活在 private-docs 孤儿分支上。
  # 它们平时靠 .gitignore 挡着，但 `git add -f` 一次就能绕过去，而绕过去的后果是
  # 下游私有项目的清单进公开镜像 —— 那是删不干净的（镜像会被缓存和索引）。
  LEAKED="$(git ls-tree -r --name-only "$PUBLISH_BRANCH" | grep -E '\.local\.md$' || true)"
  if [ -n "$LEAKED" ]; then
    echo "==> 拒绝发布：$PUBLISH_BRANCH 的树里有本地附录文件"
    echo "$LEAKED" | sed 's/^/      /'
    echo "    这些只能存在于 private-docs 分支（见 scripts/save-local-docs.sh）。"
    echo "    先把它们从 $PUBLISH_BRANCH 的历史里去掉再发布。"
    echo ""
    mark_failed "publish(本地附录进了 $PUBLISH_BRANCH)"
    should_publish=0
  fi
fi

if [ "$should_publish" -eq 1 ]; then
  echo "==> 发布 $PUBLISH_BRANCH 到公开镜像：${PUBLISH_REMOTES[*]}"
  echo "    ⚠️  这一步内容对外公开。私有仓库名、内网地址、现场数据都不该在里面"
  echo "        （validate.py §8b 扫过已登记的名字，但它只认登记过的）。"
  for remote in "${PUBLISH_REMOTES[@]}"; do
    echo "    [$remote] push $PUBLISH_BRANCH..."
    if push_with_retry "$remote" "$PUBLISH_BRANCH:$PUBLISH_BRANCH"; then
      echo "    [$remote] OK"
    else
      echo "    [$remote] FAILED"
      mark_failed "$remote"
    fi
  done
  echo ""
fi

# ----- 4. 拓扑一致性复核 -----
# 推送成功 ≠ 拓扑正确：两个镜像可能停在不同 commit（下游按哪个 registry URL 拉
# 会拿到不同的 spec），或者某个镜像上有私有仓没有的东西。
echo "==> 复核拓扑一致性"
if ! python scripts/check_remote_sync.py --dev-remote "$DEV_REMOTE"; then
  mark_failed "topology"
fi
echo ""

# ----- 5. 总结 -----
if [ ${#FAILED[@]} -eq 0 ]; then
  echo "==> 完成 ($(git rev-parse --short HEAD))"
  exit 0
fi

echo "==================================================="
echo "  ${#FAILED[@]} 项没成功：${FAILED[*]}"
echo "==================================================="
echo ""

for item in "${FAILED[@]}"; do
  case "$item" in
    private)
      echo "  [private / GitHub 私有主仓库]"
      echo "    - 这是主仓库，推不上去等于本次工作只存在于这台机器"
      echo "    - 检查本机代理（参数见 docs/proxy-init.local.md）与 gh auth status"
      echo "    - 重试：git push private $BRANCH"
      ;;
    origin)
      echo "  [origin / GitHub 公开镜像]"
      echo "    - 代理没开 / 认证过期最常见"
      echo "    - 被 Ruleset 拦下时看提示：公开仓禁 force-push 和删分支，"
      echo "      要回退历史得先去 Settings → Rules 临时停用规则"
      echo "    - 重试：git push origin main"
      ;;
    gitee)
      echo "  [gitee / Gitee 公开镜像]"
      echo "    - 国内 registry 入口，落后了下游会拉到旧 spec"
      echo "    - 重试：git push gitee main"
      echo "    - 持续失败可改 SSH："
      echo "        git remote set-url gitee git@gitee.com:manta-xray/mantaxray-dev-workflow.git"
      ;;
    publish*)
      echo "  [发布]"
      echo "    - 只有 main 能发布到公开镜像。先把分支合进 main 再跑本脚本"
      echo "    - 本地附录（*.local.md）不能进 main：存到 private-docs 分支"
      echo "        bash scripts/save-local-docs.sh"
      ;;
    topology)
      echo "  [拓扑一致性]"
      echo "    - 上面的检查已逐条给出该跑哪条命令"
      echo "    - 单独复核：python scripts/check_remote_sync.py --dev-remote private"
      echo "    - 「镜像落后于 private」是 NOTE 不是错 —— 那是待发布状态"
      echo "    - 「镜像领先于 private」才是真问题：有东西绕过私有仓直接公开了"
      ;;
    *)
      echo "  [$item]"
      echo "    - 处理后重试：bash scripts/push-all.sh"
      ;;
  esac
  echo ""
done

exit 1
