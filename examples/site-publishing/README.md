# Build and check a website release

Project two fields from a synthetic source, build an Astro site, and compare its served build identifier with the intended revisions. The [CI and website guide](../../docs/ci-and-website.md) explains the production jobs.

Use Node.js 22.23.4 or newer, npm, Python 3, jq, and curl. Run the commands from this example directory. npm downloads the tools on first use.

## Prepare inputs and build

The projection copies only `revision` and `notice`. Review the content of both fields before you reuse it with real inputs. The `internal` field is a synthetic marker used to check the boundary.

```sh
mkdir -p src/data
jq -e -f public-inputs.jq fixture.json > src/data/public.json
npm install --ignore-scripts
ASTRO_TELEMETRY_DISABLED=1 PUBLIC_BUILD_REVISION=fixture-code-a npm run build
```

## Verify the release

Open another terminal in this directory and run `python3 -m http.server 18080 --bind 127.0.0.1 --directory dist`.

```sh
curl -fsS http://127.0.0.1:18080/ | grep -F 'Example service is available'
curl -fsS http://127.0.0.1:18080/.well-known/deployment.json | \
  jq -e '.code == "fixture-code-a" and .data == "fixture-data-a"'
if grep -R -F 'Fixture marker that must stay out of the build' dist; then
  false
else
  test "$?" -eq 1
fi
```

Change the expected data revision in the `jq` check. It should now fail. The same comparison detects a stale version after deployment.

## Reuse the Cloudflare configuration

Point `assets.directory` in [wrangler.toml](wrangler.toml) to your built output. Validate the deployment configuration with `npx --yes wrangler@4.169.1 deploy --dry-run`. A live deploy needs a test account and an authorized deploy credential. Keep that credential in the deploy step after the build and repeat the release check against the test hostname.

Stop the local server when finished. The build writes only generated inputs and assets in this example directory.

I served the generated assets locally and checked the expected revision pair. A stale expected revision failed the check. The internal marker was absent, and the Wrangler dry run passed without a deploy credential.

[Astro deployment guide](https://docs.astro.build/en/guides/deploy/cloudflare/) · [Cloudflare Workers static assets](https://developers.cloudflare.com/workers/static-assets/)
