# Rehearse a tree restore with Gramps Web

Recover two fictional people and their relationship in a fresh Gramps Web instance. The fixture is a GEDCOM file, a format for exchanging genealogy records. The rehearsal uses Gramps XML to transfer the tree to the restore instance.

## Start two isolated instances

Install Docker with Compose. Run these commands from this directory. Each Compose project has its own writable container state. The containers have no network interfaces apart from loopback. After Docker fetches the image, the exercise can run offline.

```sh
docker compose config --quiet
docker compose -p homelab-gramps-source up --detach --wait
docker compose -p homelab-gramps-restore up --detach --wait
```

## Import the fixture and recover it into the second instance

Copy the GEDCOM into the source. The Gramps CLI needs the data path that Gramps Web uses in this image. Open the empty `Fixture tree` that the web app created at startup.

```sh
docker compose -p homelab-gramps-source cp fictional-tree.ged family-tree:/tmp/fictional-tree.ged
docker compose -p homelab-gramps-source exec -T family-tree \
  gramps --config database.path:/root/.gramps/grampsdb --open 'Fixture tree' \
  --import /tmp/fictional-tree.ged --export /tmp/tree.gramps </dev/null
```

Send the export to the restore instance. Import it into an empty tree, then export the recovered tree for inspection.

```sh
docker compose -p homelab-gramps-source exec -T family-tree cat /tmp/tree.gramps </dev/null | \
  docker compose -p homelab-gramps-restore exec -T family-tree sh -c 'cat > /tmp/restore.gramps'
docker compose -p homelab-gramps-restore exec -T family-tree \
  gramps --config database.path:/root/.gramps/grampsdb --open 'Fixture tree' \
  --import /tmp/restore.gramps --export /tmp/recovered.gramps </dev/null
```

The CLI can print a display warning in a headless container. Check that the import and export complete, then verify the recovered records.

```sh
docker compose -p homelab-gramps-restore exec -T family-tree python3 - <<'PY'
import gzip
import xml.etree.ElementTree as ET

with gzip.open('/tmp/recovered.gramps') as archive:
    root = ET.parse(archive).getroot()

people = root.findall('./{*}people/{*}person')
families = root.findall('./{*}families/{*}family')
assert len(people) == 2 and len(families) == 1
assert {person.findtext('./{*}name/{*}first') for person in people} == {'River', 'Sage'}
linked = {
    member.attrib['hlink']
    for tag in ('father', 'mother')
    for member in families[0].findall(f'./{{*}}{tag}')
}
assert linked == {person.attrib['handle'] for person in people}
print('Restored both fictional people and their family relationship.')
PY
```

## Clean up

```sh
docker compose -p homelab-gramps-source down
docker compose -p homelab-gramps-restore down
```

These commands remove the two containers and their temporary trees.

## What I checked

I started both Gramps Web instances and checked their health. The CLI imported and exported the fixture. The second instance recovered the two people and one family that links them. I also read both people and the family through the restored instance's authenticated Web API. Account settings, media files, and production backup schedules need separate checks. [Gramps Web quickstart](https://github.com/gramps-project/gramps-web-docs/blob/main/docs/en/install_setup/quickstart.md), [Gramps Web backup guide](https://github.com/gramps-project/gramps-web-docs/blob/main/docs/en/administration/backups.md), and [family tree runbook](../../docs/runbooks/personal-apps.md#family-tree-with-gramps-web).
