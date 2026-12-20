using System;

namespace GamePublishingStrategy
{
    // Time-limited event. Define boundary instants and overlapping bonuses. Reject claims after the close.
    public abstract class LimitedEventStrategy<TDecision>
    {
        public abstract TDecision EvaluateWindow(string playerId, DateTimeOffset nowUtc, string eventId, DateTimeOffset opensUtc, DateTimeOffset closesUtc);
    }
}
