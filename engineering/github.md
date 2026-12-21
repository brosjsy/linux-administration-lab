# Git and GitHub · ship a reviewed change

[All engineering labs](README.md) · [Migration runbooks](migrations.md)

A teammate needs an emergency fix without losing another developer’s work. Practice in a local bare remote, then inspect this public repository and its real Actions runs with read-only requests. The local merge simulates the integration step of a pull request.

**Requirements** · Git, jq and GitHub CLI. The automated lab uses a read-only Actions token. For manual practice authenticate `gh` with read access to public repository metadata and Actions. Never print tokens.

## Prepare

Start a fresh Bash session in a disposable Ubuntu VM. Follow the [common setup](README.md#run-a-lab) before running these commands. Stay in this shell and work in order.

```bash
git init -q --bare --initial-branch=main upstream.git
git init -q -b main desk
git -C desk config user.name "Lab Engineer"
git -C desk config user.email engineer@example.invalid
git -C desk remote add origin "$PWD/upstream.git"
echo 'brosjsy/linux-administration-lab' > repo
```

## github-01 · Publish the known good baseline locally

```bash
echo 'timeout=15' > desk/service.conf
git -C desk add service.conf
git -C desk commit -qm baseline
git -C desk push -qu origin main
git -C desk branch -vv
```

**Check** · The tracking branch is origin/main.

<!-- expect: origin/main -->
![Terminal output for github-01 · Publish the known good baseline locally](screens/github-01.png)

## github-02 · Isolate a change request

```bash
git -C desk switch -qc fix/timeout
echo 'timeout=30' > desk/service.conf
git -C desk status --short --branch
```

**Check** · Only service.conf should be modified.

<!-- expect: fix/timeout -->
![Terminal output for github-02 · Isolate a change request](screens/github-02.png)

## github-03 · Review the proposed timeout

```bash
git -C desk diff -- service.conf
```

**Check** · Check the old and new values.

<!-- expect: \+timeout=30 -->
![Terminal output for github-03 · Review the proposed timeout](screens/github-03.png)

## github-04 · Keep local environment files untracked

```bash
echo '.env' > desk/.gitignore
touch desk/.env
git -C desk check-ignore -v .env
```

**Check** · Only an empty placeholder is used. Ignore rules do not remove previously committed files.

<!-- expect: gitignore -->
![Terminal output for github-04 · Keep local environment files untracked](screens/github-04.png)

## github-05 · Check staged content for whitespace errors

```bash
git -C desk add service.conf .gitignore
git -C desk diff --cached --check && git -C desk diff --cached --stat
```

**Check** · Two files appear and the whitespace check succeeds.

<!-- expect: 2 files changed -->
![Terminal output for github-05 · Check staged content for whitespace errors](screens/github-05.png)

## github-06 · Create a reviewable commit

```bash
git -C desk commit -qm 'Raise timeout after slow upstream response'
git -C desk log --oneline main..HEAD
```

**Check** · Only the new commit appears.

<!-- expect: Raise timeout -->
![Terminal output for github-06 · Create a reviewable commit](screens/github-06.png)

## github-07 · Publish the topic to the practice remote

```bash
git -C desk push -qu origin HEAD
git -C desk ls-remote --heads origin
```

**Check** · The server has two branch references.

<!-- expect: refs/heads/fix/timeout -->
![Terminal output for github-07 · Publish the topic to the practice remote](screens/github-07.png)

## github-08 · Reproduce a concurrent change

```bash
git -C desk switch -q main
echo 'timeout=20' > desk/service.conf
git -C desk commit -qam 'Set temporary limit'
git -C desk log -1 --oneline
```

**Check** · The main branch now diverges from the topic.

<!-- expect: temporary limit -->
![Terminal output for github-08 · Reproduce a concurrent change](screens/github-08.png)

## github-09 · Detect a real merge conflict

```bash
if git -C desk merge --no-edit fix/timeout; then exit 1; fi
git -C desk diff --name-only --diff-filter=U
```

**Check** · An unresolved path and a conflict are expected. Stop if anything else changed.

<!-- expect: CONFLICT -->
![Terminal output for github-09 · Detect a real merge conflict](screens/github-09.png)

## github-10 · Resolve and test the agreed value

```bash
echo 'timeout=30' > desk/service.conf
grep -x 'timeout=30' desk/service.conf
git -C desk add service.conf
git -C desk commit -qm 'Resolve timeout after review'
git -C desk log --graph --oneline -4
```

**Check** · The merge joins both histories.

<!-- expect: Resolve timeout -->
![Terminal output for github-10 · Resolve and test the agreed value](screens/github-10.png)

## github-11 · Tag a tested release

```bash
git -C desk tag -a v1.0 -m 'Approved lab build'
git -C desk push -q origin main --follow-tags
git -C desk describe --tags --exact-match
```

**Check** · The release tag identifies the merge commit.

<!-- expect: v1.0 -->
![Terminal output for github-11 · Tag a tested release](screens/github-11.png)

## github-12 · Verify a second checkout

```bash
git clone -q upstream.git reviewer
git -C reviewer show v1.0:service.conf
```

**Check** · The remote release contains the agreed configuration.

<!-- expect: timeout=30 -->
![Terminal output for github-12 · Verify a second checkout](screens/github-12.png)

## github-13 · Introduce a bad release in the lab

```bash
echo 'timeout=0' > desk/service.conf
git -C desk commit -qam 'Simulate regression'
git -C desk diff v1.0 -- service.conf
```

**Check** · A zero value should fail the release review.

<!-- expect: \+timeout=0 -->
![Terminal output for github-13 · Introduce a bad release in the lab](screens/github-13.png)

## github-14 · Recover without rewriting shared history

```bash
git -C desk revert --no-edit HEAD
git -C desk diff --exit-code v1.0 HEAD && cat desk/service.conf
```

**Check** · The revert returns the tracked content to v1.0.

<!-- expect: timeout=30 -->
![Terminal output for github-14 · Recover without rewriting shared history](screens/github-14.png)

## github-15 · Identify the real repository default branch

```bash
gh api "repos/$(cat repo)" --jq '[.full_name,.default_branch,.visibility] | @tsv'
```

**Check** · Confirm the Linux lab repository and its visibility.

<!-- expect: linux-administration-lab -->
![Terminal output for github-15 · Identify the real repository default branch](screens/github-15.png)

## github-16 · Inventory GitHub Actions workflows

```bash
gh api "repos/$(cat repo)/actions/workflows" --jq '.workflows[] | [.name,.state] | @tsv'
```

**Check** · Look for the workbook verification workflow.

<!-- expect: Workplace workbook -->
![Terminal output for github-16 · Inventory GitHub Actions workflows](screens/github-16.png)

## github-17 · Find a successful main branch build

```bash
gh api "repos/$(cat repo)/actions/runs?branch=main&status=success&per_page=5" > builds.json
jq -r '.workflow_runs[] | [.id,.name,.conclusion] | @tsv' builds.json
```

**Check** · Choose a successful run ID before looking at jobs.

<!-- expect: success -->
![Terminal output for github-17 · Find a successful main branch build](screens/github-17.png)

## github-18 · Identify which jobs actually ran

```bash
run=$(jq -r '.workflow_runs[0].id' builds.json)
gh api "repos/$(cat repo)/actions/runs/$run/jobs" --jq '.jobs[] | [.name,.conclusion] | @tsv'
```

**Check** · Check job conclusions separately from the workflow status.

<!-- expect: success -->
![Terminal output for github-18 · Identify which jobs actually ran](screens/github-18.png)

## github-19 · Compare a public commit with its parent

```bash
gh api "repos/$(cat repo)/commits/main" --jq '{sha,parents: [.parents[].sha],stats}'
```

**Check** · Review the changed line counts before proposing a backport.

<!-- expect: additions -->
![Terminal output for github-19 · Compare a public commit with its parent](screens/github-19.png)

## github-20 · Prepare a pull request handoff

```bash
git -C desk diff --stat v1.0..HEAD
git -C desk log -2 --format='%h %s'
gh api "repos/$(cat repo)/pulls?state=open" --jq 'length | "Open PRs on page one: \(.)"'
```

**Check** · Report the regression and its revert. No pull request was created.

<!-- expect: Open PRs -->
![Terminal output for github-20 · Prepare a pull request handoff](screens/github-20.png)

## github-21 · Identify the last release owner

```bash
git -C desk for-each-ref --format='%(refname:short) %(taggername)' refs/tags
```

**Check** · Check the annotated tag attribution.

<!-- expect: Lab Engineer -->
![Terminal output for github-21 · Identify the last release owner](screens/github-21.png)

## github-22 · Find who changed a disputed line

```bash
git -C desk blame -e -- service.conf
```

**Check** · The revert may be the last edit. Trace the earlier commit before assigning a cause.

<!-- expect: timeout=30 -->
![Terminal output for github-22 · Find who changed a disputed line](screens/github-22.png)

## github-23 · Trace changes to the failing value

```bash
git -C desk log -S'timeout=0' --oneline -- service.conf
```

**Check** · The addition and removal both appear.

<!-- expect: regression -->
![Terminal output for github-23 · Trace changes to the failing value](screens/github-23.png)

## github-24 · Prepare an offline support bundle

```bash
git -C desk bundle create ../support.bundle main
git -C desk bundle verify ../support.bundle
```

**Check** · The complete history is included. Only bundle synthetic repositories.

<!-- expect: refs/heads/main -->
![Terminal output for github-24 · Prepare an offline support bundle](screens/github-24.png)

## github-25 · Restore the offline repository

```bash
git clone -q -b main support.bundle recovery
git -C recovery fsck --full && cat recovery/service.conf
```

**Check** · Object verification must pass before reading the recovered file.

<!-- expect: timeout=30 -->
![Terminal output for github-25 · Restore the offline repository](screens/github-25.png)

## github-26 · Test a maintenance branch in parallel

```bash
git -C desk worktree add -q -b hotfix ../patch v1.0
git -C desk worktree list
```

**Check** · The hotfix operates in a separate directory.

<!-- expect: hotfix -->
![Terminal output for github-26 · Test a maintenance branch in parallel](screens/github-26.png)

## github-27 · Create a fix for a supported release

```bash
echo 'retries=2' >> patch/service.conf
git -C patch commit -qam 'Limit retries'
git -C patch show --stat --oneline HEAD
```

**Check** · One additional line belongs to the hotfix.

<!-- expect: Limit retries -->
![Terminal output for github-27 · Create a fix for a supported release](screens/github-27.png)

## github-28 · Backport only the reviewed fix

```bash
git -C desk cherry-pick hotfix
cat desk/service.conf
```

**Check** · The timeout remains 30 while retries become two.

<!-- expect: retries=2 -->
![Terminal output for github-28 · Backport only the reviewed fix](screens/github-28.png)

## github-29 · Audit workflow triggers before release

```bash
gh api "repos/$(cat repo)/contents/.github/workflows/ci.yml" --jq .content | base64 -d | sed -n '1,5p'
```

**Check** · Review the push and pull request events in the public CI definition.

<!-- expect: pull_request -->
![Terminal output for github-29 · Audit workflow triggers before release](screens/github-29.png)

## github-30 · Confirm local release parity

```bash
git -C desk push -q origin main
git -C reviewer pull --ff-only -q
cmp desk/service.conf reviewer/service.conf && git -C reviewer log -1 --oneline
```

**Check** · Both local copies have identical service settings.

<!-- expect: Limit retries -->
![Terminal output for github-30 · Confirm local release parity](screens/github-30.png)
