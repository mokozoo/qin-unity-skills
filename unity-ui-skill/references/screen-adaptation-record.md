# Screen adaptation record

Copy this record into the receiving game's UI documentation for one mounted surface. Use the game's existing profile, locale and evidence IDs. Replace each bracketed field with its value and unit or a link to its owner.

## Surface

- **Surface ID and route** — [production scene → opener → mounted UXML root → return target]
- **Owners** — [UIDocument or PanelRenderer, PanelSettings, UXML, USS, geometry controller, input owner]
- **Persistent shell** — [owning scene, shared header and navigation nodes, action order and anchors, pages and modal states that inherit them, body shield bounds, separately owned gameplay HUD if applicable]
- **States and locales** — [state IDs that change layout or input, installed locale IDs, font/fallback owner]

## Report and scope

- **Reported case** — [requested Skill, page or control, actual model and OS if known, app or browser, active display and posture, orientation, state, locale, build and original frame]
- **Reproduction** — [steps, observed vs expected result, first incorrect measurement and owner, pixels or panel units, real or replayed inputs]
- **General trigger** — [condition shared by affected phones, same-size clear control, another matching window, nearest passing and failing bounds, restore condition]
- **Change boundary** — [smallest affected group, unchanged anchors and sibling pages, reason and consumers if shared code must change]
- **Decision** — [chosen arrangement, alternative and measured reason, preserved hierarchy, readability and target limits]

## Window policy

- **Host** — [mobile or non-mobile, observed runtime and browser signals, normal view or explicit geometry replay, source of active reservations and clear top baseline]
- **Orientation** — [ordinary launch policy, supported rotations, display-specific override and exit condition]
- **Reference and scale** — [portrait and landscape reference sizes, logical-to-pixel mapping, effective PanelSettings scale owner]
- **Current geometry** — [window, display ID, orientation, pane, safe rectangle, cutouts, separating hinge, source and coordinate units]
- **Update and restore** — [which geometry or display changes trigger layout, state kept through transfer, overrides cleared on return]

## Regions

Add a row for each independent visual or input group. Name the actual VisualElement or world-space interaction. Include a row for full-bleed artwork if it has different bounds from its controls.

| Group and owner | Bounds and anchor | Portrait → wide layout | Fit and overflow | Painted and hit checks |
| --- | --- | --- | --- | --- |
| [element, host] | [viewport / pane / safe content / parent slot, anchor, offsets with units] | [placement, order, trigger to reflow, restoration] | [art fit, minimum type/target/gutter with units, max width, scroll or compact fallback] | [visible edges, glyphs, neighboring group, native pick and expected action] |

## Exceptions

| Trigger and evidence | Affected group | Adjustment and limit | Exit and regression |
| --- | --- | --- | --- |
| [measured conflict, approved orientation or confirmed obstruction] | [group ID] | [smallest change that meets its floors and preserves the action] | [when it clears, which authored values return, paired control case] |

Use “None observed” when the base layout meets the declared limits in every supported case.

## Acceptance

- **Cases** — [host × profile × state × installed locale IDs, smallest pane, breakpoint neighbors, expanded data and overflow]
- **Live sequence** — [clear entry → same-size obstruction and restoration when applicable → rotate/fold/resize with the page open → interact → restore → return]
- **Pass conditions** — [measurable painted gaps, readable glyph bounds, hit size, picked element, action result, retained state]
- **Evidence** — [build/source revision, runtime and input source, window and raster sizes, geometry units, frame/measurement/receipt IDs, result and missing cases]
- **Integration check** — [last accepted revision and invariant, incoming change and owner, known failure rejected, unchanged control passed, exact candidate and profile set verified, any cases needing replay]
- **Regression record** — [before, corrected and restored values for the failed control and an unaffected control, local Unity CLI case IDs, actual action results, separate device evidence and coverage gaps]
