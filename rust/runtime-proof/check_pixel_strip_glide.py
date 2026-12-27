from pathlib import Path
import json
import subprocess
import sys
import tempfile

from pixels import page, visible
from replay import prepare

STRIP = '''state selected = "r0"
component Tab(name, active) {
    ZStack(alignment: .topLeading) {
        Rect().fill("#003399").frame(width: 36, height: 36).opacity(active ? 1 : 0).animation(duration: 0.2, curve: "easeOut")
        Rect().fill("#33cc66").frame(width: 6, height: 6)
    }.frame(width: 36, height: 36).id("tab." + name)
}
on pick(id) { selected = id }
ScrollView(.horizontal, reveal: "tab." + selected, justify: .center) {
    List(.horizontal, spacing: 0) {
        for row in range(40) key row { Tab(name: "r" + row, active: selected == "r" + row) }.rowHeight(36)
    }.frame(height: 36)
}.frame(width: 360, height: 36).background("#ffffff")
'''


def check(swift, native):
    failures = {}
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        for index, row_id in enumerate(["r6", "r15", "r39"]):
            source = root / f"{row_id}.loom"
            source.write_text(STRIP)
            pick = lambda name: {"handle": {"name": "pick", "args": [name]}}
            waits = [{"advance": time} for time in (16, 34, 100, 300)]
            actions = [{"advance": 300}, pick(row_id), *waits, pick("r0"), *waits]
            size = dict(width=360, height=36, actions=actions)
            scenarios = {"rtl": {"direction": "rtl", "actions": actions}}
            source.with_suffix(".mock.json").write_text(json.dumps(dict(size, scenarios=scenarios)))
            bundle = root / f"bundles/{index}"
            subprocess.run([swift, "prepare", source, bundle], check=True)
            row = dict(page=str(source), recorded=True, bundle=str(bundle))
            folder = root / f"projection/{index}"
            folder.mkdir(parents=True)
            prepare(swift, row, folder, root / "telegram/profile")
            result = page(row, swift, native, 60, root)
            if result["status"] != "equal" or not visible(result):
                failures[row_id] = result
    if failures:
        raise ValueError(failures)


if __name__ == "__main__":
    check(*(Path(argument).resolve() for argument in sys.argv[1:]))
