using System;

namespace GamePublishingStrategy
{
    // Upgrades and progression. Read the current tier and trusted cost. The economy owner commits cost and unlock together.
    public abstract class ProgressionStrategy<TDecision>
    {
        public abstract TDecision PlanUpgrade(string playerId, DateTimeOffset nowUtc, string upgradeId, int currentTier, long availableBalance);
    }
}
