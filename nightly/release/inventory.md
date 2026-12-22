# kubedock vs Docker Engine API 1.44: static inventory

Source: moby `api/swagger.yaml` at v25.0.0 (API 1.44); kubedock `kubedock`.

## Endpoints

| status | operations |
|---|---|
| 501 | 13 |
| caught by `/images/:image/*json` -> common.ImageJSON | 5 |
| implemented | 40 |
| not routed | 49 |

### 501

| tag | method | path | operation |
|---|---|---|---|
| Container | GET | `/containers/{id}/attach/ws` | ContainerAttachWebsocket |
| Container | GET | `/containers/{id}/changes` | ContainerChanges |
| Container | GET | `/containers/{id}/export` | ContainerExport |
| Container | GET | `/containers/{id}/stats` | ContainerStats |
| Container | GET | `/containers/{id}/top` | ContainerTop |
| Container | POST | `/containers/prune` | ContainerPrune |
| Container | POST | `/containers/{id}/pause` | ContainerPause |
| Container | POST | `/containers/{id}/unpause` | ContainerUnpause |
| Container | POST | `/containers/{id}/update` | ContainerUpdate |
| Image | POST | `/build` | ImageBuild |
| Image | POST | `/images/load` | ImageLoad |
| Image | POST | `/images/{name}/push` | ImagePush |
| Image | POST | `/images/{name}/tag` | ImageTag |

### caught by `/images/:image/*json` -> common.ImageJSON

| tag | method | path | operation |
|---|---|---|---|
| Image | GET | `/images/get` | ImageGetAll (caught by `/images/:image/*json` -> common.ImageJSON) |
| Image | GET | `/images/search` | ImageSearch (caught by `/images/:image/*json` -> common.ImageJSON) |
| Image | GET | `/images/{name}/get` | ImageGet (caught by `/images/:image/*json` -> common.ImageJSON) |
| Image | GET | `/images/{name}/history` | ImageHistory (caught by `/images/:image/*json` -> common.ImageJSON) |
| Image | GET | `/images/{name}/json` | ImageInspect (caught by `/images/:image/*json` -> common.ImageJSON) |

### not routed

| tag | method | path | operation |
|---|---|---|---|
| Config | DELETE | `/configs/{id}` | ConfigDelete |
| Config | GET | `/configs` | ConfigList |
| Config | GET | `/configs/{id}` | ConfigInspect |
| Config | POST | `/configs/create` | ConfigCreate |
| Config | POST | `/configs/{id}/update` | ConfigUpdate |
| Distribution | GET | `/distribution/{name}/json` | DistributionInspect |
| Image | DELETE | `/images/{name}` | ImageDelete |
| Image | POST | `/build/prune` | BuildPrune |
| Image | POST | `/commit` | ImageCommit |
| Node | DELETE | `/nodes/{id}` | NodeDelete |
| Node | GET | `/nodes` | NodeList |
| Node | GET | `/nodes/{id}` | NodeInspect |
| Node | POST | `/nodes/{id}/update` | NodeUpdate |
| Plugin | DELETE | `/plugins/{name}` | PluginDelete |
| Plugin | GET | `/plugins` | PluginList |
| Plugin | GET | `/plugins/privileges` | GetPluginPrivileges |
| Plugin | GET | `/plugins/{name}/json` | PluginInspect |
| Plugin | POST | `/plugins/create` | PluginCreate |
| Plugin | POST | `/plugins/pull` | PluginPull |
| Plugin | POST | `/plugins/{name}/disable` | PluginDisable |
| Plugin | POST | `/plugins/{name}/enable` | PluginEnable |
| Plugin | POST | `/plugins/{name}/push` | PluginPush |
| Plugin | POST | `/plugins/{name}/set` | PluginSet |
| Plugin | POST | `/plugins/{name}/upgrade` | PluginUpgrade |
| Secret | DELETE | `/secrets/{id}` | SecretDelete |
| Secret | GET | `/secrets` | SecretList |
| Secret | GET | `/secrets/{id}` | SecretInspect |
| Secret | POST | `/secrets/create` | SecretCreate |
| Secret | POST | `/secrets/{id}/update` | SecretUpdate |
| Service | DELETE | `/services/{id}` | ServiceDelete |
| Service | GET | `/services` | ServiceList |
| Service | GET | `/services/{id}` | ServiceInspect |
| Service | GET | `/services/{id}/logs` | ServiceLogs |
| Service | POST | `/services/create` | ServiceCreate |
| Service | POST | `/services/{id}/update` | ServiceUpdate |
| Session | POST | `/session` | Session |
| Swarm | GET | `/swarm` | SwarmInspect |
| Swarm | GET | `/swarm/unlockkey` | SwarmUnlockkey |
| Swarm | POST | `/swarm/init` | SwarmInit |
| Swarm | POST | `/swarm/join` | SwarmJoin |
| Swarm | POST | `/swarm/leave` | SwarmLeave |
| Swarm | POST | `/swarm/unlock` | SwarmUnlock |
| Swarm | POST | `/swarm/update` | SwarmUpdate |
| System | GET | `/system/df` | SystemDataUsage |
| System | POST | `/auth` | SystemAuth |
| Task | GET | `/tasks` | TaskList |
| Task | GET | `/tasks/{id}` | TaskInspect |
| Task | GET | `/tasks/{id}/logs` | TaskLogs |
| Volume | PUT | `/volumes/{name}` | VolumeUpdate |

## Request body fields kubedock never reads (dropped silently by encoding/json)

