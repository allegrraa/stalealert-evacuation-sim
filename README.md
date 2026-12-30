# StaleAlert

**Selective Emergency Route Guidance Under Delayed and Uncertain Information**

StaleAlert is an independent research project. It asks:

> Can a theoretically derived reliability threshold determine when an emergency
> guidance system should abstain from route-specific advice, and does this
> selective-guidance policy reduce harmful simulated outcomes under congestion
> and partial building knowledge?

A route recommendation based on old or wrong information could send people toward
danger. This project will study when a system should give a route and when it
should hold back.

## Status

**Week 1 baseline.** The research question is not answered yet, and there are no
research results.

| Working now | Not implemented yet |
| --- | --- |
| Fictional 10-node building with two exits | Moving hazard |
| Occupants walking the shortest path to the nearest exit | Delayed alerts and hazard-location error |
| One fixed abstract hazard | Congestion and partial building knowledge |
| Evacuation time and cumulative exposure | The four guidance policies |

## Quick start

Requires Python 3.12 or later. Developed and tested on Python 3.14.

```bash
git clone https://github.com/allegrraa/stalealert-evacuation-sim.git
cd stalealert-evacuation-sim
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt    # exact tested versions
pip install --no-deps -e .         # this package, in editable mode

python experiments/run_week1.py    # run the example
python -m pytest                   # run the tests
```

## Example output

With 20 occupants and seed 42:

```text
Evacuated:             20 / 20
Mean evacuation time:  1.85 steps
Max evacuation time:   3 steps
Total exposure:        5.00
Mean exposure:         0.25
Max exposure:          0.70
```

![Map of the fictional building shaded by exposure rate, beside a line chart of occupants evacuated per step](results/week1_example.png)

This is one run with uncalibrated settings. It shows that the code works and is
not evidence for any hypothesis.

## How it works

In each step, every occupant still inside:

1. gains exposure based on their current node's distance from the hazard;
2. moves one edge along their route;
3. counts as evacuated if they have reached an exit.

Edge weights affect route choice and exposure, but not walking speed: every edge
takes one step. See the [ODD description](docs/odd.md) for the full model.

## Repository layout

```text
src/stalealert/   simulation package
tests/            automated checks
experiments/      runnable scripts
results/          example figure
docs/             research spec, ODD model description, learning log
literature/       reading notes
notebooks/        exploratory work
```

## Scope and limitations

- The building is fictional, and the hazard is an abstract source of exposure.
- The project is about occupant safety. It does not model or optimize attacker
  behavior.
- The model is not validated against real evacuations. It does not predict human
  behavior and must not be used for real emergency planning.

The [research specification](docs/research_spec.md) has the hypotheses, planned
experiments, and limitations.

## License

[MIT](LICENSE)
