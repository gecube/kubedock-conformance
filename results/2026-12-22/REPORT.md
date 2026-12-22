# kubedock vs Docker Engine, first run (2026-12-22)

## Setup

- **Reference:** dockerd 29.10.2 in a throwaway `docker:29-dind`, called at `/v1.44`.
- **Subject:** kubedock **0.24.0** (latest release, 745569b) and **master** (ea03dbe for the endpoint probes, df00c83 for the inventory). Both ran on kind (Kubernetes v1.37, containerd 2.3).
- **Client:** docker cli 29.8.2.
- **Spec:** moby `api/swagger.yaml` at v25.0.0, which is API 1.44, the version kubedock reports. It has 107 operations.

Raw data is in this folder.

## Priority 1: features that are not supported, and the answer the client gets

### Endpoints (from `inventory-*.md` and `endpoints.json`)

| what kubedock does | ops | what the client sees | examples |
|---|---|---|---|
| implemented | 40 | n/a | |
| not routed | 49 | `404` `text/plain` `404 page not found`; the CLI prints `Error response from daemon: 404 page not found`. | swarm, nodes, services, tasks, secrets, configs, plugins, `DELETE /images/{name}`, `POST /commit`, `GET /system/df`, `POST /auth`, `POST /build/prune`, `GET /distribution/{name}/json`, `PUT /volumes/{name}` |
| routed to a 501 with an empty body | 13 | The CLI 29 prints `request returned 501 Not Implemented for API route and version ..., check if the server supports the requested API version`, which points at the API version rather than at the feature. | top, stats, changes, export, update, pause, unpause, attach/ws, `containers/prune`, build, `images/load`, `images/{name}/tag`, `images/{name}/push` |
| caught by `GET /images/:image/*json` | 5 | Wrong data, or a redirect page. | `history` returns the image inspect JSON (CLI: `json: cannot unmarshal object into ... []image.HistoryResponseItem`); `images/search` and `images/get` return `301` HTML (CLI: `invalid character '<'`); `images/{name}/get` returns inspect JSON instead of a tar |

A 404 is read by clients as "no such object". For example, `docker rmi alpine:3.22` fails with `404 page not found`, and a client that removes images treats the image as already gone.

For the same requests, dockerd answers:
- 503 `This node is not a swarm manager ...` for the swarm family;
- `200 []` for `GET /plugins`;
- 200 for `GET /system/df`.

### Input that docker refuses and kubedock accepts or answers with 500

| request | docker | kubedock 0.24.0 |
|---|---|---|
| `POST /containers/create` with `{}` | 400 `config cannot be empty in order to create a container` | 201, a container without an image |
| `POST /networks/create` with `{}` | 400 `invalid name: name is empty` | 500 `missing value for index 'name'` |
| `POST /images/create` of an image that does not exist | 404 `pull access denied ...` | 200 `Download complete` |
| `GET /images/{name}/json` of an image that does not exist | 404 `No such image` | 200 with a made-up inspect |
| `docker run` of an image that does not exist | `pull access denied`, exit 125 | `unable to upgrade to tcp, received 500`, exit 1 |

The image rows are by design, because the cluster pulls the image and not kubedock. But the pull error then only shows up at the start, and the message hides it.

## Priority 2: accepted, then ignored or wrong

Each flag of `docker run alpine:3.22` was checked from inside the container (`fields-*.tsv`). 0.24.0 and master answer the same, except `--workdir`, which #402 fixed in master.

