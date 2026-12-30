"""Build one offline PR review from verified findings. Standard library only."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "report.html"
MARKER = "__REVIEW_JSON__"
KINDS = ("issue", "smell", "refactor")
PREFIX = {"issue": "B", "smell": "S", "refactor": "R"}
ART = ("config", "layers", "chip", "queue", "blocks", "check", "warning")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def strings(obj, keys, label):
    for key in keys.split():
        require(nonempty(obj.get(key)), f"{label}.{key} must be a non-empty string")


def items(obj, key, label, minimum=0):
    values = obj.get(key, [])
    require(
        isinstance(values, list)
        and len(values) >= minimum
        and all(map(nonempty, values)),
        f"{label}.{key} needs a list of at least {minimum} non-empty strings",
    )


def choice(obj, key, choices, label):
    require(obj.get(key) in choices, f"{label}.{key} must be one of {choices}")


def validate_files(data):
    files = data.get("files")
    require(isinstance(files, list), "review.files must be an array")
    paths = set()
    for i, row in enumerate(files):
        label = f"files[{i}]"
        require(isinstance(row, dict), f"{label} must be an object")
        strings(row, "path status change why", label)
        choice(row, "basis", ("stated", "inferred", "unknown"), label)
        if "added" in row or "removed" in row:
            for key in ("added", "removed"):
                require(
                    type(row.get(key)) is int and row[key] >= 0,
                    f"{label}.{key} must be a nonnegative line count",
                )
        path = row["path"]
        require(path not in paths, f"Duplicate file: {path}")
        paths.add(path)
    count = data.get("file_count")
    if count is not None:
        require(type(count) is int and count >= len(files), "Invalid file_count")
    if count != len(files):
        require(data.get("gaps"), "Explain incomplete file coverage in gaps")


def validate_diagram(diagram, files):
    require(isinstance(diagram, dict), "diagram must be an object")
    choice(diagram, "type", ("flow", "parts", "compare"), "diagram")
    steps = diagram.get("items")
    require(
        isinstance(steps, list) and 2 <= len(steps) <= 4,
        "diagram.items needs two to four illustrated steps",
    )
    if diagram["type"] == "compare":
        require(len(steps) == 2, "A comparison needs exactly two items")
    for i, step in enumerate(steps):
        label = f"diagram.items[{i}]"
        require(isinstance(step, dict), f"{label} must be an object")
        choice(step, "art", ART, label)
        strings(step, "label", label)
        if "note" in step:
            strings(step, "note", label)
        if "file" in step:
            require(
                any(f["path"] == step["file"] for f in files),
                f"{label}.file must match a reviewed file",
            )


def validate_comparisons(charts, files):
    require(isinstance(charts, list) and charts, "comparisons needs at least one chart")
    paths = {f["path"] for f in files}
    for i, chart in enumerate(charts):
        name = f"comparisons[{i}]"
        require(isinstance(chart, dict), f"{name} must be an object")
        strings(chart, "title", name)
        if "note" in chart:
            strings(chart, "note", name)
        items(chart, "actors", name, 2)
        actors = chart["actors"]
        require(
            len(set(actors)) == len(actors) <= 4,
            f"{name}.actors must contain 2–4 distinct names",
        )
        for version in ("before", "after"):
            side = chart.get(version)
            key = f"{name}.{version}"
            require(isinstance(side, dict), f"{key} must be an object")
            strings(side, "caption", key)
            events = side.get("events")
            require(isinstance(events, list), f"{key}.events must be an array")
            for j, event in enumerate(events):
                label = f"{key}.events[{j}]"
                if event is None:
                    continue  # Align an insertion or deletion with the other side.
                require(isinstance(event, dict), f"{label} must be an object")
                strings(event, "label", label)
                choice(event, "kind", ("call", "data", "local"), label)
                choice(event, "from", actors, label)
                if event["kind"] == "local":
                    require(
                        event.get("to", event["from"]) == event["from"],
                        f"{label} local operations must stay with one actor",
                    )
                else:
                    choice(event, "to", actors, label)
                    require(
                        event["from"] != event["to"],
                        f"{label} use local for a self operation",
                    )
                if "changed" in event:
                    require(
                        type(event["changed"]) is bool,
                        f"{label}.changed must be boolean",
                    )
                if "file" in event:
                    strings(event, "file", label)
                    require(
                        event["file"] in paths,
                        f"{label}.file must match a reviewed file",
                    )
                if "source" in event:
                    strings(event, "source", label)
        require(
            any(chart["before"]["events"] + chart["after"]["events"]),
            f"{name} needs a trace on at least one side",
        )


def validate(data):
    require(isinstance(data, dict), "Expected a JSON object")
    strings(data, "repo title base head summary", "review")
    choice(data, "scope", ("overview", "full", "partial", "focused"), "review")
    items(data, "checks", "review", 1)
    items(data, "gaps", "review", int(data["scope"] in ("partial", "focused")))
    items(data, "focus", "review")
    if "assessment" in data:
        strings(data, "assessment", "review")
    if "flow" in data:
        items(data, "flow", "review", 2)
    if data["scope"] == "overview" or "files" in data or "file_count" in data:
        validate_files(data)
    if "diagram" in data:
        validate_diagram(data["diagram"], data.get("files", []))
    if "comparisons" in data:
        validate_comparisons(data["comparisons"], data.get("files", []))
    if data["scope"] == "overview":
        require(
            data.setdefault("findings", []) == [], "Use focus for overview questions"
        )
        return
    findings = data.get("findings")
    require(isinstance(findings, list), "review.findings must be an array")
    for i, f in enumerate(findings):
        label = f"findings[{i}]"
        require(isinstance(f, dict), f"{label} must be an object")
        choice(f, "kind", KINDS, label)
        choice(f, "origin", ("new", "amplified", "existing", "unknown"), label)
        strings(f, "title location evidence impact fix verify", label)
        if "snippet" in f:
            strings(f, "snippet", label)
        items(f, "related", label)
        if f["kind"] == "issue":
            choice(f, "severity", ("P0", "P1", "P2"), label)
        else:
            require("severity" not in f, f"{label}: only issues have severity")
        if f["kind"] == "refactor":
            choice(f, "timing", ("now", "later"), label)
            strings(f, "tradeoff", label)
        if "before" in f or "after" in f:
            for key in ("before", "after"):
                items(f, key, label, 1)


def prepare(data):
    validate(data)
    if data["scope"] == "overview":
        data["verdict"] = "overview"
        return data
    findings = data["findings"]
    for f in findings:
        f["blocking"] = (
            f["kind"] == "issue"
            and f["severity"] in ("P0", "P1")
            and f["origin"] in ("new", "amplified")
        )
    findings.sort(
        key=lambda f: (not f["blocking"], KINDS.index(f["kind"]), f.get("severity", ""))
    )
    counts = dict.fromkeys(KINDS, 0)
    for f in findings:
        kind = f["kind"]
        counts[kind] += 1
        f["id"] = PREFIX[kind] + str(counts[kind])
    data["blockers"] = sum(f["blocking"] for f in findings)
    if data["blockers"]:
        data["verdict"] = "fix"
    elif (
        data["scope"] != "full"
        or data.get("gaps")
        or any(
            f["origin"] == "unknown" and f.get("severity") in ("P0", "P1")
            for f in findings
        )
    ):
        data["verdict"] = "limited"
    else:
        data["verdict"] = "clear"
    return data


def build(data):
    template = TEMPLATE.read_text(encoding="utf-8")
    require(template.count(MARKER) == 1, "Invalid review template")
    payload = json.dumps(prepare(data), ensure_ascii=False, allow_nan=False)
    # Keep untrusted code, including a closing script tag, inside the data island.
    return template.replace(MARKER, payload.replace("<", r"\u003c"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 review JSON")
    parser.add_argument("-o", "--output", type=Path, help="New .html file")
    args = parser.parse_args()
    try:
        page = build(json.loads(args.input.read_text(encoding="utf-8-sig")))
        path = args.output
        if path is None:
            path = Path(tempfile.mkdtemp(prefix="pr-review-")) / "review.html"
        require(path.suffix.lower() == ".html", "Expected an .html output path")
        with path.open("x", encoding="utf-8", newline="\n") as output:
            output.write(page)
        print(path.resolve())
    except (OSError, ValueError) as exc:
        print(f"Review report error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
