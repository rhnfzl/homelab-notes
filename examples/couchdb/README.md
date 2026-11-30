# Save a document in CouchDB

Run a single CouchDB node and save a synthetic document over HTTP. This example shows how the database keeps that document when you replace its container.

## Run

Install Docker with the Compose plugin, `curl`, and `openssl`. Run these commands from this directory.

```sh
umask 077
cp .env.example .env
openssl rand -hex 18
```

Save the generated value as `COUCHDB_PASSWORD` in `.env`. Keep `.env` private. The service uses port `15984` on your machine by default.

```sh
docker compose config --quiet
docker compose up --detach --wait
curl --fail --silent --show-error http://127.0.0.1:15984/_up
```

The last command returns `{"status":"ok"}`. Use the password you created when `curl` prompts for it.

```sh
curl --fail --user labadmin --request PUT http://127.0.0.1:15984/lab_notes
curl --fail --user labadmin --request PUT \
  --header 'Content-Type: application/json' \
  --data '{"title":"Sample document"}' http://127.0.0.1:15984/lab_notes/demo
curl --fail --user labadmin http://127.0.0.1:15984/lab_notes/demo
```

The last command returns a document with the title `Sample document`. You can also open the database's Fauxton interface at <http://127.0.0.1:15984/_utils/>.

Try creating a different fixture document without credentials. Expect HTTP `401`.

```sh
curl --silent --show-error --output /dev/null --write-out '%{http_code}\n' \
  --request PUT --header 'Content-Type: application/json' \
  --data '{"title":"Anonymous fixture"}' http://127.0.0.1:15984/lab_notes/anonymous
```

## Stop and check persistence

```sh
docker compose down
docker compose up --detach --wait
curl --fail --user labadmin http://127.0.0.1:15984/lab_notes/demo
docker compose down
```

The `documents` volume retains the document across these commands. `docker compose down --volumes` deletes this example's database volume and its contents.

I tested startup, document creation and reading, rejection of an unauthenticated write, and a read after container replacement. This is a local admin exercise. Use separate client accounts and database permissions before connecting an application.

[CouchDB single-node setup](https://docs.couchdb.org/en/stable/setup/single-node.html) · [Container image source](https://github.com/apache/couchdb-docker)
