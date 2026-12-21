"""Freeze the actual mpv graph before any builds or in-tree patches."""
from pathlib import Path
import hashlib, json, re, subprocess, tarfile, time
def run(*args):
    return subprocess.check_output(args,text=True).strip()
graph = run("ninja","-C","out","-t","graph","mpv")
pkgs = sorted(set(re.findall(r'packages/([\w.+-]+)-prefix/src/\1-stamp/\1-download"',graph)))
print("Download",pkgs,flush=True)
assert {"ffmpeg","mpv","libass","opus","x264"} <= set(pkgs)
cmd = ["ninja","-C","out","-j","6","-k","0",*[p+"-download" for p in pkgs]]
for attempt in range(3):
    if not subprocess.call(cmd): break
    time.sleep(5)
else:
    raise SystemExit("One or more source downloads failed")
lock = json.loads(Path("pluto/lock.json").read_text())
dest = Path("source")
dest.mkdir(exist_ok=True)
pins = {}
for name in pkgs:
    src = Path("src_packages",name)
    if not src.is_dir() or not any(src.iterdir()):
        print("No separate source",name)
        continue
    meta = {}
    if (src/".git").exists():
        meta["commit"] = run("git","-C",src,"rev-parse","HEAD")
        meta["origin"] = run("git","-C",src,"remote","get-url","origin")
        meta["submodules"] = run("git","-C",src,"submodule","status","--recursive")
        print(name, meta["commit"],flush=True)
        if any(line[0] in "+U" for line in meta["submodules"].splitlines()):
            raise ValueError("submodule mismatch: " + name)
        for field in ["origin", "commit"]:
            if meta[field] != lock[name][field]:
                raise ValueError("unexpected input: " + name)
    else:
        files = [p for p in src.iterdir() if p.is_file()]
        if len(files) != 1 or hashlib.file_digest(files[0].open("rb"),"sha256").hexdigest() != lock[name]["sha256"]:
            raise ValueError("unexpected tarball: " + name)
    pkg = dest / (name + ".tar.gz")
    with tarfile.open(pkg,"w:gz",compresslevel=3) as t:
        t.add(src,arcname=name,filter=lambda f: None if f.name.split("/")[-1]==".git" else f)
    meta["sha256"] = hashlib.file_digest(pkg.open("rb"),"sha256").hexdigest()
    pins[name] = meta
assert {"mpv","ffmpeg","x264","x265","libass","libiconv","opus-dnn"} <= set(pins)
assert set(pins) == set(lock), set(pins) ^ set(lock)
Path("inputs.json").write_text(json.dumps(pins,sort_keys=True,indent=2)+"\n")
(dest/"inputs.json").write_bytes(Path("inputs.json").read_bytes())
import shutil
shutil.copytree("pluto", dest/"pluto")
shutil.copyfile(".github/workflows/pluto.yml", dest/"workflow.yml")
rev = run("git","rev-parse","HEAD")
(dest/"BUILD.txt").write_text(
    "Windows x64. Build recipe and patches pinned at " + rev + "\n"
    "https://github.com/Suraj-az/Pluto-media/tree/" + rev + "\n"
    "https://github.com/Suraj-az/Pluto-media/archive/" + rev + ".zip\n"
    "See pluto/README.md. The tarballs capture inputs before applying the recipe patches.\n")
