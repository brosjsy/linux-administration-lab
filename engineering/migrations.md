# Migration runbooks for a Linux engineer

[Engineering index](README.md) · [30 Supabase exercises](supabase.md) · [30 Vercel exercises](vercel.md)

**Scope.** The two illustrated exercises use disposable services and synthetic data. This deployment checklist covers the additional steps for an authorized, hosted project. No hosted export, production change or DNS switch was performed. Replace example names only in a private environment.

## Choose a destination first

| Source and destination | What moves | What you must replace or reconfigure |
|---|---|---|
| Supabase Cloud to self-hosted Supabase | Database, user records, application schemas and supported platform data | Storage bytes, keys, API routes, provider settings, custom policies, Edge Functions, jobs, monitoring and backups |
| Supabase to ordinary PostgreSQL | Selected application schemas, rows, sequences, indexes, constraints and portable SQL | Auth, object service, Data API, Realtime, functions, policies using auth.uid(), jobs and client code |
| Vercel to a Linux VM | Application source, lockfile, build and portable server code | Routing, secrets, TLS, scheduled work, logging, caching and managed integrations |

When moving both layers, keep one endpoint stable at a time. First prove that the existing frontend works against the replacement backend in staging. Then rehearse the frontend move against that same backend. Assign an owner to every dependency and record the time at which the source stops accepting writes.

## A. Supabase Cloud to self-hosted Supabase

### 1. Agree on the outage and rollback limits

Name the application, database, network and incident owners. List the project reference, region, database size and version, storage totals per bucket, allowed downtime and maximum acceptable lost writes. An example rehearsal allows 45 minutes of downtime and zero committed writes lost. Measure the actual copy and verification time on staging. If the measured transfer exceeds the window, change the window or design and test a separate replication plan with a database specialist.

### 2. Establish independent recovery

Take the provider backup where available and complete an independent restore drill. Keep an encrypted, access-controlled copy of the database exports, application source commit, release configuration, function code, object manifests and rollback instructions. Do not rely on a database backup to recover object bytes. Keep the old project and its billing active through the rollback window.

### 3. Prepare the private workstation

Install Docker Engine and Compose, Git, the Supabase CLI, a compatible PostgreSQL client, rclone, jq and curl. Review the installed CLI help. The examples below use the CLI with the `--remote` option. Use a protected operator shell with command tracing disabled. Store database passwords using a restricted PostgreSQL passfile or a secret manager. Use validated TLS and direct or session-mode connections for database transfers. Never put secrets into Git, issue comments, screenshots or shell history. CLI arguments may be visible to local process monitors.

```bash
set +x
umask 077
export MOVE="$(mktemp -d)"
cd "$MOVE"
docker compose version
supabase --version
supabase db dump --help
pg_dump --version
psql --version
rclone version
```

Load `SCHEMA_SOURCE` and `TARGET_DB` from your approved connection profiles. The first is a connection URI understood by the installed Supabase CLI and psql. The second is the self-hosted session endpoint. Use two clearly labeled terminals. The following guard requires distinct secondary checks because two different hostnames can still reach one server.

```bash
: "${SCHEMA_SOURCE:?source required}" "${TARGET_DB:?target required}"
test "$SCHEMA_SOURCE" != "$TARGET_DB" || exit 1
for uri in "$SCHEMA_SOURCE" "$TARGET_DB"; do
  psql -X "$uri" -v ON_ERROR_STOP=1 -c \
    "SELECT current_database(), current_user, version(), pg_size_pretty(pg_database_size(current_database()))"
done
```

Run the two-endpoint check after provisioning the new stack in step 5. Confirm the target has no customer data and matches the approved host and project independently.

### 4. Inventory the source

```sql
SELECT extname, extversion FROM pg_extension ORDER BY 1;
SELECT schemaname, tablename, rowsecurity FROM pg_tables
 WHERE schemaname NOT IN ('pg_catalog','information_schema') ORDER BY 1,2;
SELECT schemaname, tablename, policyname, roles, cmd, qual, with_check
 FROM pg_policies ORDER BY 1,2,3;
SELECT event_object_schema, event_object_table, trigger_name
 FROM information_schema.triggers ORDER BY 1,2,3;
SELECT count(*) AS users FROM auth.users;
SELECT bucket_id, count(*), sum((metadata->>'size')::bigint)
 FROM storage.objects GROUP BY 1;
SELECT id, public, file_size_limit, allowed_mime_types FROM storage.buckets;
SELECT pubname, schemaname, tablename FROM pg_publication_tables ORDER BY 1,2,3;
SELECT schemaname, sequencename, last_value FROM pg_sequences ORDER BY 1,2;
```

