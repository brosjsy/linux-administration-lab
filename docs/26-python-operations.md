# 26. Python for Linux operations

[20 workplace tasks with solutions and screenshots](../workplace/cases/26.md) · [All 620 tasks](../workplace/README.md)

**Ticket** | The support team needs a repeatable health check. Learn how the Python service in [module 22](22-containers.md) turns a file on disk into an HTTP response and a monitoring signal.

Run from the repository root with Python 3.10 or later. No container or external package is needed for this exercise.

```bash
python3 -B -m unittest discover -s tests -p test_ops.py -v
python3 -B lab/ops/service.py
```

In a second terminal on the same machine, run the following check. The standalone service listens on 127.0.0.1 port 8080. Use a lab machine where that port is free and `/tmp/drain` is absent.

```bash
python3 - <<'PY'
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
import sys

try:
    with urlopen("http://127.0.0.1:8080/ready", timeout=3) as reply:
        print(reply.status, reply.read(100).decode().strip())
except HTTPError as error:
    print("Application returned", error.code, file=sys.stderr)
    sys.exit(1)
except (URLError, TimeoutError) as error:
    print("Connection failed", error, file=sys.stderr)
    sys.exit(2)
PY
echo "$?"
```

Stop the service with Ctrl+C and repeat the check. Expect 0 when ready and 2 when the listener is gone. HTTPError inherits from URLError, so catching the broader exception first would mislabel an HTTP response. The [automated test](../tests/test_ops.py) simulates 503 in a temporary directory.

**Change request** | In a practice branch, add `/version` with a fixed build string. Write a failing test first, implement the route, run the suite again and share the diff. Keep hostnames, environment variables and credentials out of responses. See [module 30](30-git-ci.md) for the review process.
