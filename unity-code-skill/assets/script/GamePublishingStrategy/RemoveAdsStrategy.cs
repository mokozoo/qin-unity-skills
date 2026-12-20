using System;

namespace GamePublishingStrategy
{
    // Ad removal. Map a verified product to suppressed formats. Keep unknown ownership distinct and decide opt-in availability separately.
    public abstract class RemoveAdsStrategy<TDecision>
    {
        public abstract TDecision ShouldSuppress(string playerId, DateTimeOffset nowUtc, string placementId, string format, bool? ownsProduct);
    }
}
