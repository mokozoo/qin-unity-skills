# Qin Unity Skill pack

## Automatic updates in Codex

Run the installed [updater](../scripts/skill_pack_update.py) with `use` when a Qin Unity Skill is selected for work. The fifteen Skills share one check per installation and local calendar day. Starting Codex, resuming a chat or using a different pack never triggers this check. Idle days require no catch-up. There is no timer.

Concurrent windows share the date claimed before network access. A failed or interrupted attempt waits until the next day the pack is used. Continue with local files on failure. On `updated`, reopen the selected Skill. A fresh session may be needed for a new Skill list.

Skip `use` for read-only, offline or no-update work. Set `QIN_SKILLS_OFFLINE=1` for local-only commands. The `path` and `route` probes stay offline.

### Grouped installation

The current [Qin installer](https://raw.githubusercontent.com/qinbatista/qin-codex-skills/master/management-skill/scripts/install_skill_pack.py) saves the installer and baseline in the group's preserved `Cache/skill-updates/`. Installation counts for that day. To migrate an older copy, preserve any local edits and run `update qin-unity-skills` once.

The first eligible use compares installed files with `qinbatista/qin-unity-skills` on `master`. A match requires no download of the archive. Changed files install only over the verified baseline, even when the version is unchanged. The installer verifies the download, checks local files under its lock and preserves the group's `Cache/`.

Resolve `<updater>` to `~/.agents/skills/qin-unity-skills/unity-code-skill/scripts/skill_pack_update.py`. Run `python3 -IB "<updater>" status` to inspect the date and result without checking for updates. Use `py -3` on Windows. To remove a previous grouped `SessionStart` registration, run `python3 -IB "<updater>" disable`. Legacy hook commands exit without checking or recording a date. First-use checks remain active.

### Native plugin

Use Python 3 and `codex` on PATH. For the upstream release use `codex plugin marketplace add qinbatista/qin-unity-skills --ref master`, then `codex plugin add qin-unity-skills@qin-unity-skills`. To migrate an older Git marketplace installation, run `codex plugin marketplace upgrade qin-unity-skills` and repeat the plugin add command once. Confirm the installed version with `codex plugin list --marketplace qin-unity-skills`.

The installed plugin uses its own Codex data directory for the daily record. First use checks only the configured Qin Unity marketplace. A local marketplace follows its local files without pulling the developer's checkout. Codex owns plugin replacement. Use one installation method per computer.

### Companion repositories

Game Enhancement, Optimization and Artstation each have an independent [daily check](../scripts/companion_update.py) on first use. A clone counts as the first check. Launchers and direct Skill use share `Cache/skill-updates/daily.sqlite3` within that checkout. A changed remote tip can advance a clean `main` by fast-forward. The [Unity CLI](unity-cli.md#standalone-cli) has its own policy.
