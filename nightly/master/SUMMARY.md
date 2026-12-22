# kubedock master vs Docker Engine

kubedock `master` (98cc509), reference dockerd 29.10.2 (called at /v1.44), docker cli 28.0.4, kind node v1.37.0. Raw results are in the workflow artifact.

## Endpoints: every API 1.44 operation, with an id that does not exist and an empty body

| kubedock answer | operations |
|---|---|
| 501 with an empty body | 12 |
| not routed: text 404 | 46 |
| other status | 9 |
| redirect | 2 |
| same status | 28 |
| success where docker fails | 5 |

| class | method | path | docker | kubedock |
|---|---|---|---|---|
| 501 with an empty body | GET | `/containers/{id}/changes` | 404 | 501  |
| 501 with an empty body | GET | `/containers/{id}/export` | 404 | 501  |
| 501 with an empty body | GET | `/containers/{id}/stats` | 404 | 501  |
| 501 with an empty body | GET | `/containers/{id}/top` | 404 | 501  |
| 501 with an empty body | POST | `/build` | 500 | 501  |
| 501 with an empty body | POST | `/containers/prune` | 200 | 501  |
| 501 with an empty body | POST | `/containers/{id}/pause` | 404 | 501  |
| 501 with an empty body | POST | `/containers/{id}/unpause` | 404 | 501  |
| 501 with an empty body | POST | `/containers/{id}/update` | 404 | 501  |
| 501 with an empty body | POST | `/images/load` | 200 | 501  |
| 501 with an empty body | POST | `/images/{name}/push` | 200 | 501  |
| 501 with an empty body | POST | `/images/{name}/tag` | 200 | 501  |
| not routed: text 404 | DELETE | `/configs/{id}` | 503 | 404 text/plain |
| not routed: text 404 | DELETE | `/images/{name}` | 404 | 404 text/plain |
| not routed: text 404 | DELETE | `/nodes/{id}` | 503 | 404 text/plain |
| not routed: text 404 | DELETE | `/plugins/{name}` | 404 | 404 text/plain |
| not routed: text 404 | DELETE | `/secrets/{id}` | 503 | 404 text/plain |
| not routed: text 404 | DELETE | `/services/{id}` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/configs` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/configs/{id}` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/distribution/{name}/json` | 403 | 404 text/plain |
| not routed: text 404 | GET | `/nodes` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/nodes/{id}` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/plugins` | 200 | 404 text/plain |
| not routed: text 404 | GET | `/plugins/privileges` | 500 | 404 text/plain |
| not routed: text 404 | GET | `/plugins/{name}/json` | 404 | 404 text/plain |
| not routed: text 404 | GET | `/secrets` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/secrets/{id}` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/services` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/services/{id}` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/services/{id}/logs` | 400 | 404 text/plain |
| not routed: text 404 | GET | `/swarm` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/swarm/unlockkey` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/system/df` | 200 | 404 text/plain |
| not routed: text 404 | GET | `/tasks` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/tasks/{id}` | 503 | 404 text/plain |
| not routed: text 404 | GET | `/tasks/{id}/logs` | 400 | 404 text/plain |
| not routed: text 404 | POST | `/auth` | 200 | 404 text/plain |
| not routed: text 404 | POST | `/build/prune` | 200 | 404 text/plain |
| not routed: text 404 | POST | `/commit` | 404 | 404 text/plain |
| not routed: text 404 | POST | `/configs/create` | 503 | 404 text/plain |
| not routed: text 404 | POST | `/configs/{id}/update` | 400 | 404 text/plain |
| not routed: text 404 | POST | `/nodes/{id}/update` | 400 | 404 text/plain |
| not routed: text 404 | POST | `/plugins/create` | 500 | 404 text/plain |
| not routed: text 404 | POST | `/plugins/pull` | 400 | 404 text/plain |
| not routed: text 404 | POST | `/plugins/{name}/disable` | 404 | 404 text/plain |
| not routed: text 404 | POST | `/plugins/{name}/enable` | 400 | 404 text/plain |
| not routed: text 404 | POST | `/plugins/{name}/push` | 404 | 404 text/plain |
| not routed: text 404 | POST | `/plugins/{name}/set` | 400 | 404 text/plain |
| not routed: text 404 | POST | `/plugins/{name}/upgrade` | 400 | 404 text/plain |
| not routed: text 404 | POST | `/secrets/create` | 503 | 404 text/plain |
| not routed: text 404 | POST | `/secrets/{id}/update` | 400 | 404 text/plain |
| not routed: text 404 | POST | `/services/create` | 503 | 404 text/plain |
| not routed: text 404 | POST | `/services/{id}/update` | 400 | 404 text/plain |
| not routed: text 404 | POST | `/swarm/leave` | 503 | 404 text/plain |
| not routed: text 404 | POST | `/swarm/unlock` | 503 | 404 text/plain |
| not routed: text 404 | POST | `/swarm/update` | 400 | 404 text/plain |
| not routed: text 404 | PUT | `/volumes/{name}` | 503 | 404 text/plain |
| other status | GET | `/containers/{id}/logs` | 400 | 404 application/json |
| other status | POST | `/containers/{id}/exec` | 400 | 404 application/json |
| other status | POST | `/containers/{id}/resize` | 400 | 404 application/json |
| other status | POST | `/exec/{id}/resize` | 400 | 404 application/json |
| other status | POST | `/images/prune` | 200 | 201 application/json |
| other status | POST | `/networks/create` | 400 | 500 application/json |
| other status | POST | `/networks/prune` | 200 | 201 application/json |
| other status | POST | `/networks/{id}/connect` | 400 | 404 application/json |
| other status | POST | `/networks/{id}/disconnect` | 400 | 404 application/json |
| redirect | GET | `/images/get` | 200 | 301 text/html |
| redirect | GET | `/images/search` | 200 | 301 text/html |
| success where docker fails | GET | `/images/{name}/get` | 404 | 200 application/json |
| success where docker fails | GET | `/images/{name}/history` | 404 | 200 application/json |
| success where docker fails | GET | `/images/{name}/json` | 404 | 200 application/json |
| success where docker fails | POST | `/containers/create` | 400 | 201 application/json |
| success where docker fails | POST | `/images/create` | 404 | 200 application/json |

