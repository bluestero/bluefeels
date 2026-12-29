"""fk install / uninstall for bluefeels' vscode-keys and zed-keys parts (a marked block at the top of
the editor's keymap), run for real but in a scratch copy of unikit and a scratch HOME."""
import json
import os
import re
import shutil
import subprocess

from fixture import REPO

START = "// >>> work toolkit >>>"
FILES = {"vscode-keys": ("~/.config/Code/User/keybindings.json", '{ "key": "ctrl+backspace", "command": "mine" }'),
         "zed-keys": ("~/.config/zed/keymap.json", '{ "context": "Terminal", "bindings": { "ctrl-w": "mine" } }')}


def setup(sb):
    sb.fake("code", "exit 0")
    sb.fake("zed", "exit 0")
    dst = sb.root + "/repo"
    shutil.copytree(REPO, dst, ignore=shutil.ignore_patterns(".git", "layers.lock", "layers", "tests", "tasks"))
    shutil.copytree(REPO + "/layers/bluefeels", dst + "/layers/bluefeels", ignore=shutil.ignore_patterns(".git", "tests"))
    return dst


def run(sb, repo, script, *args):
    p = subprocess.run([f"{repo}/{script}", "--kit=fk", "--yes", *args], env=sb.env, cwd=sb.home,
                       capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    return p.returncode, p.stdout + p.stderr


def parse(text):
    """The keymap as the editors read it: // comments and trailing commas allowed."""
    text = re.sub(r"^\s*//.*$|(?<=[\s,{\[])//.*$", "", text, flags=re.M)
    return json.loads(re.sub(r",(\s*[\]}])", r"\1", text))


def test_no_file_makes_it_and_uninstall_removes_it(sb):
    repo = setup(sb)
    for part, (path, _) in FILES.items():
        code, out = run(sb, repo, "install.sh", part)
        assert code == 0 and START in (sb.read(path) or ""), out
        assert "\\u0017" in sb.read(path) and len(parse(sb.read(path))) > 5
        run(sb, repo, "uninstall.sh", part)
        assert sb.read(path) is None, sb.read(path)


def test_their_entries_stay_last_and_come_back(sb):
    repo = setup(sb)
    for part, (path, mine) in FILES.items():
        before = f"// my keys [not the list]\n[\n  {mine}\n]\n"
        sb.write(path, before)
        code, out = run(sb, repo, "install.sh", part)
        assert code == 0, out
        keys = parse(sb.read(path))
        assert keys[-1] == json.loads(mine) and len(keys) > 5
        once = sb.read(path)
        run(sb, repo, "install.sh", part)
        assert sb.read(path) == once, "a second install changed it"
        run(sb, repo, "uninstall.sh", part)
        assert sb.read(path) == before, sb.read(path)


def test_an_old_block_is_replaced(sb):
    repo = setup(sb)
    path, mine = FILES["zed-keys"]
    sb.write(path, f"[\n{START}\n  {{ \"old\": 1 }},\n// <<< work toolkit <<<\n  {mine}\n]\n")
    run(sb, repo, "install.sh", "zed-keys")
    text = sb.read(path)
    assert '"old"' not in text and text.count(START) == 1 and parse(text)[-1] == json.loads(mine)


def test_not_a_list_is_left_alone(sb):
    repo = setup(sb)
    path, _ = FILES["vscode-keys"]
    sb.write(path, '{ "a": 1 }\n')
    _, out = run(sb, repo, "install.sh", "vscode-keys")
    assert sb.read(path) == '{ "a": 1 }\n' and "unchanged" in out, out


def test_no_editor_no_keys(sb):
    """Zed gone but its config folder still there: nothing to install; a block left behind goes."""
    repo = setup(sb)
    path, mine = FILES["zed-keys"]
    sb.write(path, f"[\n  {mine}\n]\n")
    run(sb, repo, "install.sh", "zed-keys")
    with_block = sb.read(path)
    assert START in with_block
    zed = {"zed", "zeditor"}
    for d in sb.env["PATH"].split(":"):
        if d.startswith(sb.root):
            for z in zed & set(os.listdir(d) if os.path.isdir(d) else []):
                os.remove(os.path.join(d, z))
    sb.env["PATH"] = ":".join(d for d in sb.env["PATH"].split(":")
                              if not any(os.access(os.path.join(d, z), os.X_OK) for z in zed))
    _, out = run(sb, repo, "uninstall.sh", "zed-keys")
    assert START not in sb.read(path), out
    before = sb.read(path)
    _, out = run(sb, repo, "install.sh", "zed-keys")
    assert sb.read(path) == before and "isn't installed" in out, out
