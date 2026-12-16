# 29. Kubernetes for a Linux operator

[20 workplace tasks with solutions and screenshots](../workplace/cases/29.md) · [All 620 tasks](../workplace/README.md)

**Optional engineering track** | Move the [Docker service](22-containers.md) to a local two-replica deployment. Demonstrate a failed rollout, inspect events and undo the change.

Use Docker, [kind](https://kind.sigs.k8s.io/docs/user/quick-start/) and kubectl on a workstation with room for a local cluster. Run from the repository root. Use a fresh cluster name. Stop if cluster creation fails. Keep the temporary kubeconfig private and run the commands in one Bash session.

```bash
work=$(mktemp -d)
cluster="ops-$RANDOM-$$"
kind create cluster --name "$cluster" --kubeconfig "$work/config" --wait 120s
k() { kubectl --kubeconfig "$work/config" --context "kind-$cluster" "$@"; }
k get nodes
docker build -t linux-ops:lab lab/ops
kind load docker-image linux-ops:lab --name "$cluster"
k apply -f lab/ops/k8s/status.yaml
k rollout status deployment/status --timeout=120s
k get pods -l app=status
k get endpointslices -l kubernetes.io/service-name=status
```

Both pods should be ready. The [manifest](../lab/ops/k8s/status.yaml) uses the image loaded into this cluster. The Service selects pods by label. The readiness probe controls which pods receive traffic and the liveness probe checks whether a process should be restarted.

```bash
k set image deployment/status status=linux-ops:missing
k rollout status deployment/status --timeout=30s
# The timeout is expected. Inspect the new pod and the old replicas.
k get pods -l app=status
k get events --sort-by=.metadata.creationTimestamp | tail -15
k rollout history deployment/status
k rollout undo deployment/status
k rollout status deployment/status --timeout=120s
k get pods -l app=status
```

The missing tag and `imagePullPolicy: Never` should produce `ErrImageNeverPull`. Compare the number of ready replicas before and after the failed rollout. Explain why repeatedly restarting the new pod cannot supply the missing image.

Run `k port-forward service/status 18080:80` and verify `curl -fsS http://127.0.0.1:18080/ready` in another terminal. Stop forwarding with Ctrl+C. Remove just this cluster and its temporary config.

```bash
kind delete cluster --name "$cluster" --kubeconfig "$work/config"
rm -f -- "$work/config"
rmdir "$work"
```

[Kubernetes deployment rollback](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [Probe behavior](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