Map every custom role and grant, migration history, exposed schema, identity provider, redirect URL, email template, scheduled job, webhook, signed URL consumer, queue, external extension and secret name. If pg_cron is installed, export job names, schedules, active flags and reviewed commands privately. Some cron commands contain credentials. Decide how to handle unsupported vector or analytics buckets before continuing.

### 5. Build an isolated target on Linux

Provision a patched host, persistent storage, TLS termination, private database access, off-host backups and monitoring. Keep Studio and administrative endpoints private. Use an approved self-hosted release and check its requirements against the source major version. Start with a new empty directory. The key generation commands below are for first installation only. Running them again can invalidate a working installation.

```bash
: "${SELF_HOSTED_TAG:?choose a reviewed self-hosted release tag}"
git clone --depth 1 --branch "$SELF_HOSTED_TAG" https://github.com/supabase/supabase.git upstream
mkdir stack
cp -a upstream/docker/. stack/
cd stack
printf 'ref=%s\n' "$SELF_HOSTED_TAG" > .supabase-version
cp .env.example .env
chmod 600 .env
sh utils/generate-keys.sh --update-env
sh utils/add-new-auth-keys.sh --update-env
```

Follow the selected release's instructions to enable new signing keys in Compose. Secure any backup environment files. Set `SUPABASE_PUBLIC_URL`, `API_EXTERNAL_URL`, `SITE_URL`, allowed redirects, dashboard login, database credentials, storage backend and SMTP. Keep real outgoing mail, cron and payment webhooks disabled in staging. Confirm DNS and TLS for the staging hostname. Check the exposed ports before startup.

```bash
docker compose config --quiet
docker compose pull
docker compose up -d
docker compose ps
```

Wait for healthy services and compatible Auth and Storage migrations. Enable required compatible extensions before import. Use step 3 to confirm both endpoints. Test the first restore on an isolated rehearsal destination.

### 6. Freeze and capture a consistent final export

After the rehearsal, repeat on a clean final destination. Announce maintenance, drain requests, stop scheduled tasks and consumers, prevent new signups and uploads, finish in-flight writes, and check for active writers. Preserve pending webhook events for idempotent replay. Record the UTC boundary and final counts. Separate commands take different snapshots, so all writers must remain stopped.

```bash
cd "$MOVE"
set -euo pipefail
mkdir final
cd final
date -u > freeze.utc
supabase db dump --remote="$SCHEMA_SOURCE" --role-only -f roles.sql
supabase db dump --remote="$SCHEMA_SOURCE" -f schema.sql
supabase db dump --remote="$SCHEMA_SOURCE" -f data.sql --data-only --use-copy \
  -x storage.buckets_vectors -x storage.vector_indexes -x storage.buckets_analytics
supabase db dump --remote="$SCHEMA_SOURCE" --schema auth,storage -f auth_storage_review.sql
sha256sum roles.sql schema.sql data.sql auth_storage_review.sql > SHA256SUMS
sha256sum -c SHA256SUMS
```

Use the Supabase-specific export for this destination. Review exclusions against the source inventory. Resolve version mismatches, missing extensions, unsupported objects and custom role passwords in rehearsal. Keep all exports private. Preserve migration history separately if your deployment tooling uses it. Never feed the full Auth and Storage review file into the managed schemas.

### 7. Restore to a new target in dependency order

Compare `\ddp public` and `\dp public.*` on both environments. For the standard fresh target, align default grants before loading objects. Confirm that the roles exist, the intended restore user can set the session replication role and the target endpoint is correct. Take a target snapshot first.

```bash
cat > privileges.sql <<'SQL'
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
  REVOKE ALL ON TABLES FROM anon, authenticated, service_role;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
  REVOKE ALL ON SEQUENCES FROM anon, authenticated, service_role;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
  REVOKE ALL ON FUNCTIONS FROM anon, authenticated, service_role;
SQL
sha256sum -c SHA256SUMS
psql -X --dbname "$TARGET_DB" --single-transaction -v ON_ERROR_STOP=1 \
  -f privileges.sql -f roles.sql -f schema.sql \
  -c 'SET session_replication_role = replica' -f data.sql \
  -c 'SET session_replication_role = origin'
```

