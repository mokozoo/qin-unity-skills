using System;

namespace GamePublishingStrategy
{
    // Timed offer. Decide eligibility and exposure limits. A suggestion must never open a payment sheet.
    public abstract class TimedOfferStrategy<TDecision>
    {
        public abstract TDecision SelectOffer(string playerId, DateTimeOffset nowUtc, string offerId, string trigger, DateTimeOffset? lastShownUtc);
    }
}
