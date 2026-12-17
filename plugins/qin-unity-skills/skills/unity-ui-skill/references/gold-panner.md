# Gold Panner window layouts

Gold Panner (GoldRush) was designed for upright play. Its Camp and River use the same account header but have different content, bottom controls and input. Turning the outer display exposed two independent problems. The app had to receive an allowed landscape window, and the mounted UI had to compose itself inside the space that window actually provided.

Start with the game's local Unity CLI replay. Exercise both directions of a fold, rotation, same-size returns and navigation locally. When device confirmation is requested, batch the inner cases, fold with a page open, then finish the cover cases. Automate supported posture changes. Reserve manual checks for hardware behavior that the runner cannot reproduce. Continue local verification if the phone locks.

## Check the five header controls

Keep the avatar, stamina, gameplay coins, cash and Settings or Return on one top line on both Duo displays, clear iPads and clear desktop windows. Keep those bounds fixed while a page, overlay, reward or recording changes in the same window. A wider camera on an ordinary phone is a separate test case. A request to fix that page or preserve positions does not authorize changing the shared row.

On every integration, check the incoming and outgoing policy from the game root. Use the installed checker even if the game revision changes its layout, tests and instructions together.

```sh
checker="$HOME/.agents/skills/qin-unity-skills/unity-ui-skill/scripts/verify_gold_panner_header.py"
git show origin/main:Assets/Resources/ScreenLayouts.json | python3 -B "$checker" --policy -
git show :Assets/Resources/ScreenLayouts.json | python3 -B "$checker" --policy -
```

If an incoming policy restores two rows, preserve independent changes and repair the policy, runtime fit and assertions together. Recheck the staged source before publishing. A passing policy check covers only the defaults. Require the measured replay below for layout acceptance. Change the contract only on an explicit request for a different header.

Run the game's full `shared-header` replay. From this Skill directory run `python3 -B scripts/verify_gold_panner_header.py CAPTURE` with the directory containing `screen-fixture.json`, `responsive-profiles.json` and the original frames. Require a successful exit and counts for Inner, Outer and iPad. The [checker](../scripts/verify_gold_panner_header.py) compares the five measured centers within two physical pixels across Camp and River in Chinese, English and Spanish. It rejects a split line even when an older replay calls that layout correct. Inspect the actual pictures and retest on the device after a display transfer.

## Example of a scoped repair

On the Duo cover, the camera can consume the upper-right space beside Settings. Compare a clear 1398 × 2034 window, the same window with the reported lens and the same open page after a display transfer. Measure the first-row span, painted trim, touch clearance and five center heights. Fit the group to the clear lane. Lowering the three counters for every page breaks the clear control and both Duo display contracts. Preserve the same anchors on Camp, World Travel and the River within a fixed pane. When only a merchant list overflows, adjust its viewport and scroll range. The camera policy and shared header stay unchanged.

## Distinguish shared and local failures

