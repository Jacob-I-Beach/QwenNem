"""Apply the same anonymous, calibrated prose panel to the three native study arms."""
import argparse
import shutil
import field
import panel


class PanelPaths:
    HERE = field.HERE / "native-blind"
    OUT = field.OUT / "native-blind"

    def __getattr__(self, name):
        return getattr(field, name)

    def prepare_sets(self):
        return {"transfer": field.jobs("unseen")}


def setup():
    paths = PanelPaths()
    paths.OUT.mkdir(exist_ok=True)
    source = field.OUT / "semantic-panel-protocol.json"
    dest = paths.OUT / source.name
    if dest.exists():
        assert dest.read_bytes() == source.read_bytes()
    else:
        shutil.copyfile(source, dest)
    panel.f = paths
    panel.load_all = lambda: field.read(field.OUT / "native-head-results.json")["runs"]
    panel.prepare()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("prepare", "local", "reference", "reconcile"))
    stage = parser.parse_args().stage
    setup()
    if stage == "local":
        with field.local_engine("native-panel"):
            panel.judge("qwen")
    elif stage == "reference":
        panel.judge("4.1")
    elif stage == "reconcile":
        panel.reconcile()
