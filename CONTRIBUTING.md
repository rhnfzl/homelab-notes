# Contributing

Suggest changes to the guides or standalone examples in a pull request. Use synthetic names, documentation addresses, and disposable data. For runnable examples, list prerequisites, setup, an observable result, and teardown. Include a failure check when it helps explain the behavior. Say which steps you ran and distinguish configuration checks from runtime checks.

Each active service needs an architecture group, a guide or example, and a reusable configuration or native setup profile. Add it to the [service model](reference/services.json) with a stable ID and regenerate the catalogue. Keep the scope focused on services in use. When an exercise models a private service, name what the exercise covers in its guide.

Keep each example in one folder with its README, configuration, and fixtures. Document which settings readers can change and where persistent data lives. Link the example from the [example index](examples/README.md) and [service catalogue](catalogue/README.md).

Use material you own or have permission to redistribute. Keep any required upstream notices and attribution with adapted configuration, text, or assets.

The [logical topology](reference/topology.yaml) contains approved roles and example endpoints. Describe the reader-facing change when you suggest a correction. Use the [generator and diagram export steps](docs/diagrams/README.md) when you update the catalogue or a diagram.

## Service marks

The README uses official artwork from [Proxmox](https://www.proxmox.com/en/about/company-details/media-kit), [Home Assistant](https://contributors.home-assistant.io/brand/name-and-logo/), [n8n](https://guidelines.n8n.design/logo), and [Renovate](https://docs.renovatebot.com/logo-brand-guidelines/). The repository license covers the original material here. The artwork remains subject to its owner's terms.

The README badge style was inspired by [Markdown Badges](https://github.com/Ileriayo/markdown-badges).
