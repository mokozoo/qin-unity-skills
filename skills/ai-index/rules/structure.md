# Structure and ownership

Follow the [repository scope](../../../AGENTS.md#qin-unity-skills) when extending the pack. Keep reusable game behavior and tests here. Leave company policies, business rules and integration requirements with their separate owners.

Keep each public Skill's instructions and references in its own package from the [catalog](../../../README.md). Unity Code owns the C# checker and the portable Singleton and local save sources in its assets folder. The [test map](../../../.agents/skills/testing-skill/SKILL.md) covers their package and native behavior. Project routing lives in this index. The receiving game owns its authored assets, concrete implementation and runtime tests.

Unity Assets and Unity Code share the [existing-game architecture workflow](../../../unity-code-skill/references/unity-cli.md#existing-game-architecture) for verified layouts and feature walkthroughs. Keep [folder defaults](../../../unity-assets-skill/references/project-folders.md#choose-project-folders) in Unity Assets and project-specific exceptions and checks in the game. The [game code structure rules](../../../unity-code-skill/references/unity-game-code-structure-design.md#ownership) apply to proposed code and examples as well as implementation.

[Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) owns the four optimization implementations, native inputs and tests. Keep local Skill names, Python forwarding entries and scoped lookup in this pack. Maintain optimization logic at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/`. The [local library](../../../unity-performance-skill/assets/CaseLibrary/index.html) ships with this pack. Private game reviews keep separate inputs and destinations.
