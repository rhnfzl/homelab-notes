# Update dependencies with quarantine

I use Renovate to find updates automatically. I give each proposed version time to age before it can reach the lab. For selected changes, a separate host updater checks the merged change, applies it, and verifies service health.

## From discovery to deployment

| Stage | What I require | Why it matters |
| --- | --- | --- |
| Versioned release | Use a release timestamp and a 14-day minimum age. For covered sources, hold updates when the timestamp is missing. | A newly published dependency cannot enter the normal path immediately. |
| Mutable tag | Resolve the tag to a digest and record when that digest was first observed. Wait 14 days. A superseded digest needs at least seven observed days on the tag to remain eligible. | A frequently republished tag can still yield an older eligible digest. A short-lived digest drops out. |
| Pull request | Test the latest commit. A hold blocks automation. For a mutable tag, recheck the proposed digest against the current registry result. | A new commit needs fresh validation. An unchanged digest keeps its observation history. |
| Host apply | Accept only eligible merged changes. The image updater limits changes to image pins in its own Compose file and checks that the repository stays the same. Other changes follow their own manual or configured path. | Approval to change an image version gives limited deployment authority. |
| Health and recovery | Check affected services and restore the prior pin if the rollout fails its health checks. Review migrations ahead of time. | An older image might fail against a newer data schema. Keep a tested data restore for changes that can migrate state. |

The watcher tracks selected mutable tags on GitHub Container Registry (GHCR) and Docker Hub. A digest identifies the exact image behind a tag. The watcher keeps a separate history for each tag. A change that reverses between polls can go unnoticed.

### When a registry stops answering

Suppose both tags have pointed to their current images for 15 observed days. One lookup fails today. The watcher keeps that tag's history but excludes its image from this run. The other image can still qualify. A pull request that includes the unresolved image must wait.

When the lookup works again, compare the digest with its history. A return to a known digest withdraws the later candidates. The updater still needs to pull the selected image by digest.

Before an automatic merge, check that only the approved image references changed. All services sharing a reference must agree on its digest. Require the latest validation run on the exact commit to pass. An earlier pass cannot override a newer failure or a pending run.

### Changes I review manually

I review major releases, selected database migrations and updates to the tools that enforce CI checks. The eligibility check only answers whether a candidate may proceed. I also verify the exact commit, the changes allowed on the host and the health of the updated service.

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

The [offline replay](../../examples/infrastructure-as-code/README.md#replay-a-mutable-tag-offline) uses fabricated digests. It covers short-lived candidates, a tag rollback and a missed lookup for one of two tags. The separate Renovate example uses release timestamps. Neither exercise contacts a registry to resolve tags, opens a pull request or changes a running service.

See [Renovate release-age behavior](https://docs.renovatebot.com/configuration-options/#minimumreleaseagebehaviour) and [CI in the homelab](../ci-and-website.md).
