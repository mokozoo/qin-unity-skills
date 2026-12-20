using System;

namespace GamePublishingStrategy
{
    // Core action reward. Require a valid completion for this player. The game decides the reward and owns deduplication.
    public abstract class GameplayRewardStrategy<TDecision>
    {
        public abstract TDecision PlanActionReward(string playerId, DateTimeOffset nowUtc, string actionId, string completionId);
    }
}