| endpoint | part | kubedock struct | read / spec | not read |
|---|---|---|---|---|
| POST `/containers/create` | config | `ContainerCreateRequest` | 11/25 | ArgsEscaped, AttachStderr, AttachStdin, AttachStdout, Domainname, Healthcheck, MacAddress, NetworkDisabled, OnBuild, Shell, StopSignal, StopTimeout, Volumes, WorkingDir |
| POST `/containers/create` | HostConfig | `HostConfig` | 7/70 | Annotations, BlkioDeviceReadBps, BlkioDeviceReadIOps, BlkioDeviceWriteBps, BlkioDeviceWriteIOps, BlkioWeight, BlkioWeightDevice, CapAdd, CapDrop, Cgroup, CgroupParent, CgroupnsMode, ConsoleSize, ContainerIDFile, CpuCount, CpuPercent, CpuPeriod, CpuQuota, CpuRealtimePeriod, CpuRealtimeRuntime, CpuShares, CpusetCpus, CpusetMems, DeviceCgroupRules, DeviceRequests, Devices, Dns, DnsOptions, DnsSearch, ExtraHosts, GroupAdd, IOMaximumBandwidth, IOMaximumIOps, Init, IpcMode, Isolation, KernelMemoryTCP, Links, LogConfig, MaskedPaths, MemoryReservation, MemorySwap, MemorySwappiness, OomKillDisable, OomScoreAdj, PidMode, PidsLimit, Privileged, PublishAllPorts, ReadonlyPaths, ReadonlyRootfs, RestartPolicy, Runtime, SecurityOpt, ShmSize, StorageOpt, Sysctls, Tmpfs, UTSMode, Ulimits, UsernsMode, VolumeDriver, VolumesFrom |
| POST `/containers/create` | HostConfig.Mounts[] | `Mount` | 4/8 | BindOptions, Consistency, TmpfsOptions, VolumeOptions |
| POST `/containers/create` | HostConfig.PortBindings[][] | `PortBinding` | 1/2 | HostIp |
| POST `/containers/create` | NetworkingConfig | `NetworkingConfig` | 1/1 | - |
| POST `/containers/create` | NetworkingConfig.EndpointsConfig{} | `EndpointConfig` | 2/14 | DNSNames, DriverOpts, EndpointID, Gateway, GlobalIPv6Address, GlobalIPv6PrefixLen, IPAMConfig, IPAddress, IPPrefixLen, IPv6Gateway, Links, MacAddress |
| POST `/containers/{id}/exec` | ExecConfig | `ContainerExecRequest` | 6/11 | ConsoleSize, DetachKeys, Privileged, User, WorkingDir |
| POST `/exec/{id}/start` | ExecStartConfig | `ExecStartRequest` | 2/3 | ConsoleSize |
| POST `/volumes/create` | VolumeCreateOptions | `VolumeCreateRequest` | 2/5 | ClusterVolumeSpec, Driver, DriverOpts |
| POST `/networks/create` | NetworkCreateRequest | `NetworkCreateRequest` | 2/10 | Attachable, CheckDuplicate, Driver, EnableIPv6, IPAM, Ingress, Internal, Options |
| POST `/networks/{id}/connect` | body | `NetworkConnectRequest` | 2/2 | - |
| POST `/networks/{id}/connect` | EndpointConfig | `EndpointConfig` | 2/14 | DNSNames, DriverOpts, EndpointID, Gateway, GlobalIPv6Address, GlobalIPv6PrefixLen, IPAMConfig, IPAddress, IPPrefixLen, IPv6Gateway, Links, MacAddress |
| POST `/networks/{id}/disconnect` | body | `NetworkDisconnectRequest` | 1/2 | Force |

## Query parameters kubedock's handler does not read

Only the handler function itself is searched; a parameter read in a helper shows up here too, so check before acting.

| endpoint | handler | not read | read |
|---|---|---|---|
| GET `/containers/json` | docker.ContainerList | all, limit, size | filters |
| POST `/containers/create` | docker.ContainerCreate | name, platform | - |
| GET `/containers/{id}/json` | docker.ContainerInfo | size | - |
| GET `/containers/{id}/logs` | common.ContainerLogs | stdout, stderr, until | follow, since, tail, timestamps |
| POST `/containers/{id}/resize` | common.ContainerResize | h, w | - |
| POST `/containers/{id}/start` | common.ContainerStart | detachKeys | - |
| POST `/containers/{id}/stop` | common.ContainerStop | signal, t | - |
| POST `/containers/{id}/restart` | common.ContainerRestart | signal | t |
| POST `/containers/{id}/attach` | common.ContainerAttach | detachKeys, logs | stderr, stdin, stdout, stream |
| DELETE `/containers/{id}` | docker.ContainerDelete | v, force, link | - |
| GET `/images/json` | common.ImageList | all, filters, shared-size, digests | - |
| POST `/images/create` | docker.ImageCreate | fromSrc, repo, message, changes, platform | fromImage, tag |
| GET `/images/search` | common.ImageJSON | term, limit, filters | - |
| POST `/images/prune` | docker.ImagesPrune | filters | - |
| GET `/events` | docker.Events | since, until | filters |
| GET `/images/get` | common.ImageJSON | names | - |
| POST `/exec/{id}/resize` | common.ExecResize | h, w | - |
| DELETE `/volumes/{name}` | docker.VolumesDelete | force | - |
| GET `/networks/{id}` | docker.NetworksInfo | verbose, scope | - |
| POST `/networks/prune` | docker.NetworksPrune | filters | - |
