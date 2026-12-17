# Qin Unity Skill pack

## Automatic updates in Codex

The [session hook](../scripts/skill_pack_update.py) runs in the background on local Codex `SessionStart` events for `startup` and `resume`. Review it in **Settings → Hooks** or CLI `/hooks`. [Codex hook trust](https://learn.chatgpt.com/docs/hooks#review-and-trust-hooks) requires user review before the first run and may require another review after a hook changes. Leave trust decisions to the user.

The first qualifying session per installation and local calendar date records its attempt before contacting the source. Concurrent windows share that record. Opening the application without starting or resuming a session, leaving a chat open past midnight, compacting context and starting a subagent do not schedule checks. There is no timer or background service. [Unity CLI updates](unity-cli.md#standalone-cli) have a separate trigger and record.

On a change the hook installs the pack immediately. Already loaded instructions may remain in the current chat. Open a fresh chat for the new Skill list. An offline or interrupted check waits for the first eligible session on another day. A manual update remains available.

### Grouped installation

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
