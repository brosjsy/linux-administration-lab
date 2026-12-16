# 23. Monitoring: Zabbix and Prometheus

[20 workplace tasks with solutions and screenshots](../workplace/cases/23.md) · [All 620 tasks](../workplace/README.md)

Level: intermediate to professional

On-duty engineers mostly **react to monitoring alerts**, so knowing how alerts are built matters.

## What to monitor
| Metric | Typical alert |
|--------|---------------|
| Host up / ping | host unreachable for 3 minutes |
| CPU load | load average above cores x 2 for 10 minutes |
| Memory | available below 10% |
| Disk | used above 85% (warning), 95% (critical); inodes too |
| Services | nginx / sshd / database not running |
| Certificates | expires in less than 14 days |
| Backups | last success older than 26 hours |

## Zabbix (very common in Russian companies)
```bash
sudo apt install zabbix-agent2
# /etc/zabbix/zabbix_agent2.conf: Server=<zabbix-server-ip>, Hostname=web1
sudo systemctl enable --now zabbix-agent2
zabbix_agent2 -t system.cpu.load[all,avg1]     # test an item locally
```
Then on the server: add host, link template "Linux by Zabbix agent", check Latest data.

## Prometheus + node_exporter + Grafana
```bash
sudo apt install prometheus-node-exporter
curl -s localhost:9100/metrics | grep node_load1
```
Example alert rule:
```yaml
- alert: DiskAlmostFull
  expr: (1 - node_filesystem_avail_bytes{fstype!="tmpfs"} / node_filesystem_size_bytes) * 100 > 85
  for: 10m
  labels: {severity: warning}
```

## On-duty workflow for an alert
1. Acknowledge the alert, open a ticket.
2. Check the host (runbooks in [`runbooks/`](../runbooks/)).
3. Fix or escalate with facts.
4. Close the alert and the ticket with a short summary.

## Practical drill | Two alerts for two different faults

Work from `lab/ops` on the Docker host after [module 22](22-containers.md). Start with a healthy service. Prometheus discovers it by Compose service name, so it uses the internal port.

```bash
docker compose --profile monitoring up -d --build --wait
prom="http://$(docker compose port prometheus 9090)"
echo "$prom/alerts"
query() { curl -fsSG "$prom/api/v1/query" --data-urlencode "query=$1" | python3 -m json.tool; }
query 'up{job="linux-lab"}'
query 'lab_ready'
docker compose exec -T status touch /tmp/drain
```

Wait about 25 seconds for scraping, evaluation and the 15-second hold. Repeat both queries and run `query 'ALERTS{alertstate="firing"}'`. Inspect the [rules](../lab/ops/monitoring/alerts.yml).

| Fault | up | lab_ready | Expected alert |
|---|---|---|---|
| Drain marker present | 1 | 0 | LabNotReady |
| Target stopped | 0 | absent after a failed scrape | LabUnreachable |
| Recovered | 1 | 1 | Neither |

```bash
docker compose exec -T status rm /tmp/drain
# Confirm recovery before introducing the next fault.
query 'lab_ready'
docker compose stop status
# After about 25 seconds, repeat the queries.
query 'up{job="linux-lab"}'
query 'ALERTS{alertstate="firing"}'
docker compose start status
# Wait for two scrape intervals and check again.
query 'lab_ready'
query 'ALERTS{alertstate="firing"}'
docker compose --profile monitoring down -v
```

The final command removes this lab's temporary metrics volume. Capture the results first. If `up` stays zero, check the target under `/targets` and run `docker compose logs prometheus`. The rules evaluate locally. Sending notifications requires a separate Alertmanager setup.

**Grafana extension** | In an existing local Grafana server running directly on the same host, add the printed Prometheus base URL as a data source. Graph `up{job="linux-lab"}` and `lab_ready` in separate time series panels. Annotate the two faults. A Grafana container has a different loopback interface.

[Prometheus alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
