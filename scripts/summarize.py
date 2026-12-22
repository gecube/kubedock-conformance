#!/usr/bin/env python3
"""Turn the raw results of one run (scripts/run.sh) into a stable SUMMARY.md:
only verdicts, statuses, exit codes and normalized messages, so that a change
between two nightly runs is a change in behaviour, not in ids or timestamps.
usage: summarize.py <out-dir>"""
import json, os, re, sys

OUT = sys.argv[1]
meta = json.load(open(os.path.join(OUT, "meta.json")))
KD = "kd-" + meta["ref"]


def norm(s):
    # container and image ids (64 hex) and their short form (12 hex)
    s = re.sub(r"\b(?:[0-9a-f]{64}|[0-9a-f]{12})\b", "<id>", s)
    s = re.sub(r"\d+\.\d+\.\d+\.\d+(:\d+)?", "<ip>", s)
    s = re.sub(r"http://<ip>", "http://<kubedock>", s)
    return s.replace("|", "\\|").strip()


lines = []
w = lines.append
w(f"# kubedock {meta['ref']} vs Docker Engine\n")
w(f"kubedock `{meta['ref']}` ({meta['sha']}), reference dockerd {meta['dockerd']} (called at /v1.44), "
  f"docker cli {meta['cli']}, kind node {meta['k8s']}. Raw results are in the workflow artifact.\n")

# ---- endpoints
eps = json.load(open(os.path.join(OUT, f"endpoints-{meta['ref']}.json")))


def klass(d, k):
    ds, ks = d.get("status"), k.get("status")
    if ks == 404 and k.get("ctype") == "text/plain":
        return "not routed: text 404"
    if ks == 501 and not k.get("body"):
        return "501 with an empty body"
    if isinstance(ks, int) and 300 <= ks < 400:
        return "redirect"
    if ds == ks:
        return "same status"
    if isinstance(ks, int) and ks < 300 and (not isinstance(ds, int) or ds >= 300):
        return "success where docker fails"
    if isinstance(ds, int) and ds < 300 and (not isinstance(ks, int) or ks >= 300):
        return "failure where docker succeeds"
    return "other status"


rows = []
for e in eps:
    d, k = e["answers"]["docker"], e["answers"][KD]
    rows.append((klass(d, k), e["method"], e["path"], d.get("status"), k.get("status"), k.get("ctype", "")))
counts = {}
for r in rows:
    counts[r[0]] = counts.get(r[0], 0) + 1
w("## Endpoints: every API 1.44 operation, with an id that does not exist and an empty body\n")
w("| kubedock answer | operations |\n|---|---|")
for c in sorted(counts):
    w(f"| {c} | {counts[c]} |")
w("\n| class | method | path | docker | kubedock |\n|---|---|---|---|---|")
for c, M, p, ds, ks, kc in sorted(rows):
    if c == "same status":
        continue
    w(f"| {c} | {M} | `{p}` | {ds} | {ks} {kc} |")
w("")

# ---- cli
def load_cli(name):
    blocks, cur = {}, None
    for l in open(os.path.join(OUT, f"cli-{name}.txt")):
        if l.startswith("### "):
            cur = l[4:].strip()
        elif cur and l.startswith("[exit"):
            m = re.match(r"\[exit (\d+)\] ?(.*)", l.strip())
            blocks[cur] = (m.group(1), m.group(2).split("|")[0] if m else "")
    return blocks


dc, kc = load_cli("docker"), load_cli(KD)
w("## docker cli commands\n")
w("| command | docker exit | kubedock exit | kubedock says |\n|---|---|---|---|")
for cmd in dc:
    de, _ = dc[cmd]
    ke, kmsg = kc.get(cmd, ("?", ""))
    mark = "" if de == ke else " **≠**"
    w(f"| `{norm(cmd)}` | {de} | {ke}{mark} | {norm(kmsg)[:140] if de != ke or ke != '0' else ''} |")
w("")

# ---- fields
def load_fields(name):
    out = {}
    for l in open(os.path.join(OUT, f"fields-{name}.tsv")):
        if "\t" in l:
            k, v = l.rstrip("\n").split("\t", 1)
            out[k] = v.strip()
    return out


df, kf = load_fields("docker"), load_fields(KD)
same = sum(1 for k in df if kf.get(k) == df[k])
w(f"## docker run flags, observed inside the container ({same} of {len(df)} the same as docker)\n")
w("| flag | docker | kubedock | verdict |\n|---|---|---|---|")
for k in df:
    dv, kv = df[k], kf.get(k, "?")
    verdict = "same" if dv == kv else "differs"
    w(f"| `{norm(k)}` | {norm(dv)[:60]} | {norm(kv)[:60]} | {verdict} |")
w("")
print("\n".join(lines))
