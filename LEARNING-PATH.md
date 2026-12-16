# Learning path: from beginner to professional

[Practice all 31 modules](workplace/README.md) with 20 workplace assignments per module. Work through each set in order, then repeat five assignments without looking at the solution. Save one sanitized incident report per module.

| Level | Goal | Modules | Scenarios | Proof of skill |
|-------|------|---------|-----------|----------------|
| **L1 Beginner** | Use the command line confidently | 01 to 05, 11 | 1 to 10 | Install a service, create users, schedule a job |
| **L2 Junior admin / on-duty engineer** | Handle tickets and alerts alone | 06 to 10, 12, 15, 16, runbooks, tickets, kb | 11 to 20 | Close sample tickets with runbooks, write a KB article |
| **L3 Admin** | Build and run services, automate | 13, 14, 17, 19, 20, 21, 22 | 21 to 30 | Run `ansible/site.yml` on both VMs, DNS + DHCP + Samba working |
| **L4 Professional** | Secure, scale and recover | 18, 23, 24, 25 | 31 to 40 | Hardening score before/after, recovery drills, monitoring with alerts |

## [Operations practice by role](lab/ops/README.md)

After week 8, choose the exercises that match your target job. Keep a sanitized incident report for each completed exercise.

| Session | Practice | Evidence |
|---|---|---|
| 9 | [26 Python](docs/26-python-operations.md) and [30 Git review](docs/30-git-ci.md) | A failing test, a fix and a revert |
| 10 | [22 Docker](docs/22-containers.md) and [23 alerts](docs/23-monitoring.md) | Readiness failure compared with a stopped service |
| 11 | [27 database restore](docs/27-postgresql-recovery.md) and [28 VM provisioning](docs/28-virtualization.md) | Verified rows and two boot journals |
| 12 | [29 Kubernetes](docs/29-kubernetes.md) for cluster roles | Failed rollout events and recovered replicas |

## Database administration and capstones

Start with [module 31](lab/databases/README.md). On a small machine, run one database at a time. Complete the [six portfolio exercises](capstones/README.md) in pairs.

| Session | Assignment | Evidence |
|---|---|---|
| 13 | SQLite and the Wells Fargo simulation, then SpaceX build logs | Access differences and a verified archive |
| 14 | Native PostgreSQL, Mercedes-Benz inventory and Amazon dispatch | Permissions, rollback, restored rows and a query plan |
| 15 | Sber duplicate handling and the MongoDB asset lab | TTL, RDB snapshot, restored documents and index |
| 16 | Google availability exercise and portfolio review | Release decision, alert recovery and a sanitized report |

## Certifications that match this path
- Linux Foundation LFCS (Linux Foundation Certified System Administrator)
- Red Hat RHCSA, then RHCE (Ansible)
- CompTIA Linux+
- In Russia: Astra Linux and RED OS administrator courses are useful for state and enterprise customers

## Weekly practice plan (8 weeks)
| Week | Focus |
|------|-------|
| 1 | Modules 01 to 03, scenarios 1 to 5 |
| 2 | Modules 04, 05, 11, 16; scenarios 6 to 10 |
| 3 | Modules 06, 07; scenarios 17, 18, 21 |
| 4 | Modules 08 to 10, 12; runbooks; scenarios 11 to 16 |
| 5 | Modules 13 to 15; tickets and KB; scenarios 19, 20, 28 |
| 6 | Module 17 Ansible; scenarios 22 to 24, 32 |
| 7 | Modules 18 to 21; scenarios 25 to 27, 31, 38 |
| 8 | Modules 22 to 25; scenarios 33 to 37, 39, 40 |
