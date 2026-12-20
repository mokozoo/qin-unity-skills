using System;

namespace GamePublishingStrategy
{
    // Daily gift. Decide the period in game time. Reject a second claim for the same player and period.
    public abstract class DailyRewardStrategy<TDecision>
    {
        public abstract TDecision PlanClaim(string playerId, DateTimeOffset nowUtc, string dayId, string lastClaimedDayId, string scheduleId);
    }
}
