"""The desktop shortcuts (rofi, flameshot, fk doctor's clash check): GNOME's own Alt+Space and Super+S go off with ours on, and come back
with the uninstall. gsettings is a fake that keeps its values in files: no real setting is changed."""
import os
import subprocess

from fixture import REPO
from worlds import FK_LAYER

WM, SHELL = "org.gnome.desktop.wm.keybindings", "org.gnome.shell.keybindings"
GSETTINGS = '''f="$TK_FIX/gs/$(printf '%s' "$2 $3" | tr '/ ' '%_')"; mkdir -p "$TK_FIX/gs"
case "$1" in get) [ -f "$f" ] && cat "$f" || exit 1 ;; set) printf '%s\\n' "$4" >"$f" ;; esac'''


def skip():
    if not os.path.exists(FK_LAYER):
        return f"no look layer in {FK_LAYER}"


def sh(sb, script):
    pre = (f'repo={REPO} mode=yes details=0 setup_phase=install; . "$repo/lib/setup.sh"; . "$repo/lib/components.sh"\n'
           'type rofi_clashes >/dev/null || exit 1\n')
    p = subprocess.run(["bash", "-c", pre + script], env=sb.env, cwd=sb.home, capture_output=True, text=True,
                       timeout=60, stdin=subprocess.DEVNULL)
    assert p.returncode == 0, p.stdout + p.stderr
    return p.stdout


def test_gnomes_own_keys_go_off_and_come_back(sb):
    sb.fake("gsettings", GSETTINGS)
    out = sh(sb, f'''
gsettings set {WM} activate-window-menu "['<Alt>space']"
gsettings set {SHELL} toggle-quick-settings "['<Super>s']"
gsettings set {SHELL} toggle-overview "['<Super>F1']"
rofi_clashes | wc -l
rofi_native_off
rofi_clashes | wc -l
gsettings get {WM} activate-window-menu; gsettings get {SHELL} toggle-overview
rofi_native_back
gsettings get {WM} activate-window-menu; gsettings get {SHELL} toggle-quick-settings''')
    assert out.split() == ["2", "0", "[]", "['<Super>F1']", "['<Alt>space']", "['<Super>s']"], out


def test_doctor_names_who_else_has_the_keys(sb):
    sb.fake("dconf", """printf "[rofi-devices]\\nbinding='<Super>s'\\nname='Rofi'\\n\\n[mine]\\nbinding='<Shift><Super>s'\\nname='Mine'\\n\\n[flameshot]\\nbinding='<Super><Shift>S'\\nname='Shot'\\n\\n[rofi-power]\\nbinding='<Super>x'\\n" """)
    sb.fake("gsettings", f"""[ "$2" = {SHELL} ] && echo "{SHELL} toggle-quick-settings ['<Super>s']"; exit 0""")
    out = sh(sb, "bluefeels_keys_doctor rofi-devices; bluefeels_keys_doctor flameshot; bluefeels_keys_doctor rofi-power")
    lines = out.splitlines()
    assert len(lines) == 3, out
    assert lines[0].startswith("! Super+s is also GNOME's toggle-quick-settings — "), out
    assert "also your shortcut 'Mine'" in lines[1] and lines[2].startswith("✓"), out


def test_flameshot_leaves_your_own_shortcut_alone(sb):
    sb.fake("flameshot", "exit 0")
    sb.fake("gsettings", GSETTINGS)
    sb.fake("dconf", """printf "[custom0]\\ncommand='flameshot gui'\\n" """)
    out = sh(sb, 'state_flameshot; echo "$STATE"; install_flameshot')
    assert out.startswith("installed") and "already set" in out, out
    assert not any(c.startswith("gsettings set") for c in sb.calls("gsettings")), sb.calls("gsettings")
    sb.fake("dconf", "exit 0")
    sh(sb, "install_flameshot")
    assert any("binding <Shift><Super>s" in c for c in sb.calls("gsettings")), sb.calls("gsettings")
