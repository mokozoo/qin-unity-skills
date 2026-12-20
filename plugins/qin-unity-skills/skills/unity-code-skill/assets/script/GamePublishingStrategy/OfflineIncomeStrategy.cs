using System;

namespace GamePublishingStrategy
{
    // Offline earnings. Check time direction, elapsed cap and the earning rate at departure. Consume the checkpoint once.
    public abstract class OfflineIncomeStrategy<TDecision>
    {
        public abstract TDecision PlanIncome(string playerId, DateTimeOffset nowUtc, DateTimeOffset departedUtc, string checkpointId, string productionRevision);
    }
}
