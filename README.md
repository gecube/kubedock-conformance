# kubedock conformance

This repo checks kubedock against Docker Engine: the same requests go to a reference dockerd and to kubedock, and the answers are compared.

It answers two questions, in this order:

1. **What kubedock does not support, and whether its answer says so.** Every operation of the API version kubedock reports gets a correct error, not a `404 page not found`, an empty 501, or another operation's data.
2. **What kubedock accepts but ignores or does wrong.** Request fields and query parameters it never reads, and features whose result differs from docker.

## Layers

| layer | script | what it does |
|---|---|---|
| static inventory | `scripts/inventory.py` | Compares the Docker API swagger of the version kubedock reports with kubedock's routes, the request structs it decodes into (fields it lacks are dropped silently by `encoding/json`), and the query parameters its handlers read. |
| endpoint probe | `scripts/probe_endpoints.py` | Calls every operation with an id that does not exist and an empty body, and records status, content type and body from every target. |
| CLI probe | `scripts/probe_cli.sh` | Runs common `docker` commands and records exactly what the user sees. |
| field probe | `scripts/probe_fields.sh` | Runs `docker run` with one flag at a time and observes its effect from inside the container. |

The reference is a throwaway `docker:29-dind`, so prune and swarm probes don't touch a real engine. kubedock runs on a kind cluster that gets its own kubeconfig.

## Run

```
scripts/run.sh 0.24.0 results/$(date +%F)
```

Results of the first run, with the findings and a proposal for the right answers, are in `results/2026-12-22/REPORT.md`.

## Nightly

`.github/workflows/nightly.yml` runs every probe each night against the latest kubedock release and against master, on a GitHub ubuntu runner (dockerd for the dind reference, kind for kubedock). It writes `nightly/release/` and `nightly/master/`:

- `SUMMARY.md`: verdicts, statuses, exit codes and normalized messages only;
- `inventory.md`: the static inventory.

It commits them only when they changed, so the history of `nightly/` is a log of behaviour changes. The raw results are kept as workflow artifacts for 30 days.

## Next

- Behaviour scenarios for declared features: streams, archive, events, wait, networks, restart and kill, inspect field by field.
- Client suites (testcontainers-go core, Podman's docker-py compat tests) run against both endpoints, comparing which tests pass.

## License

MIT, see `LICENSE`.
