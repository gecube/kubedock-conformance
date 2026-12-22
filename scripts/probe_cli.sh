#!/bin/bash
# usage: probe_cli.sh <DOCKER_HOST> ; prints one block per command
export DOCKER_HOST=$1
docker pull -q alpine:3.22 >/dev/null 2>&1
docker rm -f kdc-t >/dev/null 2>&1
docker create --name kdc-t alpine:3.22 sleep 600 >/dev/null && docker start kdc-t >/dev/null
c() { local out; out=$(timeout 60 bash -c "$1" 2>&1 </dev/null); local rc=$?; printf '### %s\n[exit %s] %s\n' "$1" "$rc" "$(echo "$out" | head -3 | cut -c1-200 | tr '\n' '|')"; }
c "docker system df"
c "docker image history alpine:3.22"
c "docker search --limit 1 alpine"
c "docker top kdc-t"
c "docker stats --no-stream kdc-t"
c "docker pause kdc-t"
c "docker update --memory 64m kdc-t"
c "docker container diff kdc-t"
c "docker export kdc-t > /dev/null"
c "docker commit kdc-t kdconf/commit:1"
c "docker tag alpine:3.22 kdconf/tag:1"
c "docker save -o /dev/null alpine:3.22"
c "printf 'FROM alpine:3.22\n' | docker build -q -"
c "docker plugin ls"
c "docker node ls"
c "docker container prune -f"
c "docker rmi kdconf/does-not-exist:1"
c "docker rmi alpine:3.22"
c "docker image inspect kdconf/does-not-exist:1 --format '{{.Id}}'"
c "docker pull kdconf/does-not-exist:1"
c "docker run --rm kdconf/does-not-exist:1 true"
docker rm -f kdc-t >/dev/null 2>&1
