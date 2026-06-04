# Hydrogel Printability Agent

## Project Overview

This repository contains a Streamlit-based prototype of an experimental assistant for hydrogel design and preparation optimization in extrusion-based 3D printing. The system is intended to support early-stage research tasks such as target interpretation, material-system analysis, rheology analysis, printability assessment, and experimental case organization.

This project was developed as the code companion for an undergraduate thesis on a knowledge-enhanced agent for hydrogel printability analysis and experimental support.

## Main Functions

- Target requirement inference for open-ended research goals
- Material-system analysis for hydrogel formulations
- Rheology feature extraction and interpretation
- Needle extrusion and single-line printability assessment
- Printing-window recommendation
- Experimental case recording and reuse

## Project Structure

- `app.py`: main entry point of the Streamlit application
- `src/`: core source code for analysis modules and shared logic
- `pages/`: Streamlit multi-page interface files
- `data/`: structured knowledge-base and case-library files
- `sample_data/`: bundled example data for demonstration and testing
- `references/`: supplementary reference materials used during development
- `thesis/`: LaTeX source files of the thesis
- `requirements.txt`: Python dependency list

## Environment

- Python 3.10 or newer is recommended
- Windows environment was used in local development, but the project structure is portable

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Run the App

Start the local Streamlit application:

```bash
streamlit run app.py
```

After startup, open the local address shown in the terminal, which is typically:

```text
http://localhost:8501
```

## Sample Data

The repository includes sample files for reproducing the main analysis workflow:

- `sample_data/white_silicone_2026-04-20/`
  Demonstrates needle extrusion records, single-line printing records, and printing-window analysis.
- `sample_data/PVA8_Gel1_2026-04-29/`
  Demonstrates rheology input data for a PVA/gelatin hydrogel system, including flow-curve, amplitude-sweep, and thixotropy data.
- `sample_data/label_matrix_validation/`
  Demonstrates label-matrix reconstruction for single-line printing analysis.
- `sample_data/needle_extrusion_validation/`
  Demonstrates validation input for needle-extrusion assessment.

## Reproducibility Note

This repository is intended to provide source code, example data, and local reproducibility support for the thesis prototype. A long-term public web deployment is not included. Readers can reproduce the workflow locally by following the installation and startup instructions above.

## Notes

- Some files in `outputs/`, local caches, and temporary scripts are not intended for public release and should not be included in the public repository.
- If needed, a public release version can be created on GitHub and optionally mirrored to Gitee for easier domestic access.
