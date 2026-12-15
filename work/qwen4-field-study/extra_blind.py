"""Reuse blinded transcriptions for identical questions and visible replies."""
import argparse
import field
import short_content


class ShortPaths:
    def __init__(self, source):
        self.source = source

    def __getattr__(self, name):
        return getattr(field, name)

    def read(self, path):
        if path == field.OUT / "native-head-results.json":
            return field.read(field.OUT / self.source)
        return field.read(path)


def short(stage):
    if stage not in ("native","thinking"):
        raise ValueError(stage)
    source = "native-head-results.json" if stage == "native" else "thinking-results.json"
    short_content.f = ShortPaths(source)
    short_content.prepare(stage)
    root = field.HERE / "short"
    known = {}
    for other in ("main","native","thinking"):
        if other == stage or not (root / other / "transcribed.json").is_file():
            continue
        packets = field.read(root / other / "packet.json")
        for key, value in field.read(root / other / "transcribed.json").items():
            known[field.canonical(packets[key])] = value
    folder = root / stage
    packets = field.read(folder / "packet.json")
    values = field.read(folder / "reviews.json") if (folder / "reviews.json").is_file() else {}
    for key, item in packets.items():
        if field.canonical(item) in known:
            values[key] = known[field.canonical(item)]
    unknown = {k:v for k,v in packets.items() if k not in values}
    field.put(folder / "pending.json",unknown)
    print("New short transcripts to read",len(unknown),flush=True)
    if not unknown:
        field.put(folder / "transcribed.json",values)
        short_content.finish(stage)


def prose():
    main = field.HERE / "panel"; native = field.HERE / "native-blind/panel"
    previous = field.read(main / "teacher-decisions.json")
    known = {(p["request"],p["response"]):previous[p["id"]] for p in field.read(main / "teacher-blind.json")}
    items = field.read(native / "teacher-blind.json")
    values = field.read(native / "reviews.json") if (native / "reviews.json").is_file() else {}
    for item in items:
        if (item["request"],item["response"]) in known:
            values[item["id"]] = known[item["request"],item["response"]]
    pending = [p for p in items if p["id"] not in values]
    field.put(native / "pending.json",pending)
    print("New blind prose adjudications",len(pending),flush=True)
    if not pending:
        field.put(native / "teacher-decisions.json",values)
        import head_panel
        head_panel.setup()
        head_panel.panel.reconcile()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("native","thinking","prose"))
    step = parser.parse_args().stage
    if step == "prose":
        prose()
    else:
        short(step)
