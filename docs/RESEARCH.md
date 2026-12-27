# Research notes: Derivatives Pricing Lab

Compare closed-form, tree-based and simulation-based option valuations under consistent assumptions.

## Methodology
Under geometric Brownian motion with constant volatility and continuously compounded rates, European prices follow the Black–Scholes–Merton formula. The tree uses u=exp(sigma sqrt(dt)), d=1/u and risk-neutral p=(exp((r-q)dt)-d)/(u-d). Backward induction discounts expected values and optionally applies an early-exercise maximum. Monte Carlo uses paired standard-normal draws z and -z; the standard error is computed across independent pair averages. Implied volatility solves a monotone root inside strict no-arbitrage price bounds.

## Research evidence
- [Black and Scholes (1973), The Pricing of Options and Corporate Liabilities](https://doi.org/10.1086/260062): replication/no-arbitrage foundation under restrictive diffusion assumptions.
- [Cox, Ross and Rubinstein (1979), Option Pricing: A Simplified Approach](https://doi.org/10.1016/0304-405X(79)90015-1): discrete arbitrage model that supports early exercise.

## Interpretation and failure conditions
Tree convergence is not monotonic in every contract. Constant volatility does not explain volatility smiles, jumps or changing rates. Theta is per calendar year, vega/rho per one-unit move in volatility/rate; these are not per 1-percentage-point Greeks. The simulator assumes a terminal lognormal distribution, not stochastic-volatility calibration. Strictly positive expiry and volatility are required. A real quote must have timestamps and bid/ask bounds before implied-volatility use.

## Next experiment
Construct an option-chain snapshot with validated contracts, compare smile-aware models on held-out quotes, and report bid/ask-level errors without claiming executable arbitrage.
