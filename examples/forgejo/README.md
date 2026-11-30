# Host a Git repository with Forgejo

Set up a Git forge on your machine. Create a private sample repository and clone it over HTTP.

## Run

Install Docker with the Compose plugin and Git. Run these commands from this directory.

```sh
docker compose config --quiet
docker compose up --detach --wait
docker compose exec forgejo forgejo admin user create \
  --username labadmin --email labadmin@example.test --random-password --admin
```

Open <http://127.0.0.1:13000/>. Sign in with `labadmin` and the generated password. Create a private repository named `lab-notes` and select **Initialize repository** with a README.

Clone into a temporary directory. Git prompts for the sample account credentials.

```sh
work_dir="$(mktemp -d)"
git clone http://127.0.0.1:13000/labadmin/lab-notes.git "$work_dir/lab-notes"
git -C "$work_dir/lab-notes" log -1 --oneline
original_commit=$(git -C "$work_dir/lab-notes" rev-parse HEAD)
```

The Git log shows the initial commit. The example exposes HTTP on your machine and disables SSH and self-registration. Forgejo stores its SQLite database and Git repositories in the `repositories` volume.

## Stop and check persistence

```sh
docker compose down
docker compose up --detach --wait
git -C "$work_dir/lab-notes" fetch origin
fetched_commit=$(git -C "$work_dir/lab-notes" rev-parse refs/remotes/origin/HEAD)
test "$original_commit" = "$fetched_commit" && printf 'Original commit found\n'
```

Expect `Original commit found`. Stop the service with `docker compose down`. `docker compose down --volumes` deletes the example's Forgejo account and repositories.

I tested admin sign-in, private repository creation, cloning over HTTP, and fetching the original commit after replacing the container.

[Forgejo Docker installation](https://forgejo.org/docs/v17.0/admin/installation/docker/) · [Forgejo CLI](https://forgejo.org/docs/v17.0/admin/command-line/)
