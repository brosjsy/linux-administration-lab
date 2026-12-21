# Forty days on the Linux operations team

800 command exercises · 40 simulated shifts · 20 tasks per shift

The same 40 ticket types recur across four service teams. Each shift combines four tickets with five actions each. Repetition is deliberate. Try later shifts without looking at the answer. Names, numerical inputs and ticket combinations vary. Times are an example workday.

Use an ordinary account in a disposable Ubuntu VM with Bash, GNU core utilities, findutils, tar, gzip, diffutils, jq and Python 3. Start each shift in a new directory. No production service or system configuration is modified. Log, account, load and service samples are simulated. The commands operate on the supplied fixtures.

Run `python3 -B engineering/shift.py 1` from the repository root to replay a day. Substitute any number from 1 to 40. [How screenshots work](../README.md) · [Write your handover](../../capstones/REPORT.md)

| Shift | Morning | Support | Change | Handover |
|---|---|---|---|---|
| [01 dispatch](day01.md) | Capacity alert on dispatch | Broken dispatch release link | Stage dispatch web routing | End-of-day dispatch backup acceptance |
| [02 dispatch](day02.md) | Slow dispatch HTTP requests | Overexposed dispatch export | Rotate dispatch worker logs | dispatch change window reconciliation |
| [03 dispatch](day03.md) | Missed dispatch backup | Damaged dispatch compressed log | Check dispatch scheduled exports | Reconcile dispatch asset inventory |
| [04 dispatch](day04.md) | Expired dispatch account review | Missing dispatch configuration | Audit dispatch service startup settings | dispatch storage growth estimate |
| [05 dispatch](day05.md) | Queue saturation at dispatch | Mixed dispatch ownership records | Staged dispatch deployment variables | dispatch incident timeline |
| [06 dispatch](day06.md) | Memory pressure on dispatch | Unapproved dispatch access | Build a private dispatch artifact | Reconcile dispatch invoice exports |
| [07 dispatch](day07.md) | Failed dispatch batch jobs | Broken dispatch archive manifest | Check dispatch container settings | dispatch application health acceptance |
| [08 dispatch](day08.md) | HTTP failures at dispatch | Failed dispatch shell deployment | Document dispatch network allocation | dispatch service availability report |
| [09 dispatch](day09.md) | Stale dispatch DNS entry | Wrong dispatch file delimiter | dispatch mirror configuration validation | dispatch package rollback record |
| [10 dispatch](day10.md) | Runaway dispatch process report | dispatch archive retention review | dispatch recovery bundle for support | dispatch priority ticket handover |
| [11 billing](day11.md) | Slow billing HTTP requests | Damaged billing compressed log | Audit billing service startup settings | billing incident timeline |
| [12 billing](day12.md) | Missed billing backup | Missing billing configuration | Staged billing deployment variables | Reconcile billing invoice exports |
| [13 billing](day13.md) | Expired billing account review | Mixed billing ownership records | Build a private billing artifact | billing application health acceptance |
| [14 billing](day14.md) | Queue saturation at billing | Unapproved billing access | Check billing container settings | billing service availability report |
| [15 billing](day15.md) | Memory pressure on billing | Broken billing archive manifest | Document billing network allocation | billing package rollback record |
| [16 billing](day16.md) | Failed billing batch jobs | Failed billing shell deployment | billing mirror configuration validation | billing priority ticket handover |
| [17 billing](day17.md) | HTTP failures at billing | Wrong billing file delimiter | billing recovery bundle for support | End-of-day billing backup acceptance |
| [18 billing](day18.md) | Stale billing DNS entry | billing archive retention review | Stage billing web routing | billing change window reconciliation |
| [19 billing](day19.md) | Runaway billing process report | Broken billing release link | Rotate billing worker logs | Reconcile billing asset inventory |
| [20 billing](day20.md) | Capacity alert on billing | Overexposed billing export | Check billing scheduled exports | billing storage growth estimate |
| [21 catalog](day21.md) | Missed catalog backup | Mixed catalog ownership records | Check catalog container settings | catalog package rollback record |
| [22 catalog](day22.md) | Expired catalog account review | Unapproved catalog access | Document catalog network allocation | catalog priority ticket handover |
| [23 catalog](day23.md) | Queue saturation at catalog | Broken catalog archive manifest | catalog mirror configuration validation | End-of-day catalog backup acceptance |
| [24 catalog](day24.md) | Memory pressure on catalog | Failed catalog shell deployment | catalog recovery bundle for support | catalog change window reconciliation |
| [25 catalog](day25.md) | Failed catalog batch jobs | Wrong catalog file delimiter | Stage catalog web routing | Reconcile catalog asset inventory |
| [26 catalog](day26.md) | HTTP failures at catalog | catalog archive retention review | Rotate catalog worker logs | catalog storage growth estimate |
| [27 catalog](day27.md) | Stale catalog DNS entry | Broken catalog release link | Check catalog scheduled exports | catalog incident timeline |
| [28 catalog](day28.md) | Runaway catalog process report | Overexposed catalog export | Audit catalog service startup settings | Reconcile catalog invoice exports |
| [29 catalog](day29.md) | Capacity alert on catalog | Damaged catalog compressed log | Staged catalog deployment variables | catalog application health acceptance |
| [30 catalog](day30.md) | Slow catalog HTTP requests | Missing catalog configuration | Build a private catalog artifact | catalog service availability report |
| [31 warehouse](day31.md) | Expired warehouse account review | Broken warehouse archive manifest | warehouse recovery bundle for support | Reconcile warehouse asset inventory |
| [32 warehouse](day32.md) | Queue saturation at warehouse | Failed warehouse shell deployment | Stage warehouse web routing | warehouse storage growth estimate |
| [33 warehouse](day33.md) | Memory pressure on warehouse | Wrong warehouse file delimiter | Rotate warehouse worker logs | warehouse incident timeline |
| [34 warehouse](day34.md) | Failed warehouse batch jobs | warehouse archive retention review | Check warehouse scheduled exports | Reconcile warehouse invoice exports |
| [35 warehouse](day35.md) | HTTP failures at warehouse | Broken warehouse release link | Audit warehouse service startup settings | warehouse application health acceptance |
| [36 warehouse](day36.md) | Stale warehouse DNS entry | Overexposed warehouse export | Staged warehouse deployment variables | warehouse service availability report |
| [37 warehouse](day37.md) | Runaway warehouse process report | Damaged warehouse compressed log | Build a private warehouse artifact | warehouse package rollback record |
| [38 warehouse](day38.md) | Capacity alert on warehouse | Missing warehouse configuration | Check warehouse container settings | warehouse priority ticket handover |
| [39 warehouse](day39.md) | Slow warehouse HTTP requests | Mixed warehouse ownership records | Document warehouse network allocation | End-of-day warehouse backup acceptance |
| [40 warehouse](day40.md) | Missed warehouse backup | Unapproved warehouse access | warehouse mirror configuration validation | warehouse change window reconciliation |
