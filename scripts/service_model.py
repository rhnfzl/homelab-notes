#!/usr/bin/env python3
"""Render or check the reviewed service catalogue and diagram labels."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DIAGRAMS = ROOT / "docs/diagrams"
START = "<!-- service-catalogue:start -->"
END = "<!-- service-catalogue:end -->"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def emit(path, content, check):
    if check:
        require(path.read_text() == content, f"{path.relative_to(ROOT)} is stale")
    else:
        path.write_text(content)


def json_text(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate model key {key}")
        result[key] = value
    return result


def render_catalogue(groups, entities, check):
    path = ROOT / "catalogue/README.md"
    page = path.read_text()
    architecture = (ROOT / "docs/architecture.md").read_text()
    before, body = page.split(START)
    _, after = body.split(END)
    nav = []
    tables = []
    services = {}
    for group_id, group in groups.items():
        require(
            f"catalogue/README.md#{group_id})" in architecture,
            f"Missing architecture link for {group_id}",
        )
        title = group["title"]
        slug = re.sub(r"[^\w\s-]", "", title.lower()).replace(" ", "-")
        require(slug == group_id, f"Section heading and ID disagree for {group_id}")
        nav.append(f"- [{title}](#{group_id})")
        table = [
            f"## {title}",
            "",
            f"| {group['column']} | What I use it for | Guide or example | Reusable configuration |",
            "| --- | --- | --- | --- |",
        ]
        require(group["services"], f"Empty catalogue group {group_id}")
        for service_id, row in group["services"].items():
            require(service_id not in entities, f"Duplicate ID {service_id}")
            require(
                re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", service_id),
                f"Invalid service ID {service_id}",
            )
            name, purpose, guide, configuration = row
            require(
                all(
                    field.strip() and "|" not in field and "\n" not in field
                    for field in row
                ),
                f"Invalid catalogue fields for {service_id}",
            )
            require(
                "](" in guide and "](../examples/" in configuration,
                f"Missing guide or example for {service_id}",
            )
            require(name not in services.values(), f"Duplicate service name {name}")
            entities.add(service_id)
            services[service_id] = name
            table.append(f"| {name} | {purpose} | {guide} | {configuration} |")
        tables.append("\n".join(table))
    generated = "\n".join(nav) + "\n\n" + "\n\n".join(tables)
    emit(path, f"{before}{START}\n{generated}\n{END}{after}", check)
    return services


def nearest_box(point, nodes, elements):
    x, y = point

    def distance(box_id):
        box = elements[box_id]
        left, top = box["x"], box["y"]
        right, bottom = left + box["width"], top + box["height"]
        if left <= x <= right and top <= y <= bottom:
            return min(x - left, right - x, y - top, bottom - y) ** 2
        return max(left - x, x - right, 0) ** 2 + max(top - y, y - bottom, 0) ** 2

    return min(nodes, key=distance)


def render_view(stem, view, entities, services, check):
    path = DIAGRAMS / f"{stem}.excalidraw"
    scene = json.loads(path.read_text())
    elements = {e["id"]: e for e in scene["elements"] if not e["isDeleted"]}
    require(
        len(elements) == len(scene["elements"]),
        f"{stem} has deleted or duplicate elements",
    )
    for section, kind in (
        ("nodes", "rectangle"),
        ("arrows", "arrow"),
        ("labels", "text"),
    ):
        expected = {key for key, element in elements.items() if element["type"] == kind}
        require(
            set(view[section]) == expected,
            f"{stem} scene {section} differ from the service model",
        )
    for key, entity in view["nodes"].items():
        require(entity in entities, f"{stem} references unknown entity {entity}")
        elements[key]["customData"] = {"entity": entity}
    for key, (source, target) in view["arrows"].items():
        require(
            source in view["nodes"] and target in view["nodes"] and source != target,
            f"{stem} has invalid endpoints for {key}",
        )
        arrow = elements[key]
        for index, binding, node in (
            (0, "startBinding", source),
            (-1, "endBinding", target),
        ):
            if arrow[binding]:
                endpoint = arrow[binding]["elementId"]
            else:
                require(
                    arrow["angle"] == 0, f"{stem} has a rotated unbound arrow at {key}"
                )
                x, y = arrow["points"][index]
                point = (arrow["x"] + x, arrow["y"] + y)
                endpoint = nearest_box(point, view["nodes"], elements)
            require(
                endpoint == node,
                f"{stem} arrow {key} points to a different box than the model",
            )
        arrow["customData"] = {"from": source, "to": target}
    for key, value in view["labels"].items():
        label = (
            services[view["nodes"][value["node"]]] if isinstance(value, dict) else value
        )
        elements[key].update(text=label, originalText=label)
    emit(path, json_text(scene), check)
    return path


def previews(scenes):
    names = [
        name
        for scene in scenes
        for name in (scene.name, f"{scene.stem}-light.png", f"{scene.stem}-dark.png")
    ]
    return json_text(
        {
            name: sha256((DIAGRAMS / name).read_bytes()).hexdigest()
            for name in sorted(names)
        }
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="verify the catalogue, scenes and preview receipt",
    )
    mode.add_argument(
        "--record-previews",
        action="store_true",
        help="record both themes after exporting the scenes",
    )
    args = parser.parse_args()
    model = json.loads(
        (ROOT / "reference/services.json").read_text(), object_pairs_hook=unique_keys
    )
    groups = model["groups"]
    actors = model["actors"]
    entities = set(groups) | set(actors)
    require(len(entities) == len(groups) + len(actors), "Duplicate actor or group ID")
    check_content = args.check or args.record_previews
    services = render_catalogue(groups, entities, check_content)
    views = model["views"]
    require(
        {f"{stem}.excalidraw" for stem in views}
        == {p.name for p in DIAGRAMS.glob("*.excalidraw")},
        "Diagram views differ from the scene files",
    )
    scenes = [
        render_view(stem, view, entities, services, check_content)
        for stem, view in views.items()
    ]
    if check_content:
        emit(DIAGRAMS / "previews.json", previews(scenes), args.check)
        print(
            f"Checked {len(services)} services, {len(groups)} groups and {len(scenes)} views."
        )


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError) as error:
        sys.exit(f"Service model: {error}")
