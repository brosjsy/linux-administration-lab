# Docker · operate a two-service application

[All engineering labs](README.md) · [Migration runbooks](migrations.md)

A release needs a private backend, a public-facing test port and durable data. Exercise resource limits, DNS, a failed health check, backup, restore and rollback. All ports bind to loopback.

**Requirements** · Docker Engine with Compose v2, curl and Python 3. Use a disposable VM with a local Docker socket.

## Prepare

Start a fresh Bash session in a disposable Ubuntu VM. Follow the [common setup](README.md#run-a-lab) before running these commands. Stay in this shell and work in order.

```bash
printf '#!/bin/bash\nexec docker compose -p "$LAB" "$@"\n' > dc
chmod 700 dc
mkdir src
echo 'release-blue' > src/index.html
echo healthy > src/health
cat > Dockerfile <<'EOF'
FROM python:3.12-alpine
WORKDIR /app
COPY src/ .
USER 10001:10001
CMD ["python","-m","http.server","8080"]
EOF
printf '*\n!src/\n!src/**\n!Dockerfile\n' > .dockerignore
cat > compose.yaml <<'EOF'
services:
  web:
    image: lab-web:blue
    build: .
    ports: ["127.0.0.1::8080"]
    read_only: true
    cap_drop: [ALL]
    mem_limit: 96m
    pids_limit: 64
    tmpfs: [/tmp]
    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://127.0.0.1:8080/health"]
      interval: 2s
      timeout: 1s
      retries: 3
  worker:
    image: python:3.12-alpine
    command: ["sleep","3600"]
    volumes: ["queue:/queue"]
volumes:
  queue:
EOF
sed -i "s/lab-web:blue/$LAB:blue/" compose.yaml
```

## docker-01 · Confirm the Docker daemon is reachable

```bash
docker version --format 'server={{.Server.Version}}'
```

**Check** · Record the server version before the change.

<!-- expect: server= -->
![Terminal output for docker-01 · Confirm the Docker daemon is reachable](screens/docker-01.png)

## docker-02 · Validate the deployment graph

```bash
./dc config --services
```

**Check** · Expect web and worker only.

<!-- expect: worker -->
![Terminal output for docker-02 · Validate the deployment graph](screens/docker-02.png)

## docker-03 · Find files allowed in the build

```bash
cat .dockerignore && find src -type f
```

**Check** · Only the intended application files should enter the build.

<!-- expect: src/health -->
![Terminal output for docker-03 · Find files allowed in the build](screens/docker-03.png)

## docker-04 · Build the blue release

```bash
docker build -q -t "$LAB:blue" .
```

**Check** · Record the immutable local image ID.

<!-- expect: sha256: -->
![Terminal output for docker-04 · Build the blue release](screens/docker-04.png)

## docker-05 · Verify the default runtime user

```bash
docker image inspect "$LAB:blue" -f '{{.Config.User}}'
```

**Check** · The web image runs without root.

<!-- expect: 10001:10001 -->
![Terminal output for docker-05 · Verify the default runtime user](screens/docker-05.png)

## docker-06 · Inspect the entry command

```bash
docker image inspect "$LAB:blue" -f '{{json .Config.Cmd}}'
```

**Check** · Check port 8080 before publishing it.

<!-- expect: http.server -->
![Terminal output for docker-06 · Inspect the entry command](screens/docker-06.png)

## docker-07 · Start and wait for application health

```bash
./dc up -d --wait --wait-timeout 60
./dc ps --services --status running
```

**Check** · Both services must be running.

<!-- expect: worker -->
![Terminal output for docker-07 · Start and wait for application health](screens/docker-07.png)

## docker-08 · Discover the loopback address

```bash
./dc port web 8080 | tee address
```

**Check** · Use the assigned host port.

<!-- expect: 127.0.0.1: -->
![Terminal output for docker-08 · Discover the loopback address](screens/docker-08.png)

## docker-09 · Verify the external response

```bash
curl -fsS "http://$(cat address)/"
```

**Check** · The blue build serves the page.

<!-- expect: release-blue -->
![Terminal output for docker-09 · Verify the external response](screens/docker-09.png)

## docker-10 · Confirm service discovery

```bash
./dc exec -T worker python -c "import socket; print('web',socket.gethostbyname('web'))"
```

**Check** · The service name resolves on the Compose network.

<!-- expect: web [0-9] -->
![Terminal output for docker-10 · Confirm service discovery](screens/docker-10.png)

## docker-11 · Test the internal route

```bash
./dc exec -T worker wget -qO- http://web:8080/health
```

**Check** · Peer traffic uses the container port.

<!-- expect: healthy -->
![Terminal output for docker-11 · Test the internal route](screens/docker-11.png)

## docker-12 · Audit process ownership

```bash
./dc exec -T web id
```

**Check** · The live UID must match the image.

<!-- expect: uid=10001 -->
![Terminal output for docker-12 · Audit process ownership](screens/docker-12.png)

## docker-13 · Prove the root filesystem is read-only

```bash
docker inspect "$(./dc ps -q web)" -f 'read-only={{.HostConfig.ReadonlyRootfs}}'
```

**Check** · Inspect the actual running container.

<!-- expect: read-only=true -->
![Terminal output for docker-13 · Prove the root filesystem is read-only](screens/docker-13.png)

## docker-14 · Test temporary scratch space

```bash
./dc exec -T web sh -c 'echo ok > /tmp/probe && cat /tmp/probe'
```

**Check** · The tmpfs remains writable.

<!-- expect: ok -->
![Terminal output for docker-14 · Test temporary scratch space](screens/docker-14.png)

## docker-15 · Check memory and PID limits

```bash
docker inspect "$(./dc ps -q web)" -f '{{.HostConfig.Memory}} bytes, {{.HostConfig.PidsLimit}} pids'
```

**Check** · Compare against 96 MiB and 64 processes.

<!-- expect: 100663296 bytes, 64 -->
![Terminal output for docker-15 · Check memory and PID limits](screens/docker-15.png)

## docker-16 · Audit dropped capabilities

```bash
docker inspect "$(./dc ps -q web)" -f '{{json .HostConfig.CapDrop}}'
```

**Check** · All optional capabilities are dropped.

<!-- expect: ALL -->
![Terminal output for docker-16 · Audit dropped capabilities](screens/docker-16.png)

## docker-17 · Trace a missing route

```bash
curl -s -o /dev/null -w '%{http_code}\n' "http://$(cat address)/missing"
./dc logs --no-color web | grep /missing | tail -1
```

**Check** · The 404 must correspond to the same route.

<!-- expect: 404 -->
![Terminal output for docker-17 · Trace a missing route](screens/docker-17.png)

## docker-18 · Write a sample queue item

```bash
./dc exec -T worker sh -c 'echo job-42 > /queue/jobs && cat /queue/jobs'
```

**Check** · The worker stores the item on its named volume.

<!-- expect: job-42 -->
![Terminal output for docker-18 · Write a sample queue item](screens/docker-18.png)

## docker-19 · Take a portable backup

```bash
./dc exec -T worker tar -C /queue -cf - jobs > queue.tar
tar -tf queue.tar
```

**Check** · The worker is idle so the file is stable.

<!-- expect: jobs -->
![Terminal output for docker-19 · Take a portable backup](screens/docker-19.png)

## docker-20 · Verify backup integrity

```bash
sha256sum queue.tar > queue.sum
sha256sum -c queue.sum
```

**Check** · Use independently protected manifests for real backups.

<!-- expect: OK -->
![Terminal output for docker-20 · Verify backup integrity](screens/docker-20.png)

## docker-21 · Replace the worker container

```bash
./dc up -d --no-deps --force-recreate worker
./dc exec -T worker cat /queue/jobs
```

**Check** · Data survives container replacement.

<!-- expect: job-42 -->
![Terminal output for docker-21 · Replace the worker container](screens/docker-21.png)

## docker-22 · Restore into a separate directory

```bash
mkdir restore
tar -C restore -xf queue.tar
cmp restore/jobs <(./dc exec -T worker cat /queue/jobs) && cat restore/jobs
```

**Check** · Do not overwrite the source during a restore test.

<!-- expect: job-42 -->
![Terminal output for docker-22 · Restore into a separate directory](screens/docker-22.png)

## docker-23 · Build a defective candidate

```bash
mv src/health src/disabled
echo release-green > src/index.html
docker build -q -t "$LAB:green" .
```

**Check** · The candidate lacks its readiness route.

<!-- expect: sha256: -->
![Terminal output for docker-23 · Build a defective candidate](screens/docker-23.png)

## docker-24 · Launch the candidate outside the active service

```bash
docker run -d --name "$LAB-candidate" -p 127.0.0.1::8080 "$LAB:green"
docker port "$LAB-candidate" 8080 | tee candidate
```

**Check** · The two host ports must differ.

<!-- expect: 127.0.0.1: -->
![Terminal output for docker-24 · Launch the candidate outside the active service](screens/docker-24.png)

## docker-25 · Catch a candidate readiness failure

```bash
curl --retry 5 --retry-connrefused -sS -o /dev/null -w '%{http_code}\n' "http://$(cat candidate)/health"
```

**Check** · Reject this build before switching requests.

<!-- expect: 404 -->
![Terminal output for docker-25 · Catch a candidate readiness failure](screens/docker-25.png)

## docker-26 · Prove the stable deployment still works

```bash
curl -fsS "http://$(cat address)/health"
```

**Check** · Blue is the rollback target.

<!-- expect: healthy -->
![Terminal output for docker-26 · Prove the stable deployment still works](screens/docker-26.png)

## docker-27 · Retire only the failed candidate

```bash
docker rm -f "$LAB-candidate"
./dc ps --services --status running
```

**Check** · The active service must remain up.

<!-- expect: web -->
![Terminal output for docker-27 · Retire only the failed candidate](screens/docker-27.png)

## docker-28 · Restore the source and verify its contents

```bash
mv src/disabled src/health
echo release-blue > src/index.html
cmp src/index.html <(curl -fsS "http://$(cat address)/") && cat src/index.html
```

**Check** · The source matches the live release.

<!-- expect: release-blue -->
![Terminal output for docker-28 · Restore the source and verify its contents](screens/docker-28.png)

## docker-29 · Inspect the final health record

```bash
docker inspect "$(./dc ps -q web)" -f '{{.State.Health.Status}}'
```

**Check** · Check the health field independently of the HTTP result.

<!-- expect: ^healthy$ -->
![Terminal output for docker-29 · Inspect the final health record](screens/docker-29.png)

## docker-30 · Document what cleanup will remove

```bash
./dc config --volumes
docker volume ls --filter "label=com.docker.compose.project=$LAB" --format '{{.Name}}'
```

**Check** · Only the disposable project queue should appear.

<!-- expect: _queue -->
![Terminal output for docker-30 · Document what cleanup will remove](screens/docker-30.png)

## Finish

```bash
docker rm -f "$LAB-candidate" 2>/dev/null || true
./dc down -v
docker image rm "$LAB:green" "$LAB:blue" 2>/dev/null || true
```