The restore session suppresses normal triggers during data load. Independently validate foreign-key relationships and application invariants afterwards. Recreate any missing custom Auth and Storage policies and triggers from a reviewed, minimal file with their prerequisites. Compare grants, role memberships, function security settings and RLS again. If a rehearsal fails, diagnose the first error and recreate the disposable target before retrying.

### 8. Transfer actual Storage objects

Prepare two restricted rclone S3 profiles called `platform` and `self-hosted` for the corresponding Supabase S3 endpoints. Use each endpoint and region from the project settings. Keep the configuration encrypted or restricted to the migration operator. Restore the database metadata first to preserve object ownership. Confirm all ordinary target buckets exist with the intended privacy limits. Run the following for each approved bucket in a private terminal.

```bash
rclone lsd platform:
rclone lsd self-hosted:
bucket=receipts
rclone copy "platform:$bucket" "self-hosted:$bucket" --ignore-times --metadata --progress
rclone check "platform:$bucket" "self-hosted:$bucket" --download
```

The target may list an object from restored metadata even when the file is absent. Force transfer and compare downloaded bytes. Validate a private owner download, a denied cross-user request, object content types, cache headers, an upload and a fresh signed URL. Regenerate links bound to the old endpoint. Retire temporary transfer credentials after sign-off.

### 9. Reconnect identities and platform services

| Component | Required work | Acceptance test |
|---|---|---|
| Auth | Match provider credentials, allowed redirects, custom hooks, SMTP and MFA. Review restored sessions and refresh tokens. Decide if explicit sign-out is required. | Test sign-in, refresh, reset, OAuth callback, logout and denied access for a second tenant. |
| Keys and Vault | Use the new signing material, update server keys, recreate secret values from their owner and rotate temporary credentials. | A browser receives only the publishable key. Privileged API calls remain server-side. |
| Storage and custom triggers | Recreate reviewed custom policies and triggers, including profile creation on signup. | A synthetic user receives exactly one profile and cannot read someone else's private file. |
| Edge Functions | Deploy reviewed sources and dependencies into the target functions runtime. Configure runtime secrets and validate JWT requirements per function. | Test a valid request, denied request, timeout and duplicate callback. |
| Realtime and Data API | Restore intended publication membership, exposed schemas, grants and connection limits. | A subscribed test client sees its own event and cannot subscribe to another tenant's private stream. |
| Cron, queues and webhooks | Recreate schedules disabled. Move webhook URLs, secrets, retries and deduplication records. | Replay a single sandbox event twice and verify a single business effect. Enable only one scheduler at cutover. |
| Backups and operations | Schedule database and object backups, restore tests, alerting, disk thresholds and certificate renewal. | Recover a fresh copy from a new target backup before decommissioning the old service. |

### 10. Reconcile results, cut over and recover

Run the inventory queries again. Compare every critical table with exact counts, totals, ordered exports or key ranges and hashes. Verify the next sequence value is safe under controlled conditions. Check time zones, NULL values, uniqueness, orphan rows and permitted and denied requests. Use synthetic identities with actual application credentials for RLS tests. An owner or service role can bypass policies.

```bash
# Example using the dispatch rehearsal schema, adapt the columns to each table.
for side in source target; do
  uri="$SCHEMA_SOURCE"
  if [ "$side" = target ]; then uri="$TARGET_DB"; fi
  psql -X "$uri" -v ON_ERROR_STOP=1 \
    -c 'COPY (SELECT id,lane,cents FROM dispatch.parcels ORDER BY id) TO STDOUT WITH CSV' \
    > "$side.csv"
done
cmp source.csv target.csv && sha256sum source.csv target.csv
```

1. Keep writes blocked. Have the responsible engineer sign off on the data, files, identity, authorization, backups and smoke tests. Stop on any unexplained difference.
2. Update the server database URI and pooler settings, API base URL, publishable key, server-only keys and callback URLs. Rebuild any bundled frontend variables. Check a canary against the new service.
3. Switch the route, verify TLS and test a read through the public entry point. Keep the previous stack protected and read-only.
4. Open writes only on the target. Re-enable consumers, cron and webhooks once. Reconcile queued events, error rate, latency, login failures, database locks, connection usage and storage access.
5. Before new writes, rollback means routing back to the unchanged source and reopening only that writer. After new writes, first freeze the target, preserve its new data, reconcile the delta and validate the recovery destination. A blind DNS reversal can lose accepted transactions.
6. Record actual downtime and data loss, obtain acceptance, rotate temporary credentials and set a retention deadline. Retire the source only after the rollback window and a verified independent recovery.