| flag | docker | kubedock | verdict |
|---|---|---|---|
| `--health-cmd false` | `State.Health.Status` = `unhealthy` | `healthy` | **wrong.** kubedock reports `healthy` for any running container, with or without a health check, so a wait for health passes at once |
| `--privileged` | CapEff `000001ffffffffff` | `00000000a80425fb` (default) | silently ignored |
| `--cap-add NET_ADMIN` | `...a80435fb` | default | silently ignored |
| `--cap-drop ALL` | `0000000000000000` | default | silently ignored |
| `--read-only` | read-only | writable | silently ignored |
| `--tmpfs /data` | mounted | not mounted | silently ignored |
| `--add-host` | in `/etc/hosts` | missing | silently ignored |
| `--dns 9.9.9.9` | in `resolv.conf` | missing | silently ignored |
| `--shm-size 256m` | 262144 KiB | 65536 KiB | silently ignored |
| `--ulimit nofile=1024:2048` | 1024 | 1073741816 | silently ignored |
| `--init` | PID 1 `docker-init` | PID 1 is the command | silently ignored |
| `--sysctl ...port_start=1234` | 1234 | 0 | silently ignored |
| `--pids-limit 50` | 50 | 14454 | silently ignored |
| `--domainname` | `kdc.example` | `(none)` | silently ignored |
| `--group-add 4321` | in `id -G` | missing | silently ignored |
| `--oom-score-adj 500` | 500 | 1000 | silently ignored |
| `--stop-signal SIGUSR1` | `Config.StopSignal` = SIGUSR1 | empty | silently ignored |
| `docker stop -t 2` on a process that ignores SIGTERM | returns after 2 s | returns at once | `t` and `signal` are not read by stop |
| `--memory 64m` / `--cpus 0.5` | cgroup limit | request only, cgroup `max` | documented: request only (`--memory-as-limit` exists for memory) |
| `--network none` | `lo` only | `network none not found` | explicit error, but the wrong one |
| `--device /dev/fuse` | present | CLI: `unknown server OS:` | `/info` has no `OSType`, so the CLI refuses on its own |
| `--workdir /tmp` | `/tmp` | 0.24.0 `/`, master `/tmp` | fixed in master by #402 |
| `docker exec -w` / `-u` | honoured | ignored | #423 |
| `--user`, `--hostname`, env, cmd | equal | equal | ok |

These checks cover about 25 of the fields the spec has. The static inventory lists everything kubedock does not read:

- container create: 13 of 25 config fields and 63 of 70 `HostConfig` fields;
- `EndpointSettings`: 12 of 14;
- exec: `User`, `WorkingDir`, `Privileged`, `ConsoleSize`, `DetachKeys`;
- query parameters such as `stop?t,signal`, `logs?stdout,stderr,until`, `containers/json?all,limit,size`, `images/json?filters,all`, `events?since,until`, `volumes/{name}?force`.

## A proposal for the right answer

1. **Every operation of the reported API version gets a route.** An operation kubedock does not support answers 501 with a JSON message that names the operation, e.g. `{"message":"image history is not supported by kubedock"}`. Two exceptions:
   - The swarm family answers what dockerd answers outside a swarm: 503 `This node is not a swarm manager...`. Clients already handle that.
   - `GET /plugins` answers `[]`, which is true.
   
   An unknown path answers a JSON `{"message":"page not found"}` (404), as dockerd does, and catch-all routes go away.
2. **Validation like docker's.** Create without an image is a 400, and so is a network without a name. 500 is kept for kubedock's own failures.
3. **A field kubedock can't honour is never dropped silently.** For a non-default value:
   - A field that changes what the container can do, or the outcome of a test, is refused with a 400 that names the field. Examples: `Privileged`, `CapAdd`, `CapDrop`, `ReadonlyRootfs`, `Devices`, `Sysctls`, host `PidMode`/`IpcMode`/`UTSMode`, `VolumesFrom`, `Links`, and a `Healthcheck` while it is not implemented.
   - A tuning field gets a line in the `Warnings` array of the create response; the docker cli prints those. Examples: `CpuShares`, `Blkio*`, `OomScoreAdj`, `Ulimits`, `PidsLimit`, `ShmSize`.
   - A switch, `--lenient` or a per-container label, can turn the refusals into warnings for setups that relied on them being ignored.
4. **Several fields map directly onto the pod**, so they could be implemented rather than refused:

| docker field | pod field |
|---|---|
| `ExtraHosts` | `hostAliases` |
| `Dns`, `DnsSearch`, `DnsOptions` | `dnsConfig` |
| `ShmSize` and `Tmpfs` | `emptyDir` with `medium: Memory` |
| `ReadonlyRootfs` | `readOnlyRootFilesystem` |
| `CapAdd`, `CapDrop`, `Privileged` | `securityContext` (where pod security admission allows it) |
| `GroupAdd` | `supplementalGroups` |
| safe `Sysctls` | `securityContext.sysctls` |
| `StopTimeout` | `terminationGracePeriodSeconds` |
| `StopSignal` | `lifecycle.stopSignal` (Kubernetes ≥ 1.33) |
| `Healthcheck` | an exec readiness probe, with `State.Health` taken from pod readiness |
| `OSType` | `"linux"` in `/info` |

## Not covered yet

- Behaviour scenarios for what is declared: attach and logs streams, `archive`, `events`, `wait` conditions, networks and aliases, `restart`, `kill` signals, `inspect` field by field.
- Real client suites run against both endpoints, comparing which tests pass: testcontainers-go core tests, and the docker-py compat tests Podman runs (`containers/podman/test/python/docker/compat`).
- libpod API.
