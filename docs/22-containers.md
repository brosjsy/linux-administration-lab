# 22. Operate a containerized service

[20 workplace tasks with solutions and screenshots](../workplace/cases/22.md) · [All 620 tasks](../workplace/README.md)

**Ticket** | The process is running but clients receive HTTP 503. Prove what is wrong, restore readiness and keep the logs. Use a disposable Linux host with Python 3, curl, Docker Engine and the Compose plugin. For Ubuntu follow the [Engine installation guide](https://docs.docker.com/engine/install/ubuntu/). Use a local Docker context. The ports below are on the machine running Docker.

## Build and inspect

From the repository root, run these commands in one Bash session. Use an account already authorized for Docker or [rootless mode](https://docs.docker.com/engine/security/rootless/). The [Docker group](https://docs.docker.com/engine/install/linux-postinstall/) grants root-level privileges.

```bash
cd lab/ops
docker context show
docker version
docker compose version
docker compose config -q
docker compose up --build -d --wait status
docker compose ps
url="http://$(docker compose port status 8080)"
curl -i "$url/ready"
docker compose exec -T status id
docker stats --no-stream "$(docker compose ps -q status)"
```

Expect HTTP 200 and UID 10001. Read the [Dockerfile](../lab/ops/Dockerfile) and [Compose file](../lab/ops/compose.yaml). Only the Python file enters the build context. The service runs with no extra capabilities and a read-only root filesystem. A temporary filesystem provides scratch space. Docker assigns a free port on loopback. A container port and a host port can differ.

## Reproduce the incident and recover

```bash
docker compose exec -T status touch /tmp/drain
curl -i "$url/ready"
curl -i "$url/live"
curl -sS "$url/metrics"
docker compose logs --tail 10 status
# After three failed checks, inspect the health probe output.
docker inspect --format '{{json .State.Health}}' "$(docker compose ps -q status)"
docker compose exec -T status rm /tmp/drain
curl -fsS "$url/ready"
docker compose ps
```

The marker simulates maintenance. Readiness responds 503 while liveness stays 200. Health turns green on the next successful check. Record the status codes and the time to recovery. Explain why restarting a process would discard useful evidence.

**Clean up** with `docker compose down`. For an automated replay with alerts, run `bash verify.sh` from this directory. The script creates its own project and removes only its containers, volumes and locally built image. Continue to [monitoring](23-monitoring.md).

## Repeat with rootless Podman

On a Rocky Linux lab VM with Podman installed, run as an ordinary user from `lab/ops`. If prompted for the base image registry, select Docker Hub.

```bash
podman build -t localhost/linux-ops:lab .
podman run -d --name ops-podman --read-only --tmpfs /tmp:rw,mode=1777 -p 127.0.0.1:18080:8080 localhost/linux-ops:lab
curl -fsS http://127.0.0.1:18080/ready
podman logs ops-podman
podman rm -f ops-podman
```

Use a free port and a fresh container name. Compare `podman info` with `docker info`. Identify the runtime, storage path and user running each service. See the [Podman manual](https://docs.podman.io/en/latest/markdown/podman-run.1.html).
