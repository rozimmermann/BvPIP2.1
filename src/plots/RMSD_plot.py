# -*- coding: utf-8 -*-
"""
RMSD plotting

@author: Ro
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_rmsd(analysis_data, analysis_params):
    """
    Plot RMSD vs simulation time for MD replicas.

    Parameters
    ----------
    analysis_data : dict
        Loaded analysis data containing the MD DataFrames.
    analysis_params : dict
        Analysis, plot and output parameters loaded from YAML.
    """

    # Retrieve datasets and configuration
    datasets = analysis_data["RMSD"]["datasets"]
    params = analysis_params["RMSD"]

    plot_params = params["plot_parameters"]
    output_params = params["output"]

    # Analysis parameters
    x_column = params["x_column"]
    y_column = params["feature_columns"][0]

    frames_per_ns = params["frames_per_ns"]
    max_time_ns = params.get("max_time_ns")

    # Plot appearance
    colors = plot_params["colors"]
    figure_size = plot_params["figure_size"]
    line_width = plot_params["line_width"]
    
    x_label = plot_params["x_label"]
    y_label = plot_params["y_label"]

    font_size = plot_params["font_size"]
    axis_label_size = plot_params["axis_label_size"]
    legend_font_size = plot_params["legend_font_size"]

    grid_params = plot_params["grid"]

    # Validate that every dataset has a corresponding color
    missing_colors = set(datasets) - set(colors)

    if missing_colors:
        raise ValueError(
            f"Missing colors in RMSD YAML configuration for: "
            f"{', '.join(sorted(missing_colors))}. "
            f"Please define a color for each dataset under "
            f"'RMSD > plot_parameters > colors'."
        )

    # Global plot style
    plt.rcParams.update({
        "font.size": font_size,
        "axes.linewidth": 1.8,
        "axes.labelweight": "bold",
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.width": 1.8,
        "ytick.major.width": 1.8,
    })

    fig, ax = plt.subplots(figsize=figure_size)

    # Plot each MD replica
    for md, df in datasets.items():

        # Select and prepare the required columns
        plot_df = df[[x_column, y_column]].copy()

        plot_df[x_column] = pd.to_numeric(
            plot_df[x_column], errors="coerce"
        )
        plot_df[y_column] = pd.to_numeric(
            plot_df[y_column], errors="coerce"
        )

        plot_df = plot_df.dropna()
        plot_df = plot_df.sort_values(x_column)

        # Convert frames to nanoseconds
        time_ns = plot_df[x_column] / frames_per_ns
        y_values = plot_df[y_column]

        # Apply optional simulation time limit
        if max_time_ns is not None:
            mask = time_ns <= max_time_ns
            time_ns = time_ns[mask]
            y_values = y_values[mask]

        ax.plot(
            time_ns,
            y_values,
            color=colors[md],
            linewidth=line_width,
            label=md,
        )

    # Axis limits
    if max_time_ns is not None:
        ax.set_xlim(0, max_time_ns)
    else:
        ax.set_xlim(left=0)

    # Axis labels
    ax.set_xlabel(
        x_label,
        fontsize=axis_label_size,
        fontweight="bold"
    )
    ax.set_ylabel(
        y_label,
        fontsize=axis_label_size,
        fontweight="bold"
    )

    # Major-tick grid only
    ax.minorticks_off()
    ax.set_axisbelow(True)

    if grid_params.get("enabled", True):
        ax.grid(
            True,
            which="major",
            color=grid_params["color"],
            linestyle="-",
            linewidth=grid_params["line_width"],
            alpha=grid_params["alpha"],
        )

    # Legend and axes appearance
    ax.legend(frameon=False, fontsize=legend_font_size)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()

    # Save figures if an output directory is specified
    output_path = output_params.get("output_path")

    if output_path is not None:

        output_path = Path(output_path)
        output_path.mkdir(parents=True, exist_ok=True)

        filename = output_params["filename"]

        for fmt in output_params["formats"]:
            fig.savefig(
                output_path / f"{filename}.{fmt}",
                dpi=output_params["dpi"],
                bbox_inches="tight",
            )
    
    print(f"Saving figure to: {output_path.resolve()}")

    plt.show()

    return fig, ax