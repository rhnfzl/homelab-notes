# How I change the lab

I use Terraform to declare Proxmox guests, Ansible to configure them, and Renovate to track updates. Each tool changes a different part of the setup. I can review a guest change separately from an app update.

## Terraform creates the guest

I declare system containers with the Proxmox provider. A declaration records the template, storage, network, and resources the guest needs. I read the plan for replacements and disk changes before applying it. I check whether the workload's state is on a disk or volume Terraform would replace.

The [Terraform exercise](../examples/infrastructure-as-code/README.md#check-a-guest-plan-without-proxmox) checks an example container plan with a mocked provider. It needs no Proxmox API access.

## Ansible configures the service

After a guest is reachable, Ansible prepares the host and deploys the service configuration. I keep reusable settings together and supply site-specific inventory and credentials separately. I check which hosts a play targets before running it. A repeat run should report no change when the guest already matches the configuration.

Semaphore UI gives selected maintenance tasks a repeatable entry point. I check the revision and inventory before running a job. See the [Semaphore runbook](runbooks/service-operations.md#semaphore-ui) and [Ansible exercise](../examples/infrastructure-as-code/README.md#apply-a-local-configuration-twice).

## Renovate proposes updates

Renovate tracks pinned dependencies. I use a release-age rule for versioned updates and a separate observation history for selected mutable image tags. The [dependency update runbook](runbooks/dependency-updates.md) explains what can advance automatically, what stays in review, and what the deployment host checks.

The [offline exercise](../examples/infrastructure-as-code/README.md#replay-a-mutable-tag-offline) shows how a previous digest can become eligible while the current tag is still in quarantine.

The [CI and website guide](ci-and-website.md) shows which checks run in the lab and how a separate builder ships the website.

## Verify one change

1. Review the diff. Identify which guest, app, or dependency changes.
2. Check the plan or render the Compose config. Confirm the target and storage paths.
3. Confirm that a current backup covers state the change can affect.
4. Apply the change to its intended target. Check both service health and one operation a user relies on.
5. If the operation fails, use the previous configuration or the documented restore procedure.

Use the [backup guide](backups.md) for application and guest recovery. The [local exercise](../examples/infrastructure-as-code/README.md) uses synthetic inputs. Its checks apply to that exercise.
