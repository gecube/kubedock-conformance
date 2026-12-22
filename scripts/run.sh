#!/bin/bash
# Run every probe against a reference dockerd and a kubedock build, side by side.
#
# usage: scripts/run.sh <kubedock-git-ref> <out-dir>
#   e.g. scripts/run.sh 0.24.0 results/$(date +%F)
#
# Needs: docker (any engine, only used to host the throwaway dind reference and
# kind), kind, kubectl, go, curl, python3 with pyyaml. Everything it starts has
# a kdconf name and is removed at the end; ~/.kube/config is not touched
# (kind gets its own kubeconfig).
set -euo pipefail
REF=${1:?kubedock git ref}; OUT=${2:?out dir}
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=$(mktemp -d); trap 'cleanup' EXIT
mkdir -p "$OUT"
KD_PORT=2491; DIND_PORT=23750

cleanup() {
  [ -f "$WORK/kd.pid" ] && kill "$(cat "$WORK/kd.pid")" 2>/dev/null || true
  kind delete cluster --name kdconf --kubeconfig "$WORK/kubeconfig" >/dev/null 2>&1 || true
  docker rm -f kdconf-dind >/dev/null 2>&1 || true
  rm -rf "$WORK"
}

# the API spec of the version kubedock reports (1.44 -> moby v25.0.0)
curl -fsSL https://raw.githubusercontent.com/moby/moby/v25.0.0/api/swagger.yaml -o "$WORK/swagger.yaml"

# kubedock from source at REF
git clone -q https://github.com/joyrex2001/kubedock "$WORK/kubedock"
git -C "$WORK/kubedock" checkout -q "$REF"
(cd "$WORK/kubedock" && CGO_ENABLED=0 go build -o "$WORK/kubedock-bin" .)  # as kubedock releases are built
SHA=$(git -C "$WORK/kubedock" rev-parse --short HEAD)

# static inventory
python3 -E "$HERE/inventory.py" "$WORK/swagger.yaml" "$WORK/kubedock" "$OUT/inventory-$REF-$SHA.md"

# reference engine: a throwaway dockerd, so prune and swarm probes hit nothing real
docker run -d --name kdconf-dind --privileged -p 127.0.0.1:$DIND_PORT:2375 -e DOCKER_TLS_CERTDIR= docker:29-dind --host tcp://0.0.0.0:2375 >/dev/null
for i in $(seq 1 60); do curl -sf http://127.0.0.1:$DIND_PORT/_ping >/dev/null && break; sleep 1; done

# kubedock on kind
kind create cluster --name kdconf --kubeconfig "$WORK/kubeconfig" --wait 180s >/dev/null
KUBECONFIG="$WORK/kubeconfig" kubectl create ns kdconf >/dev/null
KUBECONFIG="$WORK/kubeconfig" "$WORK/kubedock-bin" server --kubeconfig "$WORK/kubeconfig" -n kdconf \
  --listen-addr 127.0.0.1:$KD_PORT --disable-dind -t 2m -v 2 > "$OUT/kubedock-$REF.log" 2>&1 &
echo $! > "$WORK/kd.pid"
for i in $(seq 1 60); do curl -sf http://127.0.0.1:$KD_PORT/_ping >/dev/null && break; sleep 1; done

python3 -E "$HERE/probe_endpoints.py" "$WORK/swagger.yaml" "$OUT/endpoints-$REF.json" \
  docker=127.0.0.1:$DIND_PORT "kd-$REF=127.0.0.1:$KD_PORT" > /dev/null
"$HERE/probe_cli.sh" tcp://127.0.0.1:$DIND_PORT > "$OUT/cli-docker.txt" 2>&1 || true
"$HERE/probe_cli.sh" tcp://127.0.0.1:$KD_PORT > "$OUT/cli-kd-$REF.txt" 2>&1 || true
"$HERE/probe_fields.sh" tcp://127.0.0.1:$DIND_PORT > "$OUT/fields-docker.tsv" 2>&1 || true
"$HERE/probe_fields.sh" tcp://127.0.0.1:$KD_PORT > "$OUT/fields-kd-$REF.tsv" 2>&1 || true

python3 -E - "$OUT/meta.json" "$REF" "$SHA" \
  "$(DOCKER_HOST=tcp://127.0.0.1:$DIND_PORT docker version --format '{{.Server.Version}}')" \
  "$(docker version --format '{{.Client.Version}}')" \
  "$(KUBECONFIG="$WORK/kubeconfig" kubectl get nodes -o jsonpath='{.items[0].status.nodeInfo.kubeletVersion}')" <<'PY'
import json, sys
out, ref, sha, dockerd, cli, k8s = sys.argv[1:]
json.dump({"ref": ref, "sha": sha, "dockerd": dockerd, "cli": cli, "k8s": k8s}, open(out, "w"), indent=1)
PY
python3 -E "$HERE/summarize.py" "$OUT" > "$OUT/SUMMARY.md"
echo "done: $OUT (kubedock $REF = $SHA)"
