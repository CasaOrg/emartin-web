#!/usr/bin/env bash
# Outputs for Police workflows (push and pull_request).
# Checks run on both events so a fast green push cannot mask a real failure.
# The PR comment is posted only on pull_request (one comment per update).
set -euo pipefail
: "${GITHUB_OUTPUT:?}"
: "${GITHUB_EVENT_NAME:?}"

emit() {
  local run="$1" comment="$2" number="$3" before="$4" after="$5" branch="$6"
  {
    echo "run=${run}"
    echo "comment=${comment}"
    echo "has_pr=${comment}"
    echo "number=${number}"
    echo "before_sha=${before}"
    echo "after_sha=${after}"
    echo "branch_ref=${branch}"
  } >>"${GITHUB_OUTPUT}"
}

if [[ "${GITHUB_EVENT_NAME}" == "pull_request" ]]; then
  if [[ -z "${PR_NUMBER:-}" || -z "${PR_BASE_SHA:-}" || -z "${PR_HEAD_SHA:-}" || -z "${PR_HEAD_REF:-}" ]]; then
    echo "pull_request incompleto (number/base/head/ref). No corro bots." >&2
    emit false false "" "" "" ""
    exit 0
  fi
  emit true true "${PR_NUMBER}" "${PR_BASE_SHA}" "${PR_HEAD_SHA}" "${PR_HEAD_REF}"
  exit 0
fi

if [[ "${GITHUB_EVENT_NAME}" != "push" ]]; then
  echo "Evento ${GITHUB_EVENT_NAME} fuera de Police (push | pull_request)." >&2
  emit false false "" "" "" ""
  exit 0
fi

: "${PUSH_BEFORE:?}"
: "${PUSH_AFTER:?}"
: "${GITHUB_REF_NAME:?}"
emit true false "" "${PUSH_BEFORE}" "${PUSH_AFTER}" "${GITHUB_REF_NAME}"
if [[ -n "${GH_TOKEN:-}" && -n "${GITHUB_REPOSITORY:-}" ]]; then
  n="$(gh pr list --repo "${GITHUB_REPOSITORY}" --head "${GITHUB_REF_NAME}" --state open --json number --jq '.[0].number // empty' 2>/dev/null || true)"
  if [[ -n "${n}" ]]; then
    echo "Push de ${GITHUB_REF_NAME}: PR #${n} abierto. Este job chequea; el comentario lo publica pull_request."
  else
    echo "Push de ${GITHUB_REF_NAME} sin PR. Chequeos sí; comentario no. Blocker deja el job en rojo."
  fi
fi