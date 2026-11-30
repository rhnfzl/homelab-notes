# Architecture diagrams

The [lab overview](lab-overview.excalidraw) shows the roles Proxmox guests handle. The [energy flow](energy-flow.excalidraw) shows how readings reach Grafana. Import either source into [Excalidraw](https://excalidraw.com/) to edit it.

The [service model](../../reference/services.json) supplies catalogue entries, diagram labels, and connections. Keep service IDs stable when display names change. Edit layout in Excalidraw and preserve the element IDs for boxes, labels, and arrows. When you add an element, register its ID in the corresponding view.

From the repository root, run `python3 scripts/service_model.py` to update the catalogue and scenes. Run `python3 scripts/service_model.py --check` to check that the catalogue, scenes, and theme previews agree.

When a scene changes, export both themes for GitHub. Use Node.js 22 or newer, a browser supported by the [Excalidraw CLI](https://github.com/excalidraw/cli), and ImageMagick.

```sh
for stem in lab-overview energy-flow; do
  for theme in light dark; do
    output="docs/diagrams/$stem-$theme.png"
    npx --yes @excalidraw/cli@1.2.0 render "docs/diagrams/$stem.excalidraw" \
      --fonts-url none --theme "$theme" --transparent --scale 2 --out "$output" || exit 1
    magick "$output" -strip -define png:exclude-chunks=all "PNG32:$output" || exit 1
  done
done
python3 scripts/service_model.py --record-previews
python3 scripts/service_model.py --check
```

Review the labels at phone width in both themes. Use logical roles and synthetic values in the source and previews.
