"""Apply the reviewed Git commits to the local CMake recipe before configuring."""
from pathlib import Path
import json
import re

for name, pin in json.loads(Path("pluto/lock.json").read_text()).items():
    recipe = Path("packages", name + ".cmake")
    text = recipe.read_text()
    if "commit" not in pin:
        assert "SHA256=" + pin["sha256"].upper() in text.upper(), name
        continue
    commit = pin["commit"]
    assert re.fullmatch("[a-f0-9]{40}", commit) and pin["origin"] in text, name
    text = re.sub(r"(?m)^ +GIT_(TAG|RESET|REMOTE_NAME) .*\n", "", text)
    text, count = re.subn(r"(?m)^( +GIT_REPOSITORY .*)$", r"\1" + "\n    GIT_TAG " + commit, text)
    assert count == 1, name
    recipe.write_text(text)
