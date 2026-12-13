# Six Linux engineering capstones

These are independent portfolio simulations using invented tickets and data. Company names set the context. They carry no claim of employment, endorsement, internal tooling or access to company systems. Work on a disposable Linux host. Run shell commands from the repository root unless a step names a different prompt.

| Project | Assignment | Key evidence |
|---|---|---|
| [Google](01-google.md) | Diagnose availability loss and make a release decision | HTTP status, Prometheus alert, error budget |
| [SpaceX](02-spacex.md) | Protect development build logs during a storage incident | Manifest, detected change, verified restore |
| [Mercedes-Benz](03-mercedes.md) | Maintain spare-parts inventory with a restricted reporting role | Rejected write, constraint, restored quantities |
| [Sber](04-sber.md) | Suppress duplicate support tickets and recover cache state | NX result, TTL, RDB recovery |
| [Wells Fargo](05-wells-fargo.md) | Reconcile approved and actual reporting access | Both directions of the difference, rollback, snapshot |
| [Amazon](06-amazon.md) | Investigate warehouse dispatch and prove recoverability | Query plans, guarded update, recovered index |

## How to work through a ticket

1. Read the acceptance checks. Write your first hypothesis before running the solution.
2. Follow the [database setup guide](../lab/databases/README.md) for the prerequisites. SpaceX needs standard Linux tools. Wells Fargo can run entirely with Python and SQLite. Google also has a Python-only first step.
3. Save a short terminal excerpt before and after the change. Explain any expected failure. Use a fresh lab for a repeat attempt.
4. Copy the [report template](REPORT.md) and record your actual results. Keep credentials, private logs, machine IDs and customer information out of public commits.

## Self-assessment per project

Award 0 for missing evidence, 1 for partial evidence or 2 for a reproducible result in each area. A complete submission scores 10.

- Recreate the environment and state the scope.
- Demonstrate a fault or a measurable baseline.
- Explain the diagnosis using at least two observations.
- Verify the correction, rollback or restore with a separate check.
- Write a concise handover covering impact, risk, timings and next steps.

Do not present these simulations as production work. A strong interview answer explains one wrong hypothesis you ruled out and shows the command that changed your mind.
