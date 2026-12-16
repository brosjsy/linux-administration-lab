# 30. Review a Linux infrastructure change

[20 workplace tasks with solutions and screenshots](../workplace/cases/30.md) · [All 620 tasks](../workplace/README.md)

**Ticket** | Add the version endpoint from [module 26](26-python-operations.md) and show how you would prevent a regression. Use a clean practice clone with Git and Python 3.10+.

```bash
git status --short
git switch -c practice/version-route
python3 -m venv /tmp/linux-ops-venv-$$
source /tmp/linux-ops-venv-$$/bin/activate
python -m pip install PyYAML
python -B -m unittest discover -s tests -v
```

In `tests/test_ops.py` add the method below inside `ServiceTest`. Rerun the tests. Confirm the new case reports 404, then add `"/version": (200, "lab-v1\n"),` to the routes in `lab/ops/service.py`.

```python
    def test_version(self):
        self.assertEqual(self.get("/version"), "lab-v1\n")
```

Run the checks again. The test suite starts an HTTP server on a free loopback port and checks the configuration files. On a Docker host, also run the two integration checks.

```bash
python -B -m unittest discover -s tests -v
bash -n lab/ops/verify.sh && bash -n lab/ops/restore.sh
bash lab/ops/verify.sh
bash lab/ops/restore.sh
git add lab/ops/service.py tests/test_ops.py
git diff --cached --check
git diff --cached
```

Review only the intended changes. Commit after the checks pass. Use `git commit -m "Expose a static lab version and verify its response"`. Inspect `git show --stat HEAD`. For rollback practice on this branch, use `git revert --no-edit HEAD` immediately after that commit and run the tests again. Use `deactivate` to exit the environment.

**Review checklist** | State the impact, expected response, checks you ran, skipped checks and rollback. In GitHub Actions inspect each job's first failing step. If a job never acquires a runner, investigate the run annotation and runner availability before debugging the code. Keep credentials, raw private logs and kubeconfig out of Git.