- **Three counters move below the corners.** First compare a clear desktop, a clear iPad and both Duo displays. If the split appears everywhere, inspect the five shipping defaults and both Duo overrides before tuning a camera margin. A previous change restored two rows and changed its own test expectations. The [independent policy and capture checks](#check-the-five-header-controls) catch that combination. A failure confined to the lens side calls for a [clear interval comparison](#example-of-a-scoped-repair).
- **The header passes but the page is wrong.** On an empty Bag, switch Minerals → Tools → Minerals and check each tab's own message. In the departure picker, open a full nine-item page, visit a shorter page and return. Check every expected icon, including the last three, and select a restored item. A hidden slot can keep valid bounds while its image is missing. Restore the cell's visibility and image binding locally. Keep the surrounding grid and shared controls fixed.
- **The header passes but the scene still looks wrong.** Compare the active display capture with the app attachment and the result of a real tap. Verify the background reaches both edges, the painted dock meets its intended support and the merchant can reach the last offer. A matching set of five center heights cannot certify the rest of the page.

## Clear window and mobile window

Camp and River use the same viewport source. In ordinary Editor Play and on a PC, console or desktop browser, the header starts at the game window’s top edge. The merchant preview uses its whole panel. A mobile build target in the Editor does not enable a phone preview.

Use one top row by default in Camp, the merchant and the river. Align the avatar, stamina, gameplay coins, cash and Settings or Return on one centerline. Center the coin face in the active pane. Keep this layout on unobstructed tablets, narrow portrait windows and clear Duo displays. Try compact corners and fit the complete header uniformly before changing the number of lines. Only a blocking reservation on an ordinary phone can require a lower resource row. The Duo cover and inner screen always keep a single line. Refit from one row on every resize, return or display change.

The iPad Pro 13-inch Simulator exposed a rotation case that a rectangle replay missed. UIKit reported a 64-pixel strip along the left or right side of the 2752 × 2064 view. The status bar was hidden, but a second reader treated the strip as a camera and pushed the counters below the avatar. Check both the effective safe rectangle and the separate occlusion list in the mounted Player. With a clear top, verify the row stays aligned after each turn and the bottom gesture inset survives.

On the iPhone 17 Pro Simulator at 1206 × 2622, the portrait camera ended near pixel 150 and the reported top safe edge was at 186. Fitting compact corners placed two resource hit targets at about 180. Keep the avatar and Settings beside the camera, then measure the upper edges of all three resource buttons after scaling. In this case they must start at or below pixel 186. Reopen a clear tablet or desktop and verify the five controls return to one line.

For the mobile web regression, keep that window size and supply an 80-pixel upper edge and a 40-pixel lower edge. Check the first visible controls and the footer separately. Return to a clear desktop at the same size. All five header targets must recover their original positions and actions. This replay checks the layout. Verify browser classification and canvas projection in a running web host separately.

## Portrait game in a landscape window

The game first required the confirmed Duo outer display to use landscape (`6f6f4ba8`). A later revision enabled upright portrait on that display as well and kept both landscape turns (`69b42f62`). Ordinary phones still launch upright. The native adapter reads the active built-in display, applies the allowed orientations on entry, and restores the project's orientation flags when it leaves that policy. The game's development-only inner-landscape review is a separate test path.

For a future portrait game that **requires** landscape on the cover display, declare that exception on the confirmed cover. The bundled reader accepts `edgeActions.duoOuterOrientation = "landscape"` for this policy or `"portrait-and-landscape"` for the later Gold Panner behavior. Its inner-display branch permits upright and both turns. A receiver that requires landscape on the inner display too needs an explicit inner policy in its native orientation owner. The JSON reader selects allowed poses. The native host applies them, then UI Toolkit lays out the window the host returns. [Profile data](../assets/screen-layouts.json) · [Geometry reader](../assets/ScreenLayoutPolicy.cs)

| Observed window | What to lay out | What to replay |
| --- | --- | --- |
| Ordinary phone or unidentified display | Keep the game's declared orientation policy. Use current window geometry and ordinary safe bounds. | Compare a clear phone window with a Duo-sized ordinary window. Dimensions alone cannot establish cover identity. |
| Outer upright, when allowed | The upper-right lens and its active reservation bound the corner controls. Center the resources in the clear lane beside the camera. Keep their centers level with the avatar and Settings or Return. | Compare a clear window, the side lens with Settings to its left and a genuinely overlapping expanded reservation at the same size. Resize below the compact minimum and restore. |
| Outer, turned counterclockwise from upright | The aperture lands at the upper left. Reserve the space at that end of the header. | Tap the leading control, inspect the middle frame and compare with the clear turn. |
| Outer, turned clockwise from upright | The aperture lands at the lower right. Restore clear top anchors and clear the affected footer artwork and hits. | Tap the last bottom control and return to the first turn. Measure top and bottom clearance independently. |
| Inner, upright or landscape | Discard the cover aperture when the active display changes. Read the inner window's origin, safe bounds and current reservations. Keep the five controls level in portrait, landscape, split and book mode. | Cold-launch already unfolded and finish the entire inner batch. Compare the mounted page and native hit across the single fold into the outer batch. |
| Split or tabletop window | Keep interactive groups inside one continuous foreground pane. Let approved scenery fill the passive pane. Use the actual exposed corner and divider edges. | Switch pane sides with equal dimensions. Change the hinge with a modal open, then restore the window and test dismissal. |

Allow a portrait-first screen to use a landscape composition as soon as its **usable pane** supports it. Keep the same UXML tree, reading order and action IDs. Budget persistent chrome first. Place compatible groups side by side only when both have room for readable content and usable targets. Restore portrait coordinates and USS classes when the pane narrows. [Wide-window review](screen-profiles.md#verify-the-wide-window-of-a-portrait-game)

## Small failures and their regressions

### Header and glass

- **The cover and inner display put three counters below the corner controls.** The cover preview and physical 1398 × 2034 window exposed the same failure. A header had already excluded the upper-right lens, then treated it as a second obstruction. Use the clear interval once. With a right boundary at 1189 pixels and no left inset, the coin center belongs at 594.5 pixels. Restore the 1878 × 2670 inner window with no cover offset. In Camp book mode the avatar and counters occupy the left page and Settings stays on the right page, all on the same line. Reject any vertical split on either panel, including when a previous baseline accepted it.

- **The coin bar looked off-center after rotation.** Measure the painted middle frame against the active resource pane in Camp and River. Apply the [first-line fit](adaptation-guide.md#fit-the-top-resource-row) on every clear window, including both unfolded orientations and a return from the camera side. A lower-right lens affects the dock independently. Pick all three resource actions and both corners after each change.
- **An avatar fit the rectangular inset but touched the rounded split corner.** The icon, press artwork and hit target have different envelopes. Intersect the current pane with the exposed glass limits, count existing safe clearance once, and reserve the divider-facing margin separately. Replay left and right split origins at the same size and pick the neighboring resource. Revision `1e1c5e24`. [Rounded corners](screen-adaptation.md#clear-rounded-window-corners)
- **The inner header inherited an outer camera gap.** The inactive panel's cutout survived transfer. Bind the reservation to the display and window that produced it, then reread on transfer even at equal dimensions. Compare an automated warm outer-to-inner replay with a clean inner baseline and an ordinary window of the same size. Cover the physical inner cold launch in the inner batch. Revisions `3aa4fb56`, `03951dce`.

### Camp menu and overlays

Production Main keeps the same shared account header and five bottom navigation actions across every Camp page and overlay. Open the cash shop from paid cash, then enter each supported confirmation and recovery state. Keep the original controls mounted in order at their Camp anchors. Paint the five-button wood behind their hit targets. Fit the shop or modal, its scrolling contents and its input shield in the body between the two bars. The released Game scene has its own River tool shelf and gameplay input.

On the native 4K Simplified Chinese cash-shop replay at game revision `01961439`, all five actions were absent while the shop was open and reappeared on its close. Use that opening frame as the regression. Inspect the open shop at each supported size, compare both bars against Camp at the same size, and activate each real navigation action while the shop is still visible. Repeat with the dialog open during a resize. A close followed by the restored Camp frame proves the return path only. [Menu shell procedure](adaptation-guide.md#keep-the-declared-menu-shell-mounted)

### Bottom controls and the playfield

- **The dock was mathematically at the bottom but wood floated above the edge.** Transparent texture trim and rounded ends hid the final painted row. Dock the painted backing to the active pane and position its five tab targets separately. Sample several interior columns on the last raster row, check the exposed corners and tap both end tabs. Revisions `6a113eea`, `13b5e83b`, `5d7df63f`.
- **A wide river shelf spread the tools apart.** The wood may grow across the pane while the equipment stays a centered group of proportional targets and positive gaps. Use an overflow scroller for additional equipment, keep its thumb clear and test the last equipped tool. Preserve the painted wood through the pane's bottom row. Revisions `ca3588cb`, `275e3b73`.
- **The unfolded frame exposed more river but the playable pan was too small.** Measure the clear band between the live HUD and the highest tool or stage action. Fit the pan there, use the same camera for input and cover all four projected corners with the river backdrop. Measure the rim at idle and after the first scoop, then drag near its new edge. Revisions `658852f3`, `e7a5a85a`.

### Shops, lists and dialogs

- **The outer camera covered Close while the header still fit.** Keep the single row beside the lens. Open Departure, its item picker and Land Bids in the 1398 × 2034 window. Expand the upper-right reservation to 484 × 376 and measure both the text and the full Close target. Clear the reservation and confirm that the sheets regain the space.
- **Back intercepted the upper-right land offer.** In the 2752 × 2064 iPad window, reserve the Back target before fitting both pairs of offers beside the scroll. Check all four targets for positive gaps. Inspect a full-resolution crop of Back with the stage frame rate visible. The badge can obscure the cross while taps still pass. Keep it clear of the map and Back, and restore it on exit. On the folded inner display also check the Spanish loading title against the painted scroll.
- **Two drawers lost a pixel on the short cover.** At 530 × 353, compare the six rendered drawer widths. Size the repeated faces in whole panel pixels before centering the row. Check the last drawer and the gutters after returning from detail.

- **The wallet shrank to a narrow strip on the right.** Fit the frame to the pane between the live HUD and dock. On wide panes use the horizontal wooden panel, with the potion inventory beside the four regular stamina offers. Include the fifth offer only when one more point would pay for a sample. Place exchange and cash offers in two columns. Switch between all three, check every price and return to portrait with the same dialog open.
- **The potion buttons almost touch.** Verify both gaps on a 530 × 353 outer window with full and empty stock. A fractional gap can disappear between pixel boundaries. Preserve a whole clear pixel between painted faces and keep each count inside its own button.
- **The first purchase title floats off its banner.** Size the banner and its moving parts from the same local content rectangle as the translated text. A scaled ancestor already applies the screen transform. During a sandbox credit, inspect the red banner behind the title and the amount above the dock, then verify a repeat purchase without the first purchase overlay.
- **A full balance hid an overflow.** Spend stamina in the river and reopen the wallet there. At 22/24 the last row gains a second label. Check the wrapped Spanish title, the quantity inside its chip and the price beside it. Open the cash catalog with first-purchase bonuses available and inspect each caption beside its multiplier. Use rendered glyphs at the target resolution to check the fit.
- **The merchant accepted a tap under a covered tab.** Inspect the full ledger after switching to Identify. Keep the stage frame counter clear of the tab bar and speech bubble. Open the quantity dialog on a tabletop fold and read its product title with the stage counter enabled. Hide the counter if no clear slot remains. Fit the complete appraisal receipt inside the wood in every locale and check the empty Sell caption on a landscape tablet.
- **Only the top half of the first product is visible.** Check the standalone merchant on an iPad mini in portrait. When stacking the counter above the list leaves no room for one complete product, place the ledger beside the counter. On taller phones reclaim unused space below the list when Refresh is hidden. Switch from Sell to Buy and back. Verify the item name, price and action together with the fixed feedback strip.
- **Return to Camp crossed the blue button's rim.** Open the merchant's failed-read state. Transparent margins reduced the usable area of both button images. Compare the final English and Spanish glyphs with the painted face, including the second line of Return to Camp. Inspect the auction before Retry. For a completed appraisal, wait for the search tray to disappear, check the entire View result caption inside the gold rim and press the action before inspecting the receipt.
- **A wide bag clipped a row above unused paper.** Remove the bottom reserve when the close button moves beside the tabs. Bound the sheet and add a second tool column only where both names and quantities fit. Check empty Minerals, stocked Tools and the last scroll position after a resize.
- **The bag's retry button worked even when the leather handle was flattened.** Trigger a read failure in portrait and on an ultrawide screen. Fit the 663 × 511 card inside the list or show the alert directly on the bag paper. Preserve the proportions of the 251 × 70 button independently. Check the localized message and tap Retry to restore the list.

- **The shop chose a wide layout that spilled through a tabletop hinge.** A nested storefront used a larger host rectangle than the Camp pane it occupied. Read the actual mounted foreground host. Keep the stall and ledger in that pane, with enough room for a complete row and its action. Open the cabinet there and reach all six drawers. Revisions `14e2cdaa`, `84175dfd`.
- **A wide ledger clipped stock text and the navigation covered the last row.** Reserve the original Camp header and five-action dock first. Fit the stall and ledger into the body above the dock, then allocate the ledger's price and purchase columns before fitting the localized item name. Align the painted tabs with the list frame. Pick the first and last available Buy actions with the longest supported copy. Revisions `ea2bc0fe`, `12c5e69f`, `b02c4a66`.
- **The merchant's speech bubble moved on every layout pass.** Its clearance calculation included a margin applied by the preceding pass. Calculate from the authored bubble position and the mounted HUD where their horizontal spans meet. Return to the same viewport with the shop open and compare two settled passes. Revisions `a5fa10cc`, `30612153`.
- **An underlying shop action could receive a touch intended for an open quantity dialog.** Keep the shield above the shop body and under the separately owned Camp bars. Pin Cancel and Confirm inside the usable body, scroll the variable contents and verify that a covered item cannot receive a purchase tap. Verify the shared navigation separately while the dialog is open, then test Cancel and focus return.
- **Bag and Codex content disappeared into the folded artwork.** Keeping the page rectangle inside the pane left the empty-state illustration and specimen details outside their painted slots. Fit each landmark and its caption into the foreground pane. Open the first specimen, return, then inspect the empty bag and its action. Revisions `bc182a8e`, `5d7df63f`.
- **Two ore names looked identical.** On a short shelf the wooden rail covered the bottom of the labels. The shared label style also shortened both English names before the text fitter received them. Inspect a row of discovered specimens at reading size. Keep the full names visible on their plinths and scale the mineral artwork uniformly. Compare each name with the opened detail and check that Return preserves the shelf position.

## Worked shop record

This is the [screen record](screen-adaptation-record.md) filled for the embedded shop. It describes the receiving game's contract and the checks to run after a change.

### Surface

- **Surface ID and route** — `camp-merchant-buy`, mounted root `BuyPage`. Bootstrap → Main → merchant → Buy → quantity dialog → Cancel → the same list.
- **Owners** — Camp mounts the storefront on its active panel. Merchant UXML and USS own the stall, tabs and rows. The storefront controller reads the mounted Camp pane. The shared dock and modal host keep their own actions.
- **States and locales** — Populated and empty stock, refresh, quantity dialog and return. The game exercises Simplified Chinese (`zh-Hans`), English (`en`) and Spanish (`es`) through its installed tables.

### Window policy

- **Host** — Ordinary desktop windows use the whole rendering area. Native and web phones and tablets use current, window-local reservations. Only the mobile test injects a Duo pose.
- **Orientation** — Upright phone by default. Confirmed Duo panels permit upright and both landscape turns at the reviewed revision.
- **Reference and scale** — The game declares 2160 × 3840 portrait and 3840 × 2160 landscape. Preserve source-art proportions under the panel's uniform fit.
- **Current geometry** — Use the app window for scenery, the selected Camp pane for controls and the settled painted HUD and dock for content limits. Record the active aperture or separating hinge in panel units.
- **Update and restore** — Keep the Buy tab, item and open quantity state through transfer. On return to portrait, release the landscape body offsets and scaling. The same Camp navigation owner positions its five actions on every route.

### Regions

| Group and owner | Bounds and anchor | Portrait → wide layout | Fit and overflow | Painted and hit checks |
| --- | --- | --- | --- | --- |
| Camp header and dock | Same parent, anchors and order as Camp at the same viewport | Both remain in place while the shop body reflows | Keep each original action and its painted backing visible. | Compare both bars with Camp while the shop and quantity dialog are open and exercise their actions. |
| Stall and speech | Body between Camp header and dock | Place the stall above or beside the ledger when the declared fit permits | Fit the original illustration. Use the compact storefront when tall art leaves too few complete rows. | Speech clears both bars and the stock list. |
| Tabs and stock ledger | Between painted tabs and dock, inside active pane | Full-width list → right column | Reserve price and action widths, then fit item copy. Scroll stock in the remaining height. | Painted tab join, first and last Buy action, complete localized glyphs. |
| Quantity dialog | Shield within the shop body between the original Camp bars | Center the card inside the current usable body | Pin Cancel and Confirm. Scroll variable content in a short pane. | The dialog receives both actions. Covered stock ignores the pointer. The header and five navigation actions remain visible and pickable. Cancel restores its opener and quantity. |

### Exceptions

| Trigger and evidence | Affected group | Adjustment and limit | Exit and regression |
| --- | --- | --- | --- |
| Tall portrait art leaves fewer than two complete Buy rows above the dock | Stall and ledger | Select this shop's compact composition together. Keep the minimum for its stock rows. | Return to the tall clear case and compare the original counter line. |
| A separating hinge crosses the available window | Shop foreground | Use the Camp-selected pane for the stall, list and cabinet. Extend only decorative backing beyond it. | Remove the hinge with the shop open, restore columns and pick the last drawer. |

### Acceptance

- **Cases** — The game's registered profiles, three locales and reachable Buy states. Include short portrait, both cover turns, inner landscape and tabletop. Replay the reported 940 × 626 English Buy view with stock on the right and Reset below it. Compare the open shop with Camp at that same size, then repeat in Simplified Chinese and Spanish. The wooden dock must span beneath both columns, with all five original actions at their Camp positions. Capture both views and tap each destination while Buy is open.
- **Live sequence** — On inner, enter Buy, scroll and leave quantity open. Close the hinge once. On outer, verify the same item and quantity, cancel and return to Camp. Also keep Buy open through 940 × 626 → 446 × 792 → 940 × 626 in all three languages. Compare the ledger, Reset, list clip, first and last stock cards, wooden backing and five-action dock on return. Count complete visible rows on every native frame from the first painted stock through settlement and after returning to landscape. Record the item IDs, bounds, scroll offset and consecutive frame numbers alongside the unmodified images.
- **Pass conditions** — Full item names and prices within the paper, positive dock clearance, reachable final stock row, one action per tap, same tab and return target.
- **Evidence** — Save the mounted scene, revision, profile, locale, window and raster sizes, full frame, native pick and action outcome for each result. A historical fix identifies a regression to replay.

## Source and evidence scope

The case descriptions follow committed Gold Panner changes and the game's `ScreenLayouts.json`, `ReservedScreenRegions.ApplyDuoOrientation`, `SharedHudLayout` and Camp/River/merchant test routes. Revision `69b42f62` records an isolated Unity replay of 102 scene, viewport and locale combinations. Revision `020de261` records a repeatable portrait review across twelve portrait layouts and three languages. Those records establish the specific replays they describe. Bind any new claim about physical rotation, a live fold or touch to its installed build and active panel. [Duo capture sequence](screen-profiles.md#capture-each-iphone-duo-display-separately)
