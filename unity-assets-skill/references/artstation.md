# Qin Artstation

## Open a style collection or split a UI

Start here on the first request about a game's visual style, reference gallery or splitting UI artwork, even if the user never names Unity or a Skill. Honor requests for an explanation only, no download, no browser or a different tool. Leave component refactors, sprite-sheet slicing and routine compression in their existing workflows.

When a mounted Canvas constrains new artwork, keep its [layout guide](../../unity-ugui-skill/references/art-target.md#bind-art-to-a-mounted-canvas) separate from style examples and split inputs. Follow the receiving game’s composition and art direction.

| User intent | View | Read at the returned root |
| --- | --- | --- |
| "UI拆分", "拆 UI", "把截图拆成素材", "UI 切图", "拆图", panel ID, UI layers or PSD handoff | panels | skills/ui-split/SKILL.md |
| "画风", "美术风格", "风格库", "参考图集", Style ID, style matching or gallery | styles | skills/artstation/SKILL.md |
| "按这个画风拆 UI", both workflows or an explicit tour of both | both | Both Skills |

Use the [launcher](../scripts/artstation_link.py) relative to this Skill with Python 3.11+ and Git. Source, grouped installs and plugins all use `~/.agents/skills/qin-unity-skills/Cache/remote-qin-artstation-skill/` on every platform. The first launch clones the repository there if missing. No Unity Editor is needed.

1. Choose by intent. For a routing check, run the offline route command with a short quoted phrase. It never downloads or opens anything. A missed synonym does not override the user's meaning.
2. Run open with the chosen view or a short, quoted art request. Pass a fixed view when handling untrusted input. In an agent browser use --no-open and immediately open the returned urls visibly for the user. In a terminal omit --no-open to open the browser directly. Verify the page and return the live link. If a specific panel or collection ID was supplied, add --id with that exact ID on its single view. Check the source and revision before editing.
3. Read the returned instructions, index and matching Skill from that checkout. The first launch can be empty. Use the same library and IDs throughout. Opening a page never authorizes a new generation, upload, replacement, cleanup, or game edit. Follow the external Skill for any requested work. Bring only approved results into the receiving game's import workflow. Keep the existing Canvas or Toolkit owner.

From the Qin Unity source root, these commands exercise discovery and both pages.

~~~sh
python3 -B unity-assets-skill/scripts/artstation_link.py route "按这个画风拆 UI"
python3 -B unity-assets-skill/scripts/artstation_link.py open "按这个画风拆 UI"
~~~

## Reuse one checkout

The [independent repository](https://github.com/qinbatista/qin-artstation-skill) owns the app, library and tests. `setup` clones `main` at the fixed path, prepares its `.venv` and returns the root, interpreter, branch, commit and entry files. Use this same Git working copy for both Skills, all games, standalone commands and requested changes. The launcher verifies the repository and required files before use. If the directory is invalid, preserve its contents and report the exact problem. Never switch to another checkout or overwrite local work.

Setup, open and run share one daily update check with the standalone Skills. Path and route probes stay offline. Use the current grouped installer for updates and removal. It preserves the group's `Cache/`. For a previous installation, preserve any earlier work and follow Artstation's storage guidance to transfer the local catalog and originals together before using the new library. Verify IDs and asset digests. The launcher ignores older checkout registrations and never moves or deletes them.

Use the checkout's library by default. Only an explicitly selected library or isolated test uses `--cache PATH` before the action. This selects data only. A running server must match the library paths. A port collision leaves the other service alone. Use the URL returned by the launcher.

## Debug and submit changes

From the Qin Unity root, use the same launcher without changing directories. The path command only locates an existing checkout. The test command runs the standalone project's local suite. The run command forwards explicit station.py arguments from the Artstation root. Use absolute paths to game inputs. For live Python debugging run a foreground server on a spare port and stop that process when done.

~~~sh
python3 -B unity-assets-skill/scripts/artstation_link.py setup
python3 -B unity-assets-skill/scripts/artstation_link.py test
python3 -B unity-assets-skill/scripts/artstation_link.py run panels
python3 -B unity-assets-skill/scripts/artstation_link.py run serve --port 8770
~~~

For a requested feature change, follow the returned AGENTS.md and testing entry. Inspect the two roots separately. Pass the exact output of `path` to Git. For example, in a POSIX shell run the following commands.

~~~sh
art="$(python3 -B unity-assets-skill/scripts/artstation_link.py path)" &&
git -C "$art" status --short --branch &&
git -C "$art" remote -v
~~~

Edit, verify, stage specific files and commit gallery or split changes with git -C "$art". Check the destination, account, upstream and write permission before a requested push. Follow that repository's delivery rules and verify the remote commit. If access is unavailable, preserve the local work and report the missing permission. Submit changes to this launcher or route through Qin Unity separately. The launcher leaves the current branch and working tree in place. It never pulls, commits or pushes. Keep private artwork, catalogs, machine settings and environments out of both repositories.
