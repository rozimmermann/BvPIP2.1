# -*- coding: utf-8 -*-
"""
Main entry point for the BvPIP2.1 analysis pipeline.

@author: Ro
"""

from pathlib import Path

from src.loaders.dataset_loader import load_analysis_configs
from src.plots.RMSD_plot import plot_rmsd


def main():

    # Project paths
    project_root = Path(__file__).resolve().parent
    settings_path = project_root / "config" / "settings.yaml"

    # Load datasets and analysis parameters
    analysis_data, analysis_params = load_analysis_configs(
        str(settings_path)
    )

    # Generate plots
    plot_rmsd(analysis_data, analysis_params)
    # plot_density(analysis_data, analysis_params)
    # plot_pf(analysis_data, analysis_params)
    # plot_permeation(analysis_data, analysis_params)

    return analysis_data, analysis_params


if __name__ == "__main__":
    main()