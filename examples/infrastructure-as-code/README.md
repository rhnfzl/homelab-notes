# From guest plan to dependency update

Check how Terraform, Ansible, and Renovate handle different parts of a change. The [lab guide](../../docs/infrastructure-as-code.md) explains how I use these tools together.

Run the commands from `examples/infrastructure-as-code`. Use Terraform 1.7 or newer, `ansible-core`, Docker, and a shell. Terraform downloads its provider during setup. Docker downloads the Renovate validator image on first use.

## Check a guest plan without Proxmox

```sh
terraform fmt -check
terraform init -backend=false
terraform validate
terraform test
```

`terraform test` runs a plan with a mocked provider and checks that the example guest would be stopped and unprivileged. The host and datastore are synthetic. This exercise needs no Proxmox credentials.

## Apply a local configuration twice

```sh
fixture_dir=$(mktemp -d)
ansible-playbook -i localhost, configure.yml --check -e "fixture_dir=$fixture_dir"
ansible-playbook -i localhost, configure.yml -e "fixture_dir=$fixture_dir"
ansible-playbook -i localhost, configure.yml -e "fixture_dir=$fixture_dir"
grep -Fx 'label = example-service' "$fixture_dir/homelab-example.ini"
rm "$fixture_dir/homelab-example.ini"
rmdir "$fixture_dir"
```

The check predicts a write. The first apply creates the file. The second apply reports `changed=0` because the file already has the required settings.

## Validate update rules

```sh
docker run --rm --network none \
  -v "$PWD/renovate.example.json:/review/renovate.example.json:ro" \
  --entrypoint renovate-config-validator renovate/renovate:45.5.0 \
  --strict --no-global /review/renovate.example.json
```

The validator checks the sample rules. They limit dependency proposals to the FreshRSS Compose file and the Terraform example. Use the [Renovate docs](https://docs.renovatebot.com/) for setup in a test repository.

## Replay a mutable tag offline

Use Python 3.9 or newer with IANA timezone data. Run the commands from this directory. The example uses synthetic digests and timestamps.

```sh
python3 quarantine.py
python3 -B -m unittest -v test_quarantine
```

The command returns the older digest. It was first seen 15 days before evaluation and remained on the tag for eight days. The current digest is only seven days old. The tests cover the age boundary, short-lived candidates, a rollback to an earlier digest, and invalid inputs.

For the two-tag test, the reader and cache images first appear on day zero. On day 15 only the reader lookup succeeds. The test expects only the reader in the result. Both qualify on day 16 when the cache responds with its original digest.

`eligible_updates` reads each tag's prior observations and the current successful lookups. Omit a tag when its lookup fails. The caller owns the history and would save successful observations after each poll. This example keeps everything in memory.

The public Renovate settings use a release timestamp and enable Docker digest pinning. The Python replay illustrates the separate observation policy for a registry tag. It reads no registry or production state and opens no pull request. See the [dependency update runbook](../../docs/runbooks/dependency-updates.md) for the remaining controls.

## What I checked

The mocked Terraform plan passed. Ansible predicted one change, wrote the expected settings, and reported zero changes on its second apply. The Renovate validator passed with network access disabled. The observation replay returned the older digest. The tests also checked a missing lookup and a withdrawal on the current poll. These checks do not need credentials or a target guest.
