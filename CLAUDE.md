# bluefeels: a unikit layer, notes for Claude

This repo is a **layer** for unikit (the `uk` / `tk` / `fk` shell toolkit): the look, in `fk`. unikit
clones it into `<unikit>/layers/bluefeels/` and finds everything in it by its place. The full
contract is unikit's `docs/LAYERS.md`, and unikit's `CLAUDE.md` has the UI rules every command follows.

## What goes where

- `bin/k-*`: the kitty commands (`k-bg`, `k-theme`, `k-config`, `k-icon`) and `k-rofi`, which
  gives rofi kitty's colours. `shell/k-*.sh` is each one's shell side (completion, hooks).
- `shell/init.sh`: sourced by every bash and zsh; `common.sh` holds the aliases both share,
  `inputrc` the keys. `bash/`, `zsh/`, `starship/`, `yazi/` are those programs' own configs.
- `rofi/`: the launcher. `rofi/bin/k-launch` opens it (Alt+Space); `k-apps`, `k-power` are tabs.
  `k-devices` is one Python script behind four symlinks (`k-speaker`, `k-mic`, `k-wifi`,
  `k-bluetooth`): it picks its tab from the name it runs as, so edit `k-devices`.
- `kitty/`: `kitty.conf` and the GNOME install scripts; `kitty-icons/`, `backgrounds/`, `themes/`
  are what `k-icon`, `k-bg`, `k-theme` pick from.
- `gnome/<extension>/`: settings for each GNOME extension; the `*@bluefeels` ones are our own.
  `fk/dash2dock` tests our Dash2Dock patch on its newest release.
- `components.sh`: the installer parts, in sections (Kitty, Shell & apps, Desktop, then the look:
  kitty's background, theme and icons, the dock, extensions). The presets `fk configs` switches
  are its `config_<id>` functions. Every part is listed in full in `docs/parts.md`: change that
  page with the part.
- `tools`, `kit` (`fk`), `README.md` (its first paragraph is the `uk layers` about card).
- `tests/cases/<name>.py`: run by unikit's runner, `<unikit>/tests/run.sh <name>`.

## Rules

- Use unikit's helpers and UI (`lib/ui.sh`); never redefine unikit's functions or another
  layer's; prefix your own with the layer's name.
- Every install asks first, does nothing when already done, and its uninstall puts back what
  was there. `--dry-run` changes nothing.
- This repo is public: no company names, account ids or personal paths.
- Before pushing: `uk layer check .`
