using System;

namespace GamePublishingStrategy
{
    // Ad cadence. Apply first exposure and cooldown rules at an allowed gameplay moment. Do not initialize or show the ad here.
    public abstract class AdFrequencyStrategy<TDecision>
    {
        public abstract TDecision CanPresent(string playerId, DateTimeOffset nowUtc, string placementId, string sceneMoment, DateTimeOffset? lastShownUtc, int sessionImpressions);
    }
}