## B. Supabase to standalone PostgreSQL

Follow the [illustrated rehearsal](supabase.md). Inventory cross-schema dependencies before exporting a selected schema. An application schema may reference `auth.users` or `auth.uid()`. Decide whether to retain the identity service or replace it with a trusted identity mapping. A database role alone cannot reproduce a user-facing authentication flow. Map users to stable IDs, establish a trusted request context, rewrite and test each policy, and implement or retain object storage, API, subscriptions, scheduled work and server functions. Never copy credential tables into public application schemas.

The lab deliberately holds the migration when Auth is pending. A private staging file is only the first step of a Storage migration. Upload to a replacement private service, verify the bytes and ownership rules, and update URLs before approving real traffic.

![Restored data access tested under a restricted role](screens/supabase-22.png)

![A pending Auth dependency stops writes](screens/supabase-28.png)

## C. Vercel to a Linux server

1. Record the currently deployed commit, lockfile, framework and runtime versions, environment names per deployment, redirect and rewrite rules, edge behavior, cron, functions, analytics, custom domains, DNS values, caching, Blob, KV and marketplace dependencies. Select a maintenance window and preserve the original release.
2. Confirm project and team scope before inspecting metadata with `vercel project ls` and `vercel env ls production`. Transfer secrets through an approved secret manager. Keep any local exports encrypted and outside the checkout. Never put server secrets into `NEXT_PUBLIC_*`. Set public build variables before building.
3. Rebuild the recorded commit on Linux with the correct package manager and lockfile. For Next.js use standalone output and package the public directory and framework static assets. Compare the [tested Dockerfile](vercel.md) with your application's actual layout.
4. Replace managed functions, storage, scheduled triggers and provider-specific routing. Set resource limits, a non-root identity, restart policy, log retention, patching and backup schedules. Use one controlled scheduler. Validate proxy forwarding, upload limits, streaming and image optimization.
5. Start the new service behind a private reverse proxy. Configure a valid certificate, automatic renewal and restricted inbound access. Confirm the origin is reachable before directing a domain to it. For multiple replicas, review shared cache, invalidation and release coordination.
6. Test the candidate before DNS changes. Use an approved origin IP and a real hostname covered by the certificate.

```bash
: "${HOST:?staging hostname}" "${ORIGIN_IP:?new origin address}"
curl -fsS --resolve "$HOST:443:$ORIGIN_IP" "https://$HOST/ready"
curl -fsSI --resolve "$HOST:443:$ORIGIN_IP" "https://$HOST/"
openssl s_client -connect "$ORIGIN_IP:443" -servername "$HOST" \
  -verify_hostname "$HOST" -verify_return_error </dev/null
```

7. Verify sign-in and callback URLs, one authorized write, private downloads, redirects, cookies, static files and mobile access. Confirm database connections are bounded. Measure error rates and latency against the baseline. A failing readiness check blocks the change.
8. Lower relevant DNS TTLs at least one previous TTL ahead. Preserve the old A, AAAA or CNAME records. Update only the application hostnames. Check both IPv4 and IPv6, TLS and uncached requests. Keep both origins healthy through propagation and avoid duplicate scheduled jobs.
9. If the client fails and both releases still share a compatible database, route back to the previous origin. If data diverged, follow the database rollback procedure first. After acceptance, restore TTLs, remove unused credentials, test backups and retire the old deployment when safe.

![Readiness failure on a candidate Next.js release](screens/vercel-19.png)

![Return to the blue upstream in the rehearsal](screens/vercel-28.png)

## Operator references

[Supabase Docker setup](https://supabase.com/docs/guides/self-hosting/docker) · [Restore from Supabase Cloud](https://supabase.com/docs/guides/self-hosting/restore-from-platform) · [Copy Storage from Cloud](https://supabase.com/docs/guides/self-hosting/copy-from-platform-s3) · [Supabase CLI](https://supabase.com/docs/reference/cli/introduction) · [Vercel environment management](https://vercel.com/docs/cli/env) · [Next.js self-hosting](https://nextjs.org/docs/app/guides/self-hosting) · [Standalone package](https://nextjs.org/docs/app/api-reference/config/next-config-js/output)
