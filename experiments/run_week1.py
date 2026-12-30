"""Run the Week 1 example: print metrics and save one figure.

Usage, from the repository root:  python experiments/run_week1.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw straight to a file; no window needed
import matplotlib.pyplot as plt
import networkx as nx

from stalealert import EvacuationModel, SimulationConfig
from stalealert.environment import get_exits

FIGURE_PATH = Path(__file__).resolve().parents[1] / "results" / "week1_example.png"


def draw_building(model: EvacuationModel, ax: plt.Axes) -> None:
    """Draw the map, with darker nodes where exposure per step is higher."""
    graph = model.graph
    positions = nx.get_node_attributes(graph, "pos")
    exits = get_exits(graph)
    hazard = model.config.hazard_node
    nx.draw_networkx_edges(graph, positions, ax=ax, edge_color="0.6")
    nx.draw_networkx_edge_labels(
        graph, positions, nx.get_edge_attributes(graph, "weight"), ax=ax, font_size=8
    )
    for nodes, shape in [
        ([n for n in graph if n not in exits and n != hazard], "o"),
        (exits, "s"),
        ([hazard], "X"),
    ]:
        drawn = nx.draw_networkx_nodes(
            graph,
            positions,
            nodelist=nodes,
            node_shape=shape,
            node_color=[model.exposure_rates[n] for n in nodes],
            cmap="Oranges",
            vmin=0,
            vmax=model.config.max_exposure_rate,
            edgecolors="0.2",
            node_size=420,
            ax=ax,
        )
    label_positions = {node: (x, y - 0.24) for node, (x, y) in positions.items()}
    nx.draw_networkx_labels(
        graph,
        label_positions,
        ax=ax,
        font_size=8,
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1},
    )
    ax.figure.colorbar(drawn, ax=ax, label="Exposure per step (abstract units)")
    ax.set_title("Fictional building (square = exit, X = hazard)")
    ax.margins(0.12)
    ax.axis("off")


def draw_evacuation_curve(model: EvacuationModel, ax: plt.Axes) -> None:
    """Plot how many occupants are out after each step."""
    history = model.datacollector.get_model_vars_dataframe()
    ax.plot(range(len(history)), history["evacuated"], marker="o", color="tab:blue")
    ax.set_xticks(range(len(history)))
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.set_ylim(0, model.config.n_occupants * 1.05)
    ax.set_xlabel("Simulation step")
    ax.set_ylabel("Occupants evacuated")
    ax.set_title("Evacuation progress")
    ax.grid(alpha=0.3)


def main() -> None:
    config = SimulationConfig(n_occupants=20, seed=42)
    model = EvacuationModel(config)
    metrics = model.run()

    print(f"Seed:                  {config.seed}")
    print(f"Evacuated:             {metrics.n_evacuated} / {metrics.n_occupants}")
    if metrics.n_evacuated:
        print(f"Mean evacuation time:  {metrics.mean_evacuation_time:.2f} steps")
        print(f"Max evacuation time:   {metrics.max_evacuation_time} steps")
    print(f"Total exposure:        {metrics.total_exposure:.2f}")
    print(f"Mean exposure:         {metrics.mean_exposure:.2f}")
    print(f"Max exposure:          {metrics.max_exposure:.2f}")

    figure, (map_ax, curve_ax) = plt.subplots(
        1, 2, figsize=(13, 4.5), width_ratios=[2, 1], layout="constrained"
    )
    draw_building(model, map_ax)
    draw_evacuation_curve(model, curve_ax)
    FIGURE_PATH.parent.mkdir(exist_ok=True)
    figure.savefig(FIGURE_PATH, dpi=150)
    print("Figure saved to:       results/week1_example.png")


if __name__ == "__main__":
    main()
