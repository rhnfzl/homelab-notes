# Operations

I use a different check for each stage of a change. A green build tells me the change passed its tests. A fresh data row or a read from restored storage tells me the result still works after deployment.

| I want to | Start here | What I check |
| --- | --- | --- |
| Take an update safely | [Dependency quarantine and rollout](runbooks/dependency-updates.md) | Compare the eligible digest, reviewed PR head, applied pin, and service result. |
| Investigate a quiet data feed | [Freshness and configuration drift](#freshness-and-configuration-drift) | Read the latest output and check whether the expected producer is still present. |
| Trace a failing request | [Network paths](runbooks/network-paths.md) | Check name resolution, route selection, and the application in order. |
| Check a service's outbound access | [Outbound access](#outbound-access) | Verify one needed destination and one expected denial from the same workload. |
| Maintain a container host | [Service operations](runbooks/service-operations.md) | Compare host pressure, service status, and a real application action. |
| Recover after a failure | [Backup coverage](backups.md#choose-a-recovery-path) and [rebuild order](rebuild-order.md) | Restore the right data into an isolated target and exercise it through the application. |
| Recover an interrupted change | [Resume an interrupted change](#resume-an-interrupted-change) | Read the recorded operation and check its destination before retrying. |
| Explain what shipped | [CI and website publishing](ci-and-website.md) | Compare the validated revision with the revision the destination serves. |

## Freshness and configuration drift

I check the age of the last stored result because an application can stay up while a scheduled producer stops. I also check that each expected stream has a freshness rule. A missing rule prevents a useful alert even when the underlying check works. The [PostgreSQL exercise](../examples/energy-dashboard/README.md#spot-a-stalled-writer) shows a fresh stream, a stale stream, and one with no rows.

I version Grafana dashboard definitions and compare the deployed dashboards with the tracked definitions. I treat a UI edit as a proposed change. I review the definition before updating the tracked copy, since the next configuration run applies the tracked version again. For a useful comparison, focus on queries, fields and panel behavior. Leave server-generated IDs and timestamps outside the comparison.

## Outbound access

I separate traffic coming into the lab from traffic initiated by workloads. A workload that fetches external content does not need open access to management or other private networks. I document the external destinations a service needs and test from that service's network context.

In a disposable setup, use one synthetic endpoint the workload should reach and one endpoint it should be denied. Verify that both endpoints answer from an allowed test client first. Then test both from the restricted workload. This distinguishes a blocked path from a stopped service. The [network runbook](runbooks/network-paths.md) shows how to separate DNS, ingress, and application checks.

## Resume an interrupted change

I keep a record of the intended change and the result the destination can confirm. For a website build, I check the revision the site serves. For an applied pin, I check the recorded apply result and the installed version. If evidence is missing or disagrees, I investigate the attempt before repeating it.

For your own process, record a unique attempt ID and the intended revision before applying. Write the confirmed outcome before clearing the pending attempt. On restart, match the record to the current attempt. A receipt for an earlier revision cannot complete a later operation. See [website verification](ci-and-website.md#build-and-deploy-the-website) for the synthetic revision check.

## Record recovery evidence

For a drill, record the type and age of the backup, the boundary you isolated, the elapsed restore time, and one result from the application. A completed upload and a usable restore answer different questions. The [cross-service rehearsal](../examples/rebuild-rehearsal/README.md) shows what a finished drill looks like. It reports an empty replacement database before restore and a successful webhook request afterward.

The lab also has a Proxmox guest restore drill that starts a restored copy without network access. It checks for inherited host mounts, devices, and hooks before boot. It records elapsed time and requires successful cleanup before reporting a pass. See the [guest procedure](backups.md#rehearse-a-guest-restore) for the portable steps.