## docker cli commands

| command | docker exit | kubedock exit | kubedock says |
|---|---|---|---|
| `docker system df` | 0 | 1 **≠** | Error response from daemon: 404 page not found |
| `docker image history alpine:3.22` | 0 | 1 **≠** | json: cannot unmarshal object into Go value of type []image.HistoryResponseItem |
| `docker search --limit 1 alpine` | 0 | 1 **≠** | invalid character '<' looking for beginning of value |
| `docker top kdc-t` | 0 | 1 **≠** | request returned 501 Not Implemented for API route and version http://<kubedock>/v1.44/containers/kdc-t/top, check if the server supports th |
| `docker stats --no-stream kdc-t` | 0 | 1 **≠** | request returned 501 Not Implemented for API route and version http://<kubedock>/v1.44/containers/kdc-t/stats?stream=0, check if the server  |
| `docker pause kdc-t` | 0 | 1 **≠** | request returned 501 Not Implemented for API route and version http://<kubedock>/v1.44/containers/kdc-t/pause, check if the server supports  |
| `docker update --memory 64m kdc-t` | 1 | 1 | request returned 501 Not Implemented for API route and version http://<kubedock>/v1.44/containers/kdc-t/update, check if the server supports |
| `docker container diff kdc-t` | 0 | 1 **≠** | request returned 501 Not Implemented for API route and version http://<kubedock>/v1.44/containers/kdc-t/changes, check if the server support |
| `docker export kdc-t > /dev/null` | 0 | 1 **≠** | request returned 501 Not Implemented for API route and version http://<kubedock>/v1.44/containers/kdc-t/export, check if the server supports |
| `docker commit kdc-t kdconf/commit:1` | 0 | 1 **≠** | Error response from daemon: 404 page not found |
| `docker tag alpine:3.22 kdconf/tag:1` | 0 | 1 **≠** | request returned 501 Not Implemented for API route and version http://<kubedock>/v1.44/images/alpine:3.22/tag?repo=kdconf%2Ftag&tag=1, check |
| `docker save alpine:3.22 > /dev/null` | 0 | 0 |  |
| `printf 'FROM alpine:3.22\n' \| docker build -q -` | 0 | 1 **≠** | WARNING: No output specified with docker-container driver. Build result will only remain in the build cache. To push result image into regis |
| `docker plugin ls` | 0 | 1 **≠** | Error response from daemon: 404 page not found |
| `docker node ls` | 1 | 1 | Error response from daemon: 404 page not found |
| `docker container prune -f` | 0 | 1 **≠** | request returned 501 Not Implemented for API route and version http://<kubedock>/v1.44/containers/prune, check if the server supports the re |
| `docker rmi kdconf/does-not-exist:1` | 1 | 1 | Error response from daemon: 404 page not found |
| `docker rmi alpine:3.22` | 0 | 1 **≠** | Error response from daemon: 404 page not found |
| `docker image inspect kdconf/does-not-exist:1 --format '{{.Id}}'` | 1 | 0 **≠** | kdconf/does-not-exist:1 |
| `docker pull kdconf/does-not-exist:1` | 1 | 0 **≠** | Download complete |
| `docker run --rm kdconf/does-not-exist:1 true` | 125 | 1 **≠** | unable to upgrade to tcp, received 500 |

