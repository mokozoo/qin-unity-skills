# Game publishing strategy

## Choose the owner

When a request combines a service and game design, split it at the decision. The service owns ad presentation and callbacks, product checkout, restore, verified ownership or notification scheduling. The game owns eligibility, the offer, the benefit, scheduling intent and how often to prompt. Background checkpoints belong to [SO data](so-data-controller.md#configure-application-events). Use the receiving project's own SDK and service instructions.

For example, a remove-ads product uses the store's non-consumable checkout. The purchase service reports ownership. The game's RemoveAdsStrategy chooses which placements to suppress, and the ad adapter destroys an active banner when requested. Adding a new store product does not create a new SDK service.

## Pick one policy

Each file below is an abstract method contract. No defaults, automatic triggers, balances, time limits or implementations ship here. Copy only relevant contracts. Derive a concrete class per game and feature, for example `MyGameDailyReward : DailyRewardStrategy<DailyClaimDecision>`. The game supplies the result type, such as a decision containing eligibility, a reason and a claim key. For a predicate use `bool` if all states can be expressed. Use the game’s explicit unknown or pending state for unresolved ownership.

| Decision | Class and method | First check |
|---|---|---|
| Daily gift | [DailyRewardStrategy.PlanClaim](../assets/script/GamePublishingStrategy/DailyRewardStrategy.cs) | Decide the period in game time. Reject a second claim for the same player and period. |
| Login streak | [LoginStreakStrategy.PlanStreak](../assets/script/GamePublishingStrategy/LoginStreakStrategy.cs) | Decide whether to keep, advance or reset. Reopening on the same day must not advance it twice. |
| Offline earnings | [OfflineIncomeStrategy.PlanIncome](../assets/script/GamePublishingStrategy/OfflineIncomeStrategy.cs) | Check time direction, elapsed cap and the earning rate at departure. Consume the checkpoint once. |
| Time-limited event | [LimitedEventStrategy.EvaluateWindow](../assets/script/GamePublishingStrategy/LimitedEventStrategy.cs) | Define boundary instants and overlapping bonuses. Reject claims after the close. |
| Timed offer | [TimedOfferStrategy.SelectOffer](../assets/script/GamePublishingStrategy/TimedOfferStrategy.cs) | Decide eligibility and exposure limits. A suggestion must never open a payment sheet. |
| Ad cadence | [AdFrequencyStrategy.CanPresent](../assets/script/GamePublishingStrategy/AdFrequencyStrategy.cs) | Apply first exposure and cooldown rules at an allowed gameplay moment. Do not initialize or show the ad here. |
| Reward delivery | [RewardedAdGrantStrategy.PlanGrant](../assets/script/GamePublishingStrategy/RewardedAdGrantStrategy.cs) | Use an independently verified impression. The reward owner commits once per event even across restarts. |
| Ad removal | [RemoveAdsStrategy.ShouldSuppress](../assets/script/GamePublishingStrategy/RemoveAdsStrategy.cs) | Map a verified product to suppressed formats. Keep unknown ownership distinct and decide opt-in availability separately. |
| Premium content | [ContentUnlockStrategy.CanAccess](../assets/script/GamePublishingStrategy/ContentUnlockStrategy.cs) | Separate free content from paid access. A pending transaction cannot authorize an unlock. |
| Subscription benefits | [SubscriptionBenefitStrategy.PlanBenefit](../assets/script/GamePublishingStrategy/SubscriptionBenefitStrategy.cs) | Use the verified period and access window. Renewals must not repeat the previous period’s grant. |
| Reminder timing | [NotificationTimingStrategy.PlanReminder](../assets/script/GamePublishingStrategy/NotificationTimingStrategy.cs) | Select relevance, quiet hours, locale and expiry. The notification adapter alone schedules or cancels. |
| Upgrades and progression | [ProgressionStrategy.PlanUpgrade](../assets/script/GamePublishingStrategy/ProgressionStrategy.cs) | Read the current tier and trusted cost. The economy owner commits cost and unlock together. |
| Core action reward | [GameplayRewardStrategy.PlanActionReward](../assets/script/GamePublishingStrategy/GameplayRewardStrategy.cs) | Require a valid completion for this player. The game decides the reward and owns deduplication. |

## Wire the game

1. Trace the existing game action, save owner, account binding and service callback. Reuse the game's existing strategy when present. Keep SDKs, UI, network requests and storage out of the decision method.
2. Identify the current player, trusted UTC clock, reset timezone, configuration version and source of every entitlement. Capture one coherent input set. Reject stale callbacks after account or session changes.
3. Return a proposal. The game applies the decision and routes the operation to the existing service or authoritative economy. For grants, commit the claim key and state change atomically. Present the acknowledged result. Update the receiving game's AI index with its concrete class, caller and data owner.
4. For future acceptance, trace one ordinary decision and one denied or repeated request. A second login for the same day should read the original claim. A cancelled subscription can retain access until verified expiry. Check a player switch and a delayed callback. Do not infer eligibility from a successful network call.
