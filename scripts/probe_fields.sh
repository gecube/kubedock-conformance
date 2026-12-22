#!/bin/bash
# usage: probe_fields.sh <DOCKER_HOST>; each case: docker run with a flag, observed from inside
export DOCKER_HOST=$1
I=alpine:3.22
cases=(
"control||id -u; hostname | cut -c1-0; echo ok"
"--privileged|--privileged|grep CapEff /proc/self/status"
"--cap-add NET_ADMIN|--cap-add NET_ADMIN|grep CapEff /proc/self/status"
"--cap-drop ALL|--cap-drop ALL|grep CapEff /proc/self/status"
"--read-only|--read-only|touch /x 2>/dev/null && echo writable || echo read-only"
"--tmpfs /data|--tmpfs /data|grep -c ' /data ' /proc/mounts"
"--add-host|--add-host kdc.example:10.1.2.3|grep -c kdc.example /etc/hosts"
"--dns|--dns 9.9.9.9|grep -c 9.9.9.9 /etc/resolv.conf"
"--shm-size 256m|--shm-size 256m|df -k /dev/shm | awk 'NR==2{print \$2}'"
"--ulimit nofile|--ulimit nofile=1024:2048|ulimit -n"
"--init|--init|cat /proc/1/comm"
"--sysctl|--sysctl net.ipv4.ip_unprivileged_port_start=1234|cat /proc/sys/net/ipv4/ip_unprivileged_port_start"
"--pids-limit 50|--pids-limit 50|cat /sys/fs/cgroup/pids.max"
"--memory 64m|--memory 64m|cat /sys/fs/cgroup/memory.max"
"--cpus 0.5|--cpus 0.5|cat /sys/fs/cgroup/cpu.max"
"--user 1234|--user 1234|id -u"
"--workdir /tmp|--workdir /tmp|pwd"
"--hostname|--hostname kdc-host|hostname"
"--domainname|--domainname kdc.example|cat /proc/sys/kernel/domainname"
"--group-add 4321|--group-add 4321|id -G"
"--oom-score-adj 500|--oom-score-adj 500|cat /proc/self/oom_score_adj"
"--security-opt seccomp=unconfined|--security-opt seccomp=unconfined|grep Seccomp: /proc/self/status"
"--network none|--network none|ls /sys/class/net | tr '\n' ' '"
"--device /dev/fuse|--device /dev/fuse|ls /dev/fuse 2>&1 | head -1"
"--stop-signal (inspect)|--stop-signal SIGUSR1|echo ok"
)
for c in "${cases[@]}"; do
  IFS='|' read -r name flags obs <<< "$c"
  out=$(timeout 150 docker run --rm $flags $I sh -c "$obs" 2>&1 | tr '\n' ' ' | cut -c1-120); rc=$?
  printf '%s\t%s\n' "$name" "$out"
done
# healthcheck: docker reports a health state that testcontainers can wait on
docker rm -f kdc-h >/dev/null 2>&1
docker run -d --name kdc-h --health-cmd true --health-interval 1s $I sleep 60 >/dev/null 2>&1
sleep 8
printf '%s\t%s\n' "--health-cmd (State.Health)" "$(docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}no health{{end}}' kdc-h 2>&1)"
printf '%s\t%s\n' "--stop-signal (Config.StopSignal)" "$(docker create --stop-signal SIGUSR1 $I true 2>/dev/null | xargs -I{} docker inspect -f '[{{.Config.StopSignal}}]' {} 2>&1)"
docker rm -f kdc-h >/dev/null 2>&1
# stop -t: docker waits t seconds for a process that ignores SIGTERM
docker rm -f kdc-s >/dev/null 2>&1
docker run -d --name kdc-s $I sh -c "trap '' TERM; sleep 600" >/dev/null 2>&1; sleep 6
s=$(date +%s); docker stop -t 2 kdc-s >/dev/null 2>&1; e=$(date +%s)
printf '%s\t%s\n' "stop -t 2 (seconds taken)" "$((e-s))"
docker rm -f kdc-s >/dev/null 2>&1
