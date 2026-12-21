# Vercel to Linux · move a Next.js service behind Nginx

[All engineering labs](README.md) · [Migration runbooks](migrations.md)

Rebuild a synthetic Next.js application from source, package its standalone server and switch a private Nginx upstream. Blue represents the existing platform and green represents the replacement. No Vercel account, domain change or customer data is involved.

**Requirements** · Docker Engine, Bash, jq and curl. Allow time for Node packages and Docker images. See the [production procedure](migrations.md) for environments, scheduled jobs, TLS and DNS.

## Prepare

Start a fresh Bash session in a disposable Ubuntu VM. Follow the [common setup](README.md#run-a-lab) before running these commands. Stay in this shell and work in order.

```bash
mkdir -p pages/api public proxy
echo '{"private":true,"scripts":{"build":"next build --webpack"}}' > package.json
echo "module.exports={output:'standalone',experimental:{cpus:1}}" > next.config.js
echo 'export default function Home(){return <main>Dispatch portal</main>}' > pages/index.js
cat > pages/api/health.js <<'EOF'
export default function health(req,res) {
  res.setHeader("Cache-Control","no-store")
  res.status(process.env.READY === "yes" ? 200 : 503)
     .json({region:process.env.REGION, release:process.env.RELEASE})
}
EOF
echo 'dispatch asset' > public/probe.txt
echo '{"rewrites":[{"source":"/ready","destination":"/api/health"}]}' > vercel.json
printf 'READY=yes\nREGION=lab\n' > runtime.env
printf 'runtime.env\n.git\nnode_modules\n.next\nproxy\n' > .dockerignore
cat > Dockerfile <<'EOF'
FROM node:22-bookworm-slim AS build
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
COPY package*.json ./
RUN npm ci --no-audit --no-fund
COPY pages ./pages
COPY next.config.js .
COPY public ./public
RUN npm run build
FROM node:22-bookworm-slim
WORKDIR /app
ENV HOSTNAME=0.0.0.0 PORT=3000 NODE_ENV=production NEXT_TELEMETRY_DISABLED=1
COPY --from=build --chown=node:node /app/.next/standalone ./
COPY --from=build --chown=node:node /app/.next/static ./.next/static
COPY --from=build --chown=node:node /app/public ./public
USER node
CMD ["node","server.js"]
EOF
cat > upstream <<'EOF'
#!/bin/bash
set -eu
case "$1" in blue|green) ;; *) exit 1 ;; esac
cat > proxy/site.tmp <<NGINX
server {
  listen 80;
  location = /ready { proxy_pass http://$1:3000/api/health; }
  location / {
    proxy_set_header Host \$host;
    proxy_set_header X-Forwarded-Proto \$scheme;
    proxy_pass http://$1:3000;
  }
}
NGINX
mv proxy/site.tmp proxy/site.conf
EOF
chmod 700 upstream
docker network create "$LAB"
```

## vercel-01 · Inventory the application source

```bash
find pages public -type f | sort
```

**Check** · Include server routes and public files.

<!-- expect: pages/api/health.js -->
![Terminal output for vercel-01 · Inventory the application source](screens/vercel-01.png)

## vercel-02 · Locate platform-only rewrites

```bash
jq -r '.rewrites[]|[.source,.destination]|join(" -> ")' vercel.json
```

**Check** · Move the rule to the proxy.

<!-- expect: /ready -> /api/health -->
![Terminal output for vercel-02 · Locate platform-only rewrites](screens/vercel-02.png)

## vercel-03 · Inventory required environment names

```bash
cut -d= -f1 runtime.env
```

**Check** · Keep runtime values out of the report.

<!-- expect: REGION -->
![Terminal output for vercel-03 · Inventory required environment names](screens/vercel-03.png)

## vercel-04 · Find build-time browser variables

```bash
if grep -r NEXT_PUBLIC_ pages; then exit 1; else echo 'no public build variables'; fi
```

**Check** · This fixture reads only server-side values.

<!-- expect: no public -->
![Terminal output for vercel-04 · Find build-time browser variables](screens/vercel-04.png)

## vercel-05 · Protect the container build context

```bash
grep -x runtime.env .dockerignore
```

**Check** · Check exclusions before packaging.

<!-- expect: runtime.env -->
![Terminal output for vercel-05 · Protect the container build context](screens/vercel-05.png)

## vercel-06 · Resolve the lab dependencies

```bash
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/app" -w /app node:22-bookworm-slim npm install --package-lock-only --no-audit --no-fund next@16 react@19 react-dom@19; test -s package-lock.json && echo locked
```

**Check** · Use the existing lockfile for an actual application.

<!-- expect: locked -->
![Terminal output for vercel-06 · Resolve the lab dependencies](screens/vercel-06.png)

## vercel-07 · Record exact framework versions

```bash
jq -r '.packages["node_modules/next"].version,.packages["node_modules/react"].version' package-lock.json
```

**Check** · Keep the lockfile with the application source.

<!-- expect: ^16\. -->
![Terminal output for vercel-07 · Record exact framework versions](screens/vercel-07.png)

## vercel-08 · Review the standalone runtime

```bash
grep -E 'standalone|static|public|USER' Dockerfile
```

**Check** · All three asset categories must reach the runtime image.

<!-- expect: USER node -->
![Terminal output for vercel-08 · Review the standalone runtime](screens/vercel-08.png)

## vercel-09 · Build a Linux production image

```bash
docker build -q -t "$LAB:next" .
```

**Check** · Both build and packaging stages must succeed.

<!-- expect: sha256: -->
![Terminal output for vercel-09 · Build a Linux production image](screens/vercel-09.png)

## vercel-10 · Verify non-root ownership

```bash
docker run --rm "$LAB:next" id
```

**Check** · The runtime uses the node account.

<!-- expect: node -->
![Terminal output for vercel-10 · Verify non-root ownership](screens/vercel-10.png)

## vercel-11 · Launch the blue baseline

```bash
docker run -d --name "$LAB-blue" --network "$LAB" --network-alias blue --env-file runtime.env -e RELEASE=blue "$LAB:next"; docker inspect -f '{{.State.Status}}' "$LAB-blue"
```

**Check** · Blue occupies the existing service slot.

<!-- expect: running -->
![Terminal output for vercel-11 · Launch the blue baseline](screens/vercel-11.png)

## vercel-12 · Translate the routing rule

```bash
./upstream blue; cat proxy/site.conf
```

**Check** · The ready path maps to the application API.

<!-- expect: blue:3000/api/health -->
![Terminal output for vercel-12 · Translate the routing rule](screens/vercel-12.png)

## vercel-13 · Start the local reverse proxy

```bash
docker run -d --name "$LAB-proxy" --network "$LAB" -v "$PWD/proxy:/etc/nginx/conf.d:ro" -p 127.0.0.1::80 nginx:alpine; docker port "$LAB-proxy" 80 | tee address
```

**Check** · Only a loopback port should be published.

<!-- expect: 127.0.0.1: -->
![Terminal output for vercel-13 · Start the local reverse proxy](screens/vercel-13.png)

## vercel-14 · Check proxy syntax

```bash
docker exec "$LAB-proxy" nginx -t
```

**Check** · Fix any invalid upstream before proceeding.

<!-- expect: successful -->
![Terminal output for vercel-14 · Check proxy syntax](screens/vercel-14.png)

## vercel-15 · Test the baseline API

```bash
curl --retry 8 --retry-connrefused -fsS "http://$(cat address)/ready" | jq -r .release
```

**Check** · Baseline must return a successful blue response.

<!-- expect: blue -->
![Terminal output for vercel-15 · Test the baseline API](screens/vercel-15.png)

## vercel-16 · Fetch a public asset

```bash
curl -fsS "http://$(cat address)/probe.txt"
```

**Check** · A missing public directory would cause a 404.

<!-- expect: dispatch asset -->
![Terminal output for vercel-16 · Fetch a public asset](screens/vercel-16.png)

## vercel-17 · Validate generated page content

```bash
curl -fsS "http://$(cat address)/" | grep -o 'Dispatch portal'
```

**Check** · Verify the rendered page separately from the API.

<!-- expect: Dispatch portal -->
![Terminal output for vercel-17 · Validate generated page content](screens/vercel-17.png)

## vercel-18 · Launch an intentionally unready candidate

```bash
docker run -d --name "$LAB-green" --network "$LAB" --network-alias green -p 127.0.0.1::3000 -e READY=no -e RELEASE=green "$LAB:next"; docker port "$LAB-green" 3000 | tee candidate
```

**Check** · The candidate has a separate local test port.

<!-- expect: 127.0.0.1: -->
![Terminal output for vercel-18 · Launch an intentionally unready candidate](screens/vercel-18.png)

## vercel-19 · Block the failed release

```bash
sleep 2; curl --retry-connrefused --retry 2 -sS -o /dev/null -w '%{http_code}\n' "http://$(cat candidate)/api/health"
```

**Check** · The candidate is running but cannot receive traffic.

<!-- expect: 503 -->
![Terminal output for vercel-19 · Block the failed release](screens/vercel-19.png)

## vercel-20 · Check customer traffic is unaffected

```bash
curl -fsS "http://$(cat address)/ready" | jq -r .release
```

**Check** · The proxy still points to blue.

<!-- expect: blue -->
![Terminal output for vercel-20 · Check customer traffic is unaffected](screens/vercel-20.png)

## vercel-21 · Correct the candidate environment

```bash
docker rm -f "$LAB-green"; docker run -d --name "$LAB-green" --network "$LAB" --network-alias green -p 127.0.0.1::3000 --env-file runtime.env -e RELEASE=green "$LAB:next"; docker port "$LAB-green" 3000 | tee candidate
```

**Check** · Use the newly assigned port.

<!-- expect: 127.0.0.1: -->
![Terminal output for vercel-21 · Correct the candidate environment](screens/vercel-21.png)

## vercel-22 · Validate the new runtime configuration

```bash
sleep 2; curl --retry 6 --retry-connrefused -fsS "http://$(cat candidate)/api/health" | jq -e '.region=="lab" and .release=="green"'
```

**Check** · Both runtime inputs now match.

<!-- expect: true -->
![Terminal output for vercel-22 · Validate the new runtime configuration](screens/vercel-22.png)

## vercel-23 · Compare static assets byte for byte

```bash
curl -fsS "http://$(cat candidate)/probe.txt" | cmp - public/probe.txt && echo identical
```

**Check** · Assets and code must belong to the same build.

<!-- expect: identical -->
![Terminal output for vercel-23 · Compare static assets byte for byte](screens/vercel-23.png)

## vercel-24 · Stage the replacement upstream

```bash
./upstream green; docker exec "$LAB-proxy" nginx -t
```

**Check** · Validate the candidate routing file before reload.

<!-- expect: successful -->
![Terminal output for vercel-24 · Stage the replacement upstream](screens/vercel-24.png)

## vercel-25 · Switch the local route

```bash
docker exec "$LAB-proxy" nginx -s reload; sleep 1; curl -fsS "http://$(cat address)/ready" | jq -r .release
```

**Check** · Traffic reaches green through the original address.

<!-- expect: green -->
![Terminal output for vercel-25 · Switch the local route](screens/vercel-25.png)

## vercel-26 · Check health responses cannot be cached

```bash
curl -fsS -D - -o /dev/null "http://$(cat address)/ready" | grep -i cache-control
```

**Check** · A stale readiness response can hide a failure.

<!-- expect: no-store -->
![Terminal output for vercel-26 · Check health responses cannot be cached](screens/vercel-26.png)

## vercel-27 · Review proxy access records

```bash
docker logs "$LAB-proxy" 2>&1 | grep 'GET /ready' | tail -3
```

**Check** · Confirm recent requests succeeded after the switch.

<!-- expect: 200 -->
![Terminal output for vercel-27 · Review proxy access records](screens/vercel-27.png)

## vercel-28 · Exercise a controlled rollback

```bash
./upstream blue; docker exec "$LAB-proxy" nginx -t && docker exec "$LAB-proxy" nginx -s reload; sleep 1; curl -fsS "http://$(cat address)/ready" | jq -r .release
```

**Check** · The original release remains a valid fallback.

<!-- expect: blue -->
![Terminal output for vercel-28 · Exercise a controlled rollback](screens/vercel-28.png)

## vercel-29 · Confirm the fallback serves static files

```bash
curl -fsS "http://$(cat address)/probe.txt" | cmp - public/probe.txt && echo 'rollback passed'
```

**Check** · Test content as well as availability.

<!-- expect: rollback passed -->
![Terminal output for vercel-29 · Confirm the fallback serves static files](screens/vercel-29.png)

## vercel-30 · Record a reproducible handoff

```bash
sha256sum Dockerfile package-lock.json proxy/site.conf; docker image inspect "$LAB:next" -f '{{.Id}}'
```

**Check** · Keep the release ID and the final routing state.

<!-- expect: sha256: -->
![Terminal output for vercel-30 · Record a reproducible handoff](screens/vercel-30.png)

## Finish

```bash
docker rm -f "$LAB-proxy" "$LAB-green" "$LAB-blue" 2>/dev/null || true
docker network rm "$LAB"
docker image rm "$LAB:next" 2>/dev/null || true
```
