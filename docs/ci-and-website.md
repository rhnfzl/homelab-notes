# CI and website publishing

I use the homelab to run repository checks and update my website. Two Proxmox guests handle those jobs. The CI guest runs GitHub Actions jobs. The website builder runs its own build and deploy process.

## Run CI in the homelab

GitHub Actions queues the homelab's validation jobs and shows the results on the pull request. A self-hosted Linux runner in Proxmox runs the checks. The validation suite checks configuration, scans for secrets, and runs tests. The runner also handles selected dependency maintenance jobs.

1. The controller restores the CI guest from a clean snapshot and checks its network restrictions.
2. It registers a short-lived runner with GitHub for one job.
3. The runner reports the result to GitHub and exits. The next job starts from the clean snapshot again.

The job runs without host administration access or a Docker socket. Runner registration stays with the controller. Validation uses no shared writable Actions cache. The container shares the Proxmox kernel, so I restrict it to trusted repositories.

If a check stays queued, I check runner availability first. If the job started and failed, I read the first failing check. Before merging I confirm that the passing result belongs to the current pull request head.

## Recover interrupted runner maintenance

I stop the job controller before changing the runner's clean baseline. Maintenance can interrupt an active job. I keep the existing snapshot selected until the replacement passes its checks.

1. Record whether the controller was accepting jobs, then stop it and restore the selected baseline.
2. Apply the runner changes and verify its tools inside the job environment. Check that no previous job state remains.
3. Save and select the replacement snapshot only after those checks pass. Restore the controller's recorded state.
4. If maintenance stops before completion, leave the controller stopped. Verify the selected snapshot and resume maintenance from the last verified baseline.

For a dry run, label two disposable snapshots A and B. Start maintenance with A selected, then simulate a failure before B passes verification. Expect A to stay selected and the controller to stay stopped. Repeat with a passing verification and confirm a fresh job starts from B.

## Build and deploy the website

I run the full website checks on my Mac before opening my own batch pull requests. Other pull requests can use GitHub-hosted checks. The website builder is a separate Proxmox guest with its own acceptance checks.

| Stage | What happens |
| --- | --- |
| Select inputs | The builder checks for changes to `main` and the generated-data branch. A timed refresh also covers changes to approved feeds. |
| Build | The builder starts with a clean copy of the selected code, adds the selected data, installs dependencies and builds the Astro site. |
| Check the result | The builder runs acceptance checks on the generated site before each upload. This includes builds where only the data changed. |
| Deploy | A separate deploy step uses Wrangler to upload the static assets and Worker to Cloudflare. The build process cannot read the deploy credential. |
| Confirm | The builder reads the live site and checks that its public build identifier matches the intended source and data revisions. |

The website reads published inputs. A scheduled publisher in the homelab selects the fields that can leave it. Some inputs go to the `data` branch for the static build. Dynamic inputs can go to Cloudflare KV for the Worker to read. The public site has no connection to the private database.

## When the code updates but the data stays old

New site code can go live with the previous data when a new data file breaks the build. The builder records which combination went live and keeps the failed combination open for investigation.

Suppose the site serves code A with data 1. Data 2 arrives and breaks the build before upload.

| What changed | What readers see |
| --- | --- |
| Only data 2 arrived | The site keeps serving A with 1. |
| Code B also arrived | The builder tries B with 1. Readers get B with 1 if that build passes and deploys. |
| Corrected data 3 arrives | The builder tries the latest code with 3. Verify both revisions on the live site. |

This fallback needs a previously deployed data revision. Once upload starts, the builder checks the live result before treating the release as confirmed. It never switches data as a response to an uncertain upload.

Use the [local release check](../examples/site-publishing/README.md#verify-the-release) to spot a mismatch without deploying anything.

## Check a missing update

- **Pending.** Check whether the builder timer ran and saw the expected code and data revisions.
- **Build failed.** Check which data revision failed and whether the builder kept the last working data. Correct the rejected input or failing check.
- **Deploy reported success.** Check the live build identifier. A mismatch leaves the release unconfirmed.
- **Builder unavailable.** When enabled and hosted minutes are available, the GitHub Actions fallback checks whether the live release needs an update.
- **Bad release.** Revert the bad source change for a lasting rollback. If you roll back directly at Cloudflare, account for both deployers before resuming automatic updates.

This guide describes the configured paths. The checks above are for diagnosis. This edition was verified against the workflow and builder definitions. It did not trigger a production deployment.

See [dependency quarantine](runbooks/dependency-updates.md) for the separate path that validates and rolls out selected service updates.
