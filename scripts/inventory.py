#!/usr/bin/env python3
"""Static inventory: Docker Engine API swagger vs what kubedock routes and reads.
usage: inventory.py <swagger.yaml> <kubedock-src-dir> <out.md>"""
import json, os, re, sys
import yaml

SW, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sw = yaml.safe_load(open(SW))
defs = sw.get("definitions", {})


def read(p):
    return open(os.path.join(SRC, p)).read()


# ---- kubedock routes (docker API only)
routes = []  # (method, pattern, kind, handler)
for m in re.finditer(r'router\.(GET|POST|PUT|DELETE|HEAD)\("([^"]+)",\s*(?:wrap\((\w+)\.(\w+)\)|(httputil\.NotImplemented))', read("internal/server/routes/docker.go")):
    meth, pat, pkg, fn, ni = m.groups()
    routes.append((meth, pat, "501" if ni else "impl", f"{pkg}.{fn}" if fn else "NotImplemented"))


def gin_regex(pat):
    out = ""
    for part in pat.strip("/").split("/"):
        if part.startswith(":"):
            out += "/[^/]+"
        elif part.startswith("*"):
            out += "(/.*)?"
        else:
            out += "/" + re.escape(part)
    return re.compile("^" + out + "$")


def match_route(meth, path):
    # gin prefers static segments over params; try exact-ish first
    sample = re.sub(r"\{[^}]+\}", "x1", path)
    cands = [(r, gin_regex(r[1])) for r in routes if r[0] == meth or (meth == "HEAD" and r[0] == "GET" and False)]
    hits = [r for r, rx in cands if rx.match(sample)]
    if not hits:
        return None
    # prefer the pattern with the most static characters
    hits.sort(key=lambda r: (-len(re.sub(r"[:*]\w+", "", r[1])), "*" in r[1]))
    return hits[0]


# ---- kubedock request structs
gosrc = read("internal/server/routes/docker/types.go") + "\n" + read("internal/server/routes/common/types.go")
structs = {}
for m in re.finditer(r"type (\w+) struct \{(.*?)\n\}", gosrc, re.S):
    fields = set()
    for line in m.group(2).splitlines():
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        tag = re.search(r'json:"([^",]+)', line)
        name = tag.group(1) if tag else line.split()[0]
        fields.add(name.lower())
    structs[m.group(1)] = fields


def resolve(schema, depth=0):
    """properties of a schema, following $ref and allOf"""
    if schema is None or depth > 6:
        return {}
    if "$ref" in schema:
        return resolve(defs[schema["$ref"].split("/")[-1]], depth + 1)
    props = {}
    for sub in schema.get("allOf", []):
        props.update(resolve(sub, depth + 1))
    props.update(schema.get("properties", {}))
    return props


def body_schema(op):
    for p in op.get("parameters", []):
        if p.get("in") == "body":
            return p.get("schema")
    return None


# operation -> [(label, swagger schema getter, kubedock struct)]
BODY = {
    ("POST", "/containers/create"): [
        ("config", lambda s: {k: v for k, v in resolve(s).items() if k not in ("HostConfig", "NetworkingConfig")}, "ContainerCreateRequest"),
        ("HostConfig", lambda s: resolve(resolve(s)["HostConfig"]), "HostConfig"),
        ("HostConfig.Mounts[]", lambda s: resolve(resolve(resolve(s)["HostConfig"])["Mounts"]["items"]), "Mount"),
        ("HostConfig.PortBindings[][]", lambda s: resolve(defs["PortBinding"]), "PortBinding"),
        ("NetworkingConfig", lambda s: resolve(resolve(s)["NetworkingConfig"]), "NetworkingConfig"),
        ("NetworkingConfig.EndpointsConfig{}", lambda s: resolve(defs["EndpointSettings"]), "EndpointConfig"),
    ],
    ("POST", "/containers/{id}/exec"): [("ExecConfig", lambda s: resolve(s), "ContainerExecRequest")],
    ("POST", "/exec/{id}/start"): [("ExecStartConfig", lambda s: resolve(s), "ExecStartRequest")],
    ("POST", "/networks/create"): [("NetworkCreateRequest", lambda s: resolve(s), "NetworkCreateRequest")],
    ("POST", "/networks/{id}/connect"): [
        ("body", lambda s: resolve(s), "NetworkConnectRequest"),
        ("EndpointConfig", lambda s: resolve(defs["EndpointSettings"]), "EndpointConfig"),
    ],
    ("POST", "/networks/{id}/disconnect"): [("body", lambda s: resolve(s), "NetworkDisconnectRequest")],
    ("POST", "/volumes/create"): [("VolumeCreateOptions", lambda s: resolve(s), "VolumeCreateRequest")],
}

