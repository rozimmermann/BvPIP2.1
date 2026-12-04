# -*- coding: utf-8 -*-
## This file receives the unprocessed Density results (Frame and Z position), where 
## each cell represents the number of water molecules at that position during that frame, 
## and returns the averaged Density results (Z position, Average and SE). 

import pandas as pd
from pathlib import Path
from src.loaders.dataset_loader import smart_read_table
from src.utils.metadata_builder import parse_dataset_name


def calculate_density_profile(df: pd.DataFrame, *, ddof: int = 1) -> pd.DataFrame:
    """
    Convert a frame-by-Z density matrix into an averaged density profile.

    Input:
        Frame | -24.0 | -22.0 | ... | 24.0

    Output:
        Z | Loads_avg | Loads_std
    """

    if "Frame" not in df.columns:
        raise ValueError("Density matrix must contain a 'Frame' column.")

    # Separate Z-position columns from frame numbers
    z_columns = [col for col in df.columns if col != "Frame"]

    if not z_columns:
        raise ValueError("No Z-position columns found.")

    # Ensure numeric values
    values = df[z_columns].apply(pd.to_numeric, errors="raise")

    # Calculate statistics across frames
    return pd.DataFrame({
        "Z": pd.to_numeric(z_columns),
        "Loads_avg": values.mean(axis=0).to_numpy(),
        "Loads_std": values.std(axis=0, ddof=ddof).to_numpy()})


def process_density_files(
    input_dir: str | Path,
    output_dir: str | Path = "../../data/processed/Density",
    *,
    ddof: int = 1
) -> None:

    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for input_path in input_dir.glob("*.out"):
        # Extract filename information
        metadata = parse_dataset_name(input_path.stem)

        if None in (metadata.md, metadata.chain, metadata.dyn_cm):
            raise ValueError(f"Could not extract metadata from {input_path.name}")

        # Read and average raw data
        df = smart_read_table(input_path)
        profile = calculate_density_profile(df, ddof=ddof)

        # Generate output filename
        output_name = (
            f"MD{metadata.md}_{metadata.dyn_cm}DynCm_"
            f"CHAIN-{metadata.chain}_BvPIP2.1_AVERAGED.out"
        )

        # Save formatted output
        output_path = output_dir / output_name
        
        with output_path.open("w", newline="") as file:
            file.write("# Z\t Loads avg\t Loads std\n")
        
            for z, avg, std in profile.itertuples(index=False, name=None):
                file.write(f"{z:.2f} \t {avg:.5f} \t {std:.5f}\n")

        print(f"Processed: {input_path.name} -> {output_name}")


if __name__ == "__main__":
    process_density_files("../../data/raw/Density")