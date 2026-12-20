using System;

namespace GamePublishingStrategy
{
    // Reward delivery. Use an independently verified impression. The reward owner commits once per event even across restarts.
    public abstract class RewardedAdGrantStrategy<TDecision>
    {
        public abstract TDecision PlanGrant(string playerId, DateTimeOffset nowUtc, string verifiedImpressionId, string placementId);
    }
}
