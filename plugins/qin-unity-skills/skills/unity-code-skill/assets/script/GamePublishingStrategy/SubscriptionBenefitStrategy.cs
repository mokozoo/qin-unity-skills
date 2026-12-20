using System;

namespace GamePublishingStrategy
{
    // Subscription benefits. Use the verified period and access window. Renewals must not repeat the previous period’s grant.
    public abstract class SubscriptionBenefitStrategy<TDecision>
    {
        public abstract TDecision PlanBenefit(string playerId, DateTimeOffset nowUtc, string productId, string verifiedPeriodId, DateTimeOffset accessUntilUtc);
    }
}
