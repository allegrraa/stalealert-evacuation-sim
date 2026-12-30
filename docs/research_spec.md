# Research specification

Status: initial draft. Items marked **TODO** are undecided.

## Research question

Can a theoretically derived reliability threshold determine when an emergency
guidance system should abstain from route-specific advice, and does this
selective-guidance policy reduce harmful simulated outcomes under congestion and
partial building knowledge?

## Motivation

A guidance system may know where a hazard *was*, not where it *is*. Reports can
arrive late, and locations can be wrong. Route advice based on them could lead
occupants toward the hazard or crowd them into one exit. Giving no route has a
cost too: occupants who do not know the building may choose poorly on their own.

The project treats abstaining as a real option and asks when it is the better one.

**TODO:** support this section with sources from the literature review.

## Hypotheses

These are proposals. None has been tested.

- **H1 (crossover):** As information gets older or less accurate, always-on
  guidance goes from better to worse than no route-specific guidance.
- **H2 (threshold):** A threshold derived before running the simulations is close
  to the crossover point observed in them.
- **H3 (selective benefit):** Across a mix of reliable and unreliable conditions,
  selective guidance gives lower mean exposure than both always-on guidance and
  no route-specific guidance.
- **H4 (context):** The crossover point shifts with congestion and with how well
  occupants know the building.

**TODO:** before running experiments, define "close" in H2, choose a primary
metric, and state what result would count against each hypothesis.

## Threshold derivation

**TODO:** this is the main theoretical task and has not been done.

One possible starting point is a two-outcome model. Let

- *p* be the probability that a recommended route is safe,
- *B* > 0 be the expected benefit of guidance when the route is safe,
- *C* > 0 be the expected harm of guidance when it is not,

with both measured relative to giving no route. Guidance then helps on average when

    p * B > (1 - p) * C,   which means   p > C / (B + C).

This is standard expected-value reasoning, not a contribution of this project. The
open questions are how *p* depends on delay and location error, and how congestion
and building knowledge change *B* and *C*.

## Policies to compare

None of these is implemented yet.

| Policy | Behavior |
| --- | --- |
| No route-specific guidance | Occupants are told to evacuate and choose their own route. |
| Always-on route guidance | The system always recommends a route, however unreliable its information is. |
| Reliability-threshold selective guidance | The system recommends a route only when estimated reliability is above the threshold. |
| Perfect-information oracle | The system knows the hazard's true current location. This is a reference point, not a realistic system. |

The Week 1 model has only a shortest-path rule in which occupants know the whole
building and ignore the hazard. It is a test baseline, not one of these policies.

## Planned independent variables

- Alert delay, in steps
- Hazard-location error
- Congestion level (number of occupants, edge capacity)
- Share of occupants who know the whole building
- Guidance policy
- Reliability threshold, for sensitivity analysis

**TODO:** choose values for each variable and the number of random seeds per condition.

## Outcome metrics

| Metric | Status |
| --- | --- |
| Evacuation time per occupant (mean, maximum) | Implemented |
| Cumulative exposure per occupant (total, mean, maximum) | Implemented |
| Number of occupants evacuated | Implemented |
| Share of occupants made worse off by guidance, compared with the same seed without it | Planned |
| How often the system abstains | Planned |
| Congestion (such as peak occupants per node) | Planned |

## Limitations

- **Not validated.** Nothing is calibrated to real evacuations, so results describe
  the model and not real people.
- **Simplified behavior.** Occupants do not panic, help each other, form groups,
  hesitate, or differ in mobility.
- **Simplified movement.** Every edge takes one step whatever its length.
- **Abstract exposure.** Exposure is a unitless score, not a measure of injury.
- **One building.** Findings from one small layout may not carry over to others.
- **Sensitivity to assumptions.** The threshold may depend on the chosen exposure
  function. Alternatives should be tested.

## Defensive-use scope

The project studies how to protect occupants.

- Buildings are fictional. No real floor plans will be used.
- The hazard is abstract. When it moves in later versions, it will follow simple
  rules that do not respond to occupants or seek to cause harm.
- The project will not model, optimize, or advise on attacker behavior.
- The output must not be used for real emergency planning.
