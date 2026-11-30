# Check a disposable CI runner

Route one manual GitHub Actions job to a Linux guest. The [CI guide](../../docs/ci-and-website.md#run-ci-in-the-homelab) explains how I reset the guest between jobs.

1. Create a Linux test guest on an isolated network. Give it an unprivileged runner user, outbound access to GitHub, and no host mounts or Docker socket.
2. Install the GitHub Actions runner. Prepare a clean snapshot before you register a runner.
3. Use a private test repository you control. Copy `runner-check.example.yml` to `.github/workflows/runner-check.yml` there.
4. From a separate controller, generate a repository-scoped, just-in-time configuration. Replace `null` in the [example request](jit-request.example.json) with your test runner group's ID. Start the runner under its unprivileged account with `./run.sh --jitconfig "$RUNNER_JIT_CONFIG"`.
5. Dispatch **Check a disposable runner**. Look for `Disposable runner ready` in the job output.
6. Verify the one-job runner exits. Before reusing the guest, restore its snapshot. Delete the test workflow when you finish the exercise.

Keep registration credentials on the controller. Use synthetic jobs in the test repository. For a local check, run the workflow's shell block as an unprivileged user inside the Linux guest. GitHub routing requires a test repository and a registered runner.

I linted the workflow and ran its shell block in a Linux container. It passed as an unprivileged user and rejected root. The local test did not register a runner or dispatch a job.

[Self-hosted runners](https://docs.github.com/en/actions/reference/runners/self-hosted-runners) · [Generate a just-in-time runner configuration](https://docs.github.com/en/rest/actions/self-hosted-runners#create-configuration-for-a-just-in-time-runner-for-a-repository)
