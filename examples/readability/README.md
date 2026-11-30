# Extract a sample article with Readability

Send a synthetic article to Readability JS Server. The service fetches the article from a local fixture and returns its title and main text as Markdown.

## Run and check

Install Docker with the Compose plugin. Run these commands in this directory.

```sh
docker compose config --quiet
docker compose up --detach --wait
docker compose exec -T extractor node - < check.js
```

[The check](check.js) sends a fixed URL to `POST /`. It expects the title `A paper catalogue for shared books`, checks for the article text, and verifies that the navigation and footer are absent.

The services share an internal Docker network with no published ports. The extractor's private-network block is disabled for this isolated fixture. Keep the upstream default block on a production extractor that accepts URLs.

## Stop

```sh
docker compose down
```

The example stores no articles after the request. I tested both health checks and used the API to extract the article from the local fixture. [Readability JS Server v2.0.4](https://github.com/phpdocker-io/readability-js-server/tree/v2.0.4) · [Mozilla Readability](https://github.com/mozilla/readability)
