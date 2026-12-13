# Linux operations portfolio

Start with one incident. A service is still running, yet its readiness endpoint returns 503. Prove what happened, recover it and explain the evidence to another engineer.

## Pick a route

| Target role | Practice first | Deliverable |
|---|---|---|
| Junior Linux administrator | [Systemd](../../docs/04-processes-services.md), [networking](../../docs/07-networking.md), [logs](../../docs/10-logs-monitoring.md), [restore](../../docs/27-postgresql-recovery.md) | A ticket with the failing check, recovery time and verified data |
| Linux administrator | [Docker and Podman](../../docs/22-containers.md), [monitoring](../../docs/23-monitoring.md), [KVM and first boot](../../docs/28-virtualization.md) | A two-fault incident report and boot journal |
| Linux engineer | [Ansible](../../docs/17-ansible.md), [Python](../../docs/26-python-operations.md), [Git and CI](../../docs/30-git-ci.md), [Kubernetes](../../docs/29-kubernetes.md) | A reviewed change with a regression test and rollback |

The paths reflect examples from [Selectel](https://careers.selectel.ru/systemadministrator), [Canonical](https://canonical.com/careers/6635593/application) and the [RHCSA objectives](https://www.redhat.com/en/services/training/ex200-red-hat-certified-system-administrator-rhcsa-exam). Check each vacancy individually. Prioritize troubleshooting, storage, permissions, networking and restore skills before cluster tools.

## Run the checks

From the repository root with Python 3.10+ and PyYAML installed, use the commands below. The last two need a local Docker host, the Compose plugin, Bash, curl, diff and image registry access. Run in a disposable lab. No cloud account is required.

```bash
python3 -B -m unittest discover -s tests -v
bash lab/ops/verify.sh
bash lab/ops/restore.sh
```

The first command tests real HTTP responses and configuration consistency. The second builds the service, waits for a Prometheus alert and verifies recovery. The third compares restored PostgreSQL data with known rows. The scripts use separate temporary resources. For a manual run with diagnostic commands, start with [module 22](../../docs/22-containers.md).

## Evidence to collect

Copy the following prompts into your own incident report. Include only results you observed. Redact personal data, internal addresses, keys and tokens.

- **Impact and time** — Which request failed, when and for whom?
- **Evidence** — Which two signals distinguished a live process from a ready service?
- **Hypothesis** — Which competing explanation did you rule out, and how?
- **Repair** — What changed and how could you undo it?
- **Verification** — Record before and after values, elapsed recovery time and remaining uncertainty.
- **Prevention** — Name the regression test, alert or runbook change that would help next time.

Keep a short sanitized terminal excerpt and one screenshot of the alert alongside the report. Label the work as a lab simulation.
