using System;

namespace GamePublishingStrategy
{
    // Login streak. Decide whether to keep, advance or reset. Reopening on the same day must not advance it twice.
    public abstract class LoginStreakStrategy<TDecision>
    {
        public abstract TDecision PlanStreak(string playerId, DateTimeOffset nowUtc, string priorDayId, string currentDayId, int priorCount);
    }
}