# ---- handler bodies and the query params they read
handler_src = ""
for d in ("internal/server/routes/docker", "internal/server/routes/common"):
    for f in sorted(os.listdir(os.path.join(SRC, d))):
        if f.endswith(".go") and not f.endswith("_test.go"):
            handler_src += read(os.path.join(d, f)) + "\n"
funcs = {}
for m in re.finditer(r"\nfunc (\w+)\(cr \*(?:common\.)?ContextRouter, c \*gin\.Context\) \{(.*?)\n\}\n", handler_src, re.S):
    funcs[m.group(1)] = m.group(2)
QRX = re.compile(r'c\.(?:Query|DefaultQuery|GetQuery|QueryArray|GetQueryArray|QueryMap)\("(\w+)"')


def queries_read(handler):
    body = funcs.get(handler.split(".")[-1], "")
    return set(QRX.findall(body)), bool(body)


# ---- walk the spec
rows, ignored_body, ignored_query = [], [], []
for path, item in sw["paths"].items():
    for meth, op in item.items():
        if meth not in ("get", "post", "put", "delete", "head"):
            continue
        M = meth.upper()
        r = match_route(M, path)
        if r is None:
            status = "not routed (gin 404, text/plain)"
        elif r[2] == "501":
            status = f"501, empty body (`{r[1]}`)"
        else:
            exact = gin_regex(r[1]).pattern.count("(/.*)?") == 0
            status = "implemented" if exact else f"caught by `{r[1]}` -> {r[3]}"
        rows.append((op.get("tags", ["?"])[0], M, path, op.get("operationId", ""), status))
        if r is None or r[2] != "impl":
            continue
        # query params
        qs = [p for p in op.get("parameters", []) if p.get("in") == "query"]
        read_q, found = queries_read(r[3])
        if found:
            miss = [p["name"] for p in qs if p["name"] not in read_q]
            if miss:
                ignored_query.append((M, path, r[3], miss, sorted(read_q)))
        # body fields
        for label, getter, struct in BODY.get((M, path), []):
            try:
                props = getter(body_schema(op))
            except (KeyError, TypeError) as e:
                props = {}
            have = structs.get(struct, set())
            miss = sorted(k for k in props if k.lower() not in have)
            ignored_body.append((M, path, label, struct, len(props), len(props) - len(miss), miss))

# ---- report
out = []
w = out.append
w("# kubedock vs Docker Engine API 1.44: static inventory\n")
w(f"Source: moby `api/swagger.yaml` at v25.0.0 (API 1.44); kubedock `{os.path.basename(os.path.abspath(SRC))}`.\n")
by = {}
for r in rows:
    by.setdefault(r[4].split(" (")[0].split(",")[0], []).append(r)
w("## Endpoints\n")
w("| status | operations |\n|---|---|")
for k in sorted(by):
    w(f"| {k} | {len(by[k])} |")
w("")
for k in sorted(by):
    if k == "implemented":
        continue
    w(f"### {k}\n")
    w("| tag | method | path | operation |\n|---|---|---|---|")
    for t, M, p, opid, st in sorted(by[k]):
        extra = f" ({st})" if st.startswith("caught") else ""
        w(f"| {t} | {M} | `{p}` | {opid}{extra} |")
    w("")
w("## Request body fields kubedock never reads (dropped silently by encoding/json)\n")
w("| endpoint | part | kubedock struct | read / spec | not read |\n|---|---|---|---|---|")
for M, p, label, struct, tot, rd, miss in ignored_body:
    w(f"| {M} `{p}` | {label} | `{struct}` | {rd}/{tot} | {', '.join(miss) if miss else '-'} |")
w("")
w("## Query parameters kubedock's handler does not read\n")
w("Only the handler function itself is searched; a parameter read in a helper shows up here too, so check before acting.\n")
w("| endpoint | handler | not read | read |\n|---|---|---|---|")
for M, p, h, miss, rd in ignored_query:
    w(f"| {M} `{p}` | {h} | {', '.join(miss)} | {', '.join(rd) or '-'} |")
open(OUT, "w").write("\n".join(out) + "\n")
print(f"operations: {len(rows)}; " + "; ".join(f"{k}: {len(v)}" for k, v in sorted(by.items())))
