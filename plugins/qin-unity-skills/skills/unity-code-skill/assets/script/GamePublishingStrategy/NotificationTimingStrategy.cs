using System;

namespace GamePublishingStrategy
{
    // Reminder timing. Select relevance, quiet hours, locale and expiry. The notification adapter alone schedules or cancels.
    public abstract class NotificationTimingStrategy<TDecision>
    {
        public abstract TDecision PlanReminder(string playerId, DateTimeOffset nowUtc, string milestoneId, DateTimeOffset readyUtc, DateTimeOffset? lastReminderUtc);
    }
}
