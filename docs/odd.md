# ODD model description

This follows the ODD protocol (Overview, Design concepts, Details), a standard
format for describing agent-based models. It describes the **Week 1** model.
Unfinished parts are marked **TODO**.

## 1. Purpose and patterns

**Purpose.** To provide a simple, testable evacuation baseline for later work on
selective guidance. It is not meant to predict real behavior.

**Patterns.** The current model should show that:

- every occupant reaches an exit when one is reachable;
- an occupant's exposure never decreases;
- the same seed gives the same run.

**TODO:** choose patterns from the literature for judging the full model.

## 2. Entities, state variables, and scales

| Entity | Variable | Meaning |
| --- | --- | --- |
| Occupant | `node` | Current location |
| | `route`, `route_index` | Planned path and position along it |
| | `exposure` | Cumulative exposure (unitless) |
| | `evacuation_step` | Step at which they reached an exit, or `None` |
| Building node | `kind` | `room`, `hall`, or `exit` |
| Building edge | `weight` | Abstract distance |
| Hazard | `hazard_node` | Fixed location |

**Space.** An undirected weighted graph with 10 nodes and two exits.

**Time.** Discrete steps. A step has no real-world duration.

**TODO:** decide whether steps and distances should have real-world units.

## 3. Process overview and scheduling

In each step:

1. Mesa increases the step counter by one.
2. Each occupant still inside, in creation order:
   1. gains the exposure rate of their current node;
   2. moves one edge along their route;
   3. records the step number if they have reached an exit.
3. The model records the number evacuated and total exposure.
4. The run stops if everyone is out or `max_steps` is reached.

Occupants do not affect one another, so their order does not change the result.

**TODO:** choose an update order once congestion makes order matter.

## 4. Design concepts

- **Basic principles:** shortest-path movement on a graph.
- **Emergence:** very little yet, because occupants do not interact.
- **Adaptation:** none. Routes are fixed at the start.
- **Objectives:** occupants minimize weighted distance to an exit.
- **Learning:** none.
- **Prediction:** none.
- **Sensing:** occupants know the whole building but not the hazard.
- **Interaction:** none. **TODO:** congestion.
- **Stochasticity:** starting positions only.
- **Collectives:** none.
- **Observation:** evacuation times, exposures, and the number evacuated per step.

**TODO:** revise sensing and adaptation when guidance and partial knowledge are added.

## 5. Initialization

- The building is always the same graph, defined in `environment.py`.
- Each occupant starts at a non-exit node chosen uniformly at random. Several can
  share a node.
- Exposure starts at zero.

| Setting | Default |
| --- | --- |
| Occupants | 20 |
| Hazard node | `lab` |
| Hazard radius | 10 |
| Maximum exposure rate | 1.0 per step |
| Seed | 42 |
| Maximum steps | 100 |

**TODO:** justify these values or vary them in a sensitivity analysis.

## 6. Input data

None. The model uses no external data.

## 7. Submodels

**Route choice.** Dijkstra's algorithm finds the exit with the smallest total edge
weight. Ties go to the alphabetically first exit.

**Movement.** One edge per step, whatever the edge weight.

**Exposure.** For a node at weighted distance *d* from the hazard, with radius *R*
and maximum rate *r*, exposure per step is

    r * max(0, 1 - d / R)

An occupant's cumulative exposure is the sum over the nodes where they spent a
step. The exit they leave through adds nothing.

**TODO:** hazard movement, alert delay, location error, congestion, partial
knowledge, and the guidance policies.
