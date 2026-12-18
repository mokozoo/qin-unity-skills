# Qin Unity Skill pack

## Automatic updates in Codex

Every grouped Skill calls the [updater](../scripts/skill_pack_update.py) with `use` before work. The first use each local calendar day compares the installed files with the published package on `master`. A match requires no archive. Changed files install only over the verified baseline. Reopen the selected Skill on `updated`. Installation counts for that date. Other calls, including any optional session checks, share the same record.

Game Enhancement, Optimization and Artstation each have an independent [daily check](../scripts/companion_update.py). A clone counts as the first check. The launcher and direct Skill use share `Cache/skill-updates/daily.sqlite3` within that checkout. Only a different remote tip triggers a fetch. Advance a clean `main` by fast-forward only. A failed attempt or protected working tree leaves local content available until a new day.

For read-only, offline or no-update work skip `use` and set `QIN_SKILLS_OFFLINE=1` for companion commands. The `path` and `route` probes perform no updates.

### Optional session checks

The [session hook](../scripts/skill_pack_update.py) runs in the background on local Codex `SessionStart` events for `startup` and `resume`. Review it in **Settings → Hooks** or CLI `/hooks`. [Codex hook trust](https://learn.chatgpt.com/docs/hooks#review-and-trust-hooks) requires user review before the first run and may require another review after a hook changes. Leave trust decisions to the user.

A first-use check and an optional grouped session check claim the same local date before network access. Concurrent windows share that record.

Reopen changed instructions after an update. A fresh session may be needed for a new Skill list. A failed or interrupted attempt waits until another day.

### Optional grouped session setup

Use the current [Qin installer](https://raw.githubusercontent.com/qinbatista/qin-codex-skills/master/management-skill/scripts/install_skill_pack.py) and a clean grouped installation. For older packs run its `update qin-unity-skills` action once first. Resolve `<updater>` to `~/.agents/skills/qin-unity-skills/unity-code-skill/scripts/skill_pack_update.py`. Use `py -3` on Windows.

```sh
python3 -IB "<updater>" enable --installer ./install_skill_pack.py
python3 -IB "<updater>" status
```

Setup adds one command to `$CODEX_HOME/hooks.json` (default `~/.codex/hooks.json`) and saves the selected installer and last check under the group's `Cache/skill-updates/`. With the current Qin Codex group installed, omit `--installer` to use its copy. Setup makes no network request. Check `status` after a session starts. It reports the last local date and result. A persistent `started` can mean the session ended during the check.

The hook compares the published files on `qinbatista/qin-unity-skills` branch `master` with the installed files, including changes that keep the same version. It downloads an archive only for differences and checks every packaged file against the release before invoking the installer's replacement and rollback logic. The group's `Cache/`, including the independent Artstation checkout, stays in place. If local edits prevent replacement, save them outside the pack and restore a clean installation before enabling again.

Use `python3 -IB "<updater>" disable` before uninstalling. It removes only this registration. Uninstalling the pack by itself leaves the command inert.

### Native plugin

The [plugin hook](https://developers.openai.com/plugins/build/plugins#hooks) needs Python 3 and `codex` on PATH. For the upstream release use `codex plugin marketplace add qinbatista/qin-unity-skills --ref master`, then `codex plugin add qin-unity-skills@qin-unity-skills`. Confirm the source with `codex plugin marketplace list --json`. The hook refreshes only the configured Qin Unity Git marketplace. A local marketplace follows its local files without pulling the developer's checkout.

Codex installs changed files through `codex plugin add` and owns the plugin cache. Check `codex plugin list --marketplace qin-unity-skills` and the hook status in Codex. Disable the hook in Codex to stop checks. Use one installation method per computer.
