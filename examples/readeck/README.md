# Readeck

Save web pages and keep PDF links for later. Use Docker with the Compose plugin. The example listens on your machine and stores data in a named volume.

```sh
docker compose -f base.compose.yaml -f example.compose.yaml config --quiet
docker compose -f base.compose.yaml -f example.compose.yaml up --detach --wait
```

Open <http://localhost:8000> and create a disposable account. Choose a public sample article and a public PDF you can share. This walkthrough needs outbound access to those URLs.

Save both links. Check whether Readeck offers a readable view for the article. Open the original link for the PDF and check whether Readeck stored a copy or just the link. Keep a separate backup of any PDF you need to recover.

Restart the service and find both bookmarks again.

```sh
docker compose -f base.compose.yaml -f example.compose.yaml restart readeck
```

Stop the service when finished. `down` keeps the volume. Use `down --volumes` to delete the disposable bookmarks and account.

```sh
docker compose -f base.compose.yaml -f example.compose.yaml down
```

I tested sign-in and saved a synthetic article and a direct PDF link. Both bookmarks survived a restart. The article had a readable archive. The tested release kept the PDF link without archiving its file. A restore from backup has yet to be tested.
