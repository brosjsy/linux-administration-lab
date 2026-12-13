# 01 | Google-inspired site reliability exercise

**Ticket** | A status service remains alive but returns 503 during maintenance. A release is due. Decide whether the team should proceed under a fictional 99.9% request-success objective. Count only HTTP 5xx responses as failed requests in this exercise.

## 1. Quantify the impact

```bash
python3 capstones/error_budget.py
echo "$?"  # 1 is the expected hold decision
python3 capstones/error_budget.py --recovered
```

The [calculator](error_budget.py) permits one failed request out of 1,000. Two failures yield 99.8%, consuming one more failure than allowed. A new clean sample scores 100%. A clean sample does not erase the earlier failures in a real rolling window.

## 2. Establish the cause

Use the [Docker lab](../docs/22-containers.md) prerequisites. Run in one shell.

```bash
cd lab/ops
docker compose --profile monitoring up -d --build --wait
url="http://$(docker compose port status 8080)"
docker compose exec -T status touch /tmp/drain
curl -i "$url/live"
curl -i "$url/ready"
curl -fsS "$url/metrics"
docker compose logs --tail 8 status
```

The live process responds 200. Readiness reports 503. Check the [Prometheus queries](../docs/23-monitoring.md) after 25 seconds. Expect `up=1` and `lab_ready=0`. If both endpoints time out, check the selected Docker context and port first.

## 3. Recover and decide

```bash
docker compose exec -T status rm /tmp/drain
curl -fsS "$url/ready"
docker compose --profile monitoring down -v
bash verify.sh
```

The automated replay uses a separate project and checks alert firing and resolution. Record the time from marker removal to recovery. For a boundary test, supply your own local CSV with a header `status` using `python3 capstones/error_budget.py --csv sample.csv` from the repository root.

**Pass** | Show why the original interval requires a hold, distinguish availability from readiness, and document the evidence you would need to resume releases. [Further reading on error budgets](https://sre.google/workbook/error-budget-policy/).
