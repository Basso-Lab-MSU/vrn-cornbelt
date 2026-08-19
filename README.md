# vrn-cornbelt

Data and code associated with:

**Plants as sensors: A scalable subfield nitrogen management reduces fertilizer use without a yield penalty across the US Corn Belt**


## Software

R analyses were conducted using:

- R 4.5.2
- lmerTest 3.1-3
- emmeans 2.0.1
- performance 0.16.0

Python figure-generation scripts were developed using:

- Python 3.x
- pandas
- matplotlib
- seaborn

## Reproducing the manuscript

1. Download or clone this repository.
2. Place `Source_Data.xlsx` in the `data/` directory.
3. Run the Python scripts in `code/` to generate manuscript figures.
4. Run `LMM_analysis.R` to reproduce the statistical analyses and supplementary tables.


## Repository contents

### data

`Source_Data.xlsx`

Contains the de-identified data used to reproduce the figures and tables presented in the manuscript.

#### Sheet descriptions

**Yield_Hierarchy**
- Used for Fig. 2 and Supplementary Fig. 1
- Variables include year, state, yield stability zone (YSZ), and measured corn yield

**Historical_NUE**
- Used for Supplementary Figs. 2–3
- Variables include year, YSZ, nitrogen application rate, and nitrogen use efficiency (NUE)

**Test_Box_Data**
- Used for Fig. 3, Supplementary Fig. 4, and Supplementary Fig. 12
- Variables include field-year identifier, YSZ, N-rate treatment, yield, and NUE

**VRN_Savings**
- Used for Fig. 4
- Variables include field-year identifier, YSZ, business-as-usual (BAU) N rate, VRN N rate, and N savings

**LMM_Results**
- Used for Supplementary Tables 2–10
- Contains model outputs, estimated marginal means, slope estimates, and pairwise comparisons from the linear mixed-effects analyses

## code

### Figure generation

Scripts used to generate the main manuscript figures.

- `Yield_Hierarchy.py`

	Generates:

	- Fig2a.png
	- Fig2b.png
	- Fig2c.png
	- Supp_Fig1.png

	Input:
	- Source_Data.xlsx

	Output:
	- PNG figures
	
- `Test_Box_Figure.py`

	Generates:

	- Fig3.png
	- Supp_Fig12a.png
	- Supp_Fig12b.png
	- Supp_Table13.csv

	Input:
	- `Source_Data.xlsx`
	- Sheet: `Test_Box`

	Output:
	- PNG figures
	- CSV file

- `VRN_N_Savings.py`

	Generates:

	- Fig4.png

	Input:
	- Source_Data.xlsx

	Output:
	- PNG figures
	
### Statistical analysis

Scripts used for linear mixed-effects model analyses reported in the manuscript.

- `LMM_analysis.R`

Packages include:
- lmerTest
- emmeans
- performance
- tidyverse

## salus

SALUS configuration files used to generate economic optimum nitrogen rate (EONR) recommendations.

Configuration files include:
- weather inputs
- management settings
- soil input files
- simulation parameter files

## Data availability

Raw field-level yield-monitor observations, field boundaries, geographic coordinates, and farmer-identifying information are not publicly available because of commercial-confidentiality agreements with participating producers.

The datasets provided in this repository are de-identified summary datasets used to reproduce the analyses presented in the manuscript.

## Correspondence

Questions regarding data access should be directed to the corresponding author.