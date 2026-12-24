# Kubernetes (core)

Write, review and debug Kubernetes manifests. The ready-made YAML is in the section files: open the one you need and copy from
it instead of writing from memory.

## Before you write

Look at what is there: existing manifests, Helm chart or Kustomize, the ingress class, how secrets arrive, the namespace.
Follow that. Never apply, delete, scale or roll back on a live cluster without the user's yes; check the current context
(`kubectl config current-context`) first. Validate with `kubectl apply --dry-run=server`, or `--dry-run=client` without a
cluster.

## Every workload

- **Image:** a fixed version or digest, never `:latest`.
- **User:** pod `runAsNonRoot: true` with a `runAsUser`; container `allowPrivilegeEscalation: false`,
  `readOnlyRootFilesystem: true` (an `emptyDir` on `/tmp` if it writes), `capabilities.drop: [ALL]`.
- **Resources:** requests and limits on every container. The scheduler places pods by requests; the limit throttles CPU and
  kills on memory. Starting points, to be corrected by measuring:

  | Workload | CPU request | Memory request |
  |---|---|---|
  | Web API | 100–250m | 128–256Mi, limits 2–4 times that |
  | Worker | 250–500m | 256–512Mi, limit equal to the request |
  | JVM | 500m–1 | 512Mi–2Gi, with room above `-Xmx` |
  | Sidecar | 10–50m | 32–64Mi |

- **Rollout:** `RollingUpdate` with `maxSurge: 1`, `maxUnavailable: 0`, and a `terminationGracePeriodSeconds` the app honours.
- **Labels:** `app`, `version`, `environment`. The Service selector must match the pod labels.

## Probes

| Probe | When it fails | Use it for |
|---|---|---|
| `startupProbe` | The container is killed | Slow starts: `failureThreshold` × `periodSeconds` is the longest start allowed |
| `livenessProbe` | The container restarts | A hung process. Never check the database here, or an outage restarts everything |
| `readinessProbe` | It leaves the Service | Not able to serve now: database, cache |

Use `/health` for startup and liveness, a separate `/ready` for readiness. A long `initialDelaySeconds` is not a replacement
for a startup probe.

## Config, secrets, access

- Plain settings in a ConfigMap, secrets never. A Kubernetes Secret is base64, not encryption: use Sealed Secrets or the
  External Secrets Operator, and never commit a real value.
- One ServiceAccount per app, with `automountServiceAccountToken: false`. Only an app that calls the Kubernetes API gets a
  token, a namespaced `Role` with the exact resources and verbs, and a `RoleBinding`. Never `cluster-admin`.
- Quotas per namespace when teams or tenants share a cluster.

## Network and scale

- `ClusterIP` inside, one Ingress with TLS for the outside. `LoadBalancer` costs one cloud load balancer each.
- `HorizontalPodAutoscaler` (`autoscaling/v2`): at least 2 replicas in production, a maximum, CPU target near 70%. It needs
  `resources.requests`, because it computes use as a share of the request.
- `PodDisruptionBudget` with `minAvailable` below the replica count: equal to it blocks node drains, 0 protects nothing.
- `Job` and `CronJob`: `restartPolicy: OnFailure` or `Never`, a `backoffLimit`, `ttlSecondsAfterFinished`, and
  `concurrencyPolicy: Forbid` when two runs must not overlap.

## Debugging: look before you change

Start with `kubectl describe pod` (events and last state), then `kubectl logs --previous`, then
`kubectl get events --sort-by=.lastTimestamp`.

| State | Usual cause |
|---|---|
| `CrashLoopBackOff` | The app exits: read the previous container's log and exit code |
| `ImagePullBackOff` | Wrong tag, or a missing `imagePullSecret` |
| `Pending` | Requests too large for any node, a selector or a taint |
| `OOMKilled` | Memory limit too low, or a leak: check which before raising it |
| Running but no traffic | Readiness failing, or selector and labels differ |

Undo a bad rollout with `kubectl rollout undo deployment/<name>`, after asking.

## Finish line

- Manifests pass a dry run, and the reply says whether it was client-side or against a cluster.
- Every container has a fixed image, a non-root user, requests, limits and the probes it needs.
- No secret value is in a manifest, a ConfigMap or the reply.
- The reply names what was not tried on a real cluster, and how to roll back.

## Sections (same folder)

- `SKILL-deployment.md`: the full production Deployment. Read before writing one.
- `SKILL-probes.md`: probe YAML and the wrong patterns.
- `SKILL-network.md`: Service and Ingress with TLS.
- `SKILL-config.md`: ConfigMap, Secret, and resource examples.
- `SKILL-access.md`: ServiceAccount, Role and RoleBinding. Read when the app calls the Kubernetes API.
- `SKILL-scaling.md`: autoscaler, disruption budget, quotas, Job and CronJob.
- `SKILL-debug.md`: the `kubectl` commands for each problem.
- `SKILL-checks.md`: wrong and right side by side, and the full checklist. Read for a review.
