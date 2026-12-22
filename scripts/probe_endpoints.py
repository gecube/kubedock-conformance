#!/usr/bin/env python3
"""Send every Docker API 1.44 operation, with an id that does not exist and an
empty body, to several endpoints and record what each answers.
usage: probe_endpoints.py <swagger.yaml> <out.json> name=host:port [name=host:port ...]"""
import http.client, json, re, socket, sys
import yaml

SW, OUT, TARGETS = sys.argv[1], sys.argv[2], [a.split("=", 1) for a in sys.argv[3:]]
sw = yaml.safe_load(open(SW))

# operations that change the reference daemon's state in a way later probes
# would see, or that upgrade the connection
SKIP = {("POST", "/swarm/init"), ("POST", "/swarm/join"), ("POST", "/session"),
        ("GET", "/containers/{id}/attach/ws"), ("GET", "/events")}

QUERY = {  # required query params, so the request reaches the operation
    ("POST", "/images/create"): "fromImage=kdconf-nonexistent&tag=latest",
    ("POST", "/commit"): "container=kdconf-nonexistent",
    ("GET", "/images/search"): "term=kdconf-nonexistent&limit=1",
    ("POST", "/plugins/pull"): "remote=kdconf-nonexistent",
    ("POST", "/plugins/create"): "name=kdconf-nonexistent",
    ("GET", "/plugins/privileges"): "remote=kdconf-nonexistent",
    ("POST", "/containers/{id}/stop"): "t=1",
    ("POST", "/containers/{id}/rename"): "name=kdconf-x",
    ("POST", "/build"): "t=kdconf-x",
    ("PUT", "/containers/{id}/archive"): "path=/",
    ("GET", "/containers/{id}/archive"): "path=/",
    ("HEAD", "/containers/{id}/archive"): "path=/",
    ("POST", "/volumes/{name}"): "version=1",
    ("PUT", "/volumes/{name}"): "version=1",
}


def call(target, meth, path, body):
    host, port = target.rsplit(":", 1)
    c = http.client.HTTPConnection(host, int(port), timeout=20)
    try:
        hdr = {"Content-Type": "application/json"} if body is not None else {}
        c.request(meth, path, body=body, headers=hdr)
        r = c.getresponse()
        data = r.read(4096) if meth != "HEAD" else b""
        ctype = r.getheader("Content-Type", "")
        return {"status": r.status, "ctype": ctype.split(";")[0], "body": data.decode(errors="replace")[:300]}
    except (socket.timeout, TimeoutError):
        return {"status": "timeout"}
    except Exception as e:  # connection reset, hijack, ...
        return {"status": "error", "body": f"{type(e).__name__}: {e}"[:200]}
    finally:
        c.close()


res = []
for path, item in sw["paths"].items():
    for meth, op in item.items():
        if meth not in ("get", "post", "put", "delete", "head"):
            continue
        M = meth.upper()
        if (M, path) in SKIP:
            continue
        p = re.sub(r"\{[^}]+\}", "kdconf-nonexistent", path)
        q = QUERY.get((M, path))
        full = "/v1.44" + p + ("?" + q if q else "")
        body = "{}" if M in ("POST", "PUT") else None
        if (M, path) in (("PUT", "/containers/{id}/archive"), ("POST", "/build"), ("POST", "/images/load")):
            body = ""
        row = {"method": M, "path": path, "op": op.get("operationId", ""), "tag": op.get("tags", ["?"])[0], "answers": {}}
        for name, target in TARGETS:
            row["answers"][name] = call(target, M, full, body)
        res.append(row)
        print(M, path, " | ".join(f"{n}:{row['answers'][n].get('status')}" for n, _ in TARGETS), flush=True)
json.dump(res, open(OUT, "w"), indent=1)
