# Capital markets note: matching compute commitments to demand

**Decision:** Under the hypothetical terms in this model, favor a capacity contract initially, with a negotiated minimum commitment and expansion options. Consider ownership or leasing only when demand is sufficiently contracted and the all-in economics justify more fixed obligations.

## Why

The base case uses 256 GPUs and 70% utilization. Debt-financed ownership requires $2.30M of upfront equity and roughly $173k of monthly debt service. It produces 1.50x modeled debt service coverage, but coverage is effectively 1.00x at 50% utilization and falls to 0.63x at 35%.

A fixed equipment lease removes the upfront hardware purchase in the example but does not remove demand risk: it has the highest cash break-even utilization (58.4%) and loses roughly $100k per month at 35% utilization.

The capacity contract's 50% minimum creates a take-or-pay exposure, but its variable payment structure and assumed price leave it with positive recurring cash at 35% utilization. Its $3.06M base-case NPV is contingent on securing these explicit terms; equivalent service at a higher rate, a bigger minimum, or with collateral could change the recommendation.

At full utilization, leased capacity has an illustrative NPV of $5.23M, owned capacity $4.75M and the capacity contract $4.37M. The additional utilization margin makes fixed cost structures more attractive as demand becomes predictable.

## What to diligence before committing capital

1. **Demand:** contracted volumes versus on-demand forecasts, customer concentration, renewal and cancellation rights, and the ability to pass through costs.
2. **Supply:** hardware generation, availability guarantees, delivery schedule, replacement rights, effective throughput and network costs. Compare like-for-like capacity.
3. **Credit:** equipment security and title, amortization schedule, liquidity reserve, guarantees, covenants, residual value assumptions and remedies.
4. **Contract:** minimum spend, ramp provisions, pricing resets, capacity substitution, termination payments, transferability and expansion/contraction rights.
5. **Downside:** simultaneous price compression and weaker utilization, funding shortfalls, refinancing risk and slower ramp. Build a liquidity stress case before approving a purchase.

## Next step

Seek comparable executable term sheets from equipment financiers, lessors and capacity providers, then rerun the model using those terms and a customer-level demand forecast. The model is a screening mechanism, not a substitute for negotiating or underwriting an actual transaction.

All assumptions are synthetic. This note is not an analysis of fal or any other company's confidential economics.