## docker run flags, observed inside the container (3 of 26 the same as docker)

| flag | docker | kubedock | verdict |
|---|---|---|---|
| `control` | 0 4 ok | 0 k ok | differs |
| `--privileged` | CapEff:	000001ffffffffff | CapEff:	00000000a80425fb | differs |
| `--cap-add NET_ADMIN` | CapEff:	00000000a80435fb | CapEff:	00000000a80425fb | differs |
| `--cap-drop ALL` | CapEff:	0000000000000000 | CapEff:	00000000a80425fb | differs |
| `--read-only` | read-only | writable | differs |
| `--tmpfs /data` | 1 | 0 | differs |
| `--add-host` | 1 | 0 | differs |
| `--dns` | 1 | 0 | differs |
| `--shm-size 256m` | 262144 | 65536 | differs |
| `--ulimit nofile` | 1024 | 1073741816 | differs |
| `--init` | docker-init | cat | differs |
| `--sysctl` | 1234 | 0 | differs |
| `--pids-limit 50` | 50 | 2615 | differs |
| `--memory 64m` | 67108864 | max | differs |
| `--cpus 0.5` | 50000 100000 | max 100000 | differs |
| `--user 1234` | 1234 | 1234 | same |
| `--workdir /tmp` | /tmp | /tmp | same |
| `--hostname` | kdc-host | kdc-host | same |
| `--domainname` | kdc.example | (none) | differs |
| `--group-add 4321` | 0 1 2 3 4 6 10 11 20 26 27 4321 | 0 1 2 3 4 6 10 11 20 26 27 | differs |
| `--oom-score-adj 500` | 500 | 1000 | differs |
| `--network none` | lo | docker: Error response from daemon: {"message":"network none | differs |
| `--device /dev/fuse` | /dev/fuse | docker: unknown server OS:   Run 'docker run --help' for mor | differs |
| `--health-cmd false (State.Health)` | unhealthy | healthy | differs |
| `--stop-signal (Config.StopSignal)` | [SIGUSR1] | [] | differs |
| `stop -t 2 (seconds taken)` | 2 | 0 | differs |

