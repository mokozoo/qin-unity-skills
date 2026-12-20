using System;

namespace GamePublishingStrategy
{
    // Premium content. Separate free content from paid access. A pending transaction cannot authorize an unlock.
    public abstract class ContentUnlockStrategy<TDecision>
    {
        public abstract TDecision CanAccess(string playerId, DateTimeOffset nowUtc, string contentId, bool includedInTrial, bool? ownsProduct);
    }
}
