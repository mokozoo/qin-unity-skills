# Structure and ownership

Follow the [repository scope](../../../AGENTS.md#qin-unity-skills) when extending the pack. Keep reusable game behavior and tests here. Leave company policies, business rules and integration requirements with their separate owners.

Keep each public Skill's instructions and references in its own package from the [catalog](../../../README.md). Unity Code owns the C# checker and the portable Singleton and local save sources in its assets folder. The [test map](../../../.agents/skills/testing-skill/SKILL.md) covers their package and native behavior. Project routing lives in this index. The receiving game owns its authored assets, concrete implementation and runtime tests.

Unity Assets and Unity Code share the [existing-game architecture workflow](../../../unity-code-skill/references/unity-cli.md#existing-game-architecture) for verified layouts and feature walkthroughs. Keep [folder defaults](../../../unity-assets-skill/references/project-folders.md#choose-project-folders) in Unity Assets and project-specific exceptions and checks in the game. The [game code structure rules](../../../unity-code-skill/references/unity-game-code-structure-design.md#ownership) apply to proposed code and examples as well as implementation.
