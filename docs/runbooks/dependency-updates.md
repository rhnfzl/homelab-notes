# Update dependencies with quarantine

I use Renovate to find updates automatically. I give each proposed version time to age before it can reach the lab. For selected changes, a separate host updater checks the merged change, applies it, and verifies service health.

## From discovery to deployment

| Stage | What I require | Why it matters |
| --- | --- | --- |
| Versioned release | Use a release timestamp and a 14-day minimum age. For covered sources, hold updates when the timestamp is missing. | A newly published dependency cannot enter the normal path immediately. |
| Mutable tag | Resolve the tag to a digest and record when that digest was first observed. Wait 14 days. A superseded digest needs at least seven observed days on the tag to remain eligible. | A frequently republished tag can still yield an older eligible digest. A short-lived digest drops out. |
| Pull request | Pin the exact bytes and test the exact PR head. A hold blocks the automated path. A new commit starts the review window again. | A review of one digest cannot approve a later change to the PR. |
| Host apply | Accept only eligible merged changes. The image updater limits changes to image pins in its own Compose file and checks that the repository stays the same. Other changes follow their own manual or configured path. | Approval to change an image version gives limited deployment authority. |
| Health and recovery | Check affected services and restore the prior pin if the rollout fails its health checks. Review migrations ahead of time. | An older image might fail against a newer data schema. Keep a tested data restore for changes that can migrate state. |

The mutable-tag watcher handles selected GHCR tags. It stores observation history between runs. The interval between polls limits what it sees. A tag that changes and changes back between polls will go unnoticed. If the watcher observes a return to a known digest, it discards the later candidates it recorded. An image has to remain available by digest when the updater pulls it.

I keep changes such as major releases, selected database migrations, and updates to the tools that enforce CI checks in manual review. The eligibility check only answers whether a candidate may proceed. Checks on the exact PR, scope checks on the host, and a health check answer different questions.

## Check what is deployed

A digest pin fixes which bytes to inspect. I also scan the packages found in locally deployed container images. That inventory includes stopped containers. The scanner reads the committed image filesystem and checks whether the inventory changed during the scan. An advisory result and a scanner failure need different responses. The first tells me what the scanner found. The second means I lack a current result.

Known-vulnerability checks cover the packages the scanner can identify. Mounted data and the writable container layer sit outside that check. Release age describes publication or observation time. The image pull in this path does not enforce signatures or provenance.

## Recover an interrupted update

Keep the reviewed revision and expected digest until the deployment has a confirmed outcome. Before retrying, compare that record with the pin on disk, the affected service's running image, and an application-level health check.

| Evidence | Decision |
| --- | --- |
| Matching pin and running digest, with a passing application check | Record the successful outcome for this revision. |
| Prior pin and running image, with a passing application check | Record that the previous version is running. Retry the reviewed candidate only if it is still eligible. |
| Pin and running image disagree, or health is unknown | Keep the attempt pending. Read the apply and application logs before repeating any change. |

A registry timeout or a maintenance lock can delay a retry. Keep the attempt tied to the same revision and validate again before applying. Stop automatic retries if the intended revision changed or recovery needs a data migration. An image rollback alone cannot undo a schema change.

## Try the rules offline

The [Renovate settings and observation replay](../../examples/infrastructure-as-code/README.md#replay-a-mutable-tag-offline) use fabricated digests and no registry credentials. The exercise verifies eligibility, expiry of short-lived candidates, and rollback of a tag to an earlier digest. The Renovate configuration uses a Docker Hub example. Renovate's Docker release-age support depends on Docker Hub timestamps. The separate observation replay models the selected GHCR case. It leaves PR creation, host deployment, image scanning, and service rollback outside the exercise.

See [Renovate release-age behavior](https://docs.renovatebot.com/configuration-options/#minimumreleaseagebehaviour) and [CI in the homelab](../ci-and-website.md).
