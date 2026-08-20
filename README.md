# vrn-cornbelt

Data and code associated with the manuscript:

**Plants as sensors: A scalable subfield nitrogen management reduces fertilizer use without a yield penalty across the US Corn Belt**

## Overview

This repository contains the de-identified datasets and analysis scripts used to reproduce the figures, statistical analyses, and supplementary materials associated with the manuscript.

The repository includes:

- De-identified datasets used in manuscript analyses
- Python scripts used to generate manuscript figures
- R scripts used to perform statistical analyses
- SALUS configuration files used to generate economic optimum nitrogen rate (EONR) recommendations

## Repository Structure

```text
vrn-cornbelt/
├── code/
│   ├── Yield_Hierarchy.py
│   ├── Historical_NUE.py
│   ├── Test_Box_Figure.py
│   ├── VRN_N_Savings.py
│   └── LMM.R
│
├── data/
│   └── Source_Data.xlsx
│
├── figures/
│   └── Generated manuscript figures
│
├── salus/
│   └── SALUS model configuration files
│
└── README.md
```

## Software Requirements

### R

Statistical analyses were conducted using:

- R 4.5.2
- lmerTest 3.1-3
- emmeans 2.0.1
- performance 0.16.0
- tidyverse

### Python

Figure-generation scripts were developed using:

- Python 3.x
- pandas
- matplotlib
- seaborn
- openpyxl

## Reproducing the Manuscript

### 1. Clone the repository

```bash
git clone https://github.com/Basso-Lab-MSU/vrn-cornbelt.git
cd vrn-cornbelt
```

### 2. Add the source data

Place `Source_Data.xlsx` in the `data/` directory.

### 3. Generate manuscript figures

Run the Python scripts in the `code/` directory.

### 4. Reproduce statistical analyses

Run `LMM.R` to reproduce the linear mixed-effects model analyses, supplementary figures, and supplementary tables.

## Data Description

### Source_Data.xlsx

`Source_Data.xlsx` contains the de-identified datasets used to reproduce the analyses and figures presented in the manuscript.

#### Sheet Descriptions

##### Yield_Hierarchy

Used for:

- Figure 2
- Supplementary Figure 1

##### Historical_NUE

Used for:

- Supplementary Figure 2
- Supplementary Figure 3
- Supplementary Figure 8

##### Test_Box

Used for:

- Figure 3
- Supplementary Figure 4
- Supplementary Figure 12
- Linear mixed-effects model analyses

##### VRN_Savings

Used for:

- Figure 4

## Figure Generation Scripts

### Yield_Hierarchy.py

**Input**

- `Source_Data.xlsx`
  - Sheet: `Yield_Hierarchy`

**Outputs**

- Figure 2a
- Figure 2b
- Figure 2c
- Supplementary Figure 1

### Historical_NUE.py

**Input**

- `Source_Data.xlsx`
  - Sheet: `Historical_NUE`

**Outputs**

- Supplementary Figure 2
- Supplementary Figure 3
- Supplementary Figure 8

### Test_Box_Figure.py

**Input**

- `Source_Data.xlsx`
  - Sheet: `Test_Box`

**Outputs**

- Figure 3
- Supplementary Figure 4
- Supplementary Figure 12a
- Supplementary Figure 12b
- Supplementary Table 13

### VRN_N_Savings.py

**Input**

- `Source_Data.xlsx`
  - Sheet: `VRN_Savings`

**Outputs**

- Figure 4

## Statistical Analyses

### LMM.R

Linear mixed-effects model analyses were conducted using the `lmerTest` package.

**Input**

- `Source_Data.xlsx`
  - Sheet: `Test_Box`

**Outputs**

- Supplementary Figures 5–7
- Supplementary Tables 2–10

**Packages**

- lmerTest
- emmeans
- performance
- tidyverse

## SALUS Model Configuration Files

The `salus/` directory contains example SALUS configuration files used to generate economic optimum nitrogen rate (EONR) recommendations.

Configuration files may include:

- Weather inputs
- Soil input files
- Management files
- Crop parameter files
- Simulation control files (experiment file)

## Data Availability

The datasets included in this repository are de-identified summary datasets used to reproduce the analyses presented in the manuscript while protecting producer privacy.

Public identifiers (`PublicFarmerID` and `PublicFieldID`) are anonymized identifiers and do not correspond to producer identities, field locations, or farm records.

## Citation

If you use the data or code contained in this repository, please cite the paper.


## Correspondence

Questions regarding data access, repository contents, or reproducibility should be directed to the corresponding author.