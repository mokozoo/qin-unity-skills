# Game publishing strategy

Read [the decision table](../../../unity-code-skill/references/game-publishing-strategy.md#pick-one-policy) and open the matching [abstract class](../../../unity-code-skill/assets/script/GamePublishingStrategy). Use one class per feature. The receiving game implements the result type, rules, amounts, presentation and persistence. Choose an explicit pending or unknown state when the service has not confirmed the answer.

| Request | Indexed method targets |
| --- | --- |
| Retention or a new game day | `daily-reward`, `login-streak`, `offline-income` |
| Operations or a limited promotion | `limited-event`, `timed-offer` |
| Advertising and rewards | `ad-frequency`, `rewarded-ad-grant`, `remove-ads` |
| Access or recurring grants | `content-unlock`, `subscription-benefit` |
| Reminders or the game economy | `notification-timing`, `progression`, `gameplay-reward` |

For “give a daily gift on resume”, use [SO application events](unity-code.md#application-events) to observe foreground entry, wait for the correct player, choose the game day using a trusted clock, then call `DailyRewardStrategy.PlanClaim`. Persist the reward and its unique claim together in the game. Repeat opens, multiple devices and clock changes must never multiply a single grant.

For “sell remove ads”, start in the receiving game's payment service. Query verified ownership, map it to placements in `RemoveAdsStrategy.ShouldSuppress`, then let the ad service update visible placements. Keep purchase, verification, ad display and OS notification operations in the receiving services. Strategy methods only decide.
