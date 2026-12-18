# Cache ownership

At each new task start, [review outstanding Unity receipts](../../../unity-code-skill/references/unity-cli.md#close-a-unity-task-and-recover-interrupted-runs) before Workflow's current-project checkpoint. Run the checkpoint again at finish, then refresh Management's ignored `current.json` snapshot. Temporary plans, test fixtures, and candidate package copies use a registered `Cache/temp-*` run from the first write. After verified delivery, release the run and confirm removal. Preserve active consumers and exact recorded recovery inputs. Source and maintained tests stay versioned outside Cache.

The installed group owns the [Qin Game Enhancement checkout](../../../unity-effects-skill/SKILL.md#enhance-gameplay-feedback) at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-game-enhancement-skill/`. Preserve it during updates. The launcher reads the root Skill and two lighting guides from this Git checkout. The receiving game owns private frames.

The installed group owns the persistent Git checkout `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/` and its isolated reader environment. Exclude both from pack replacement, task cleanup and package contents. Only the selected game owns private review output.
