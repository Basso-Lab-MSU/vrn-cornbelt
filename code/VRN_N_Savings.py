"""
Generate Figure 4 for:

Plants as sensors: A scalable subfield nitrogen management reduces fertilizer use
without a yield penalty across the US Corn Belt.

Inputs:
    Source_Data.xlsx
        Sheet: N_Savings

Outputs:
    Fig4.png
"""

import os
import numpy as np
import pandas as pd
from pandas.plotting import register_matplotlib_converters
register_matplotlib_converters()
import seaborn as sns  
import matplotlib.pyplot as plt


def create_boxplot(outfile, df2, x_var, y_var, x_label, y_label, legend_var, legend_title, colors, zero_line, ymin, **kwargs):
    """
    Create and save a boxplot.
    """
    plt.figure()
    args_dict = {}
    if "col_wrap" in kwargs:
        args_dict['col'] = kwargs["col"]
        args_dict['col_wrap'] = kwargs["col_wrap"]
        args_dict['sharex'] = False
        args_dict['sharey'] = True
    if "aspect" in kwargs:
        args_dict["aspect"] = kwargs["aspect"]
    else:
        args_dict["aspect"] = 2.2
    args_dict["legend"] = False
    if legend_var is not None:
        args_dict["hue"] = legend_var
        args_dict["legend"] = True

    sns_plot = sns.catplot(x=x_var, y=y_var, data=df2,
                           palette=colors,
                           kind="box", showfliers=False,
                           **args_dict
                           )
    plt.ylabel(y_label)
    plt.xlabel(x_label)
    if ymin is not None:
        plt.ylim(ymin, )
    # Add zero line
    if zero_line:
        plt.axhline(0, ls=':', color='gray')

    if "rotate" in kwargs:
        sns_plot.set_xticklabels(rotation=kwargs["rotate"], horizontalalignment="right")

    # Access seaborn's legend and move it below
    # If seaborn hasn't created it yet, call add_legend()
    if getattr(sns_plot, "_legend", None) is None:
        sns_plot.add_legend(title=legend_title)
    else:
        sns_plot._legend.set_title(legend_title)

    if legend_var is not None:
        # Reposition legend: remove from axes, place under figure
        leg = sns_plot._legend
        # Remove it from its current location
        leg.remove()
        # Create a new legend below using the same handles/labels
        handles, labels = sns_plot.axes.flat[0].get_legend_handles_labels()
        new_leg = sns_plot.fig.legend(
            handles, labels, loc="lower center", bbox_to_anchor=(0.5, -0.02),
            ncol=2, frameon=True, title=legend_title
        )
        sns_plot.fig.subplots_adjust(bottom=0.18)  # make room for legend

    if "title" in kwargs:
        plt.title(kwargs["title"])
    plt.savefig(outfile, bbox_inches="tight", dpi=400)
    plt.close('all')


def order_ysz(df_group):
    ysz_list = [
              "Unstable Depression",
              "Unstable Slope",
              "Unstable Hilltop",
              "Low & Stable",
              "Medium & Stable",
              "High & Stable",
    ]
    ysz_actual_list = df_group["YSZ"].unique().tolist()
    ysz_list = [x for x in ysz_list if x in ysz_actual_list]

    df_group["YSZ"] = pd.Categorical(df_group["YSZ"], ordered=True, categories=ysz_list)
    return(df_group)


if __name__ == "__main__":
    pd.set_option('display.max_rows', 500)
    pd.set_option('display.max_columns', 500)
    pd.set_option('display.width', 1000)

    #############
    sns.set_theme(style="white")  # white background, minimal look
    sns.set_context("talk",  # larger than "paper"; good for journal figs
                    rc={
                        "axes.titlesize": 18,
                        "axes.labelsize": 16,
                        "xtick.labelsize": 13,
                        "ytick.labelsize": 13,
                        "legend.fontsize": 13,
                        "figure.titlesize": 18,
                    },
                    )

    # --- MATPLOTLIB SETTINGS ---
    plt.rcParams.update({
        "axes.grid": False,  # NO GRIDLINES
        "figure.dpi": 150,  # working resolution
        "savefig.dpi": 300,  # export resolution for publication

        # Add tick marks back in
        "xtick.bottom": True,
        "xtick.top": False,  # only bottom ticks
        "ytick.left": True,
        "ytick.right": False,  # only left ticks
        "xtick.direction": "out",
        "ytick.direction": "out",

        # --- FONT SETTINGS (Helvetica / Arial) ---
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],

        # Ensures text in exported figure is actually Helvetica/Arial
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })
    #############

    # Dictionary for y-axis labels.
    var_dict = {
        "cost_per_ha": "Cost (\$ ha$^{-1}$)",
    }


    colors_ysz = ["#fbb4b9", "#f768a1", "#c51b8a", "#F0E442", "#33a02c", "#0072b2"]


    # Repository directories
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    REPO_DIR = os.path.dirname(SCRIPT_DIR)

    DATA_FILE = os.path.join(REPO_DIR, "data", "Source_Data.xlsx")
    OUT_DIR = os.path.join(REPO_DIR, "figures")

    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)

    # De-identified data used for manuscript figures
    df = pd.read_excel(DATA_FILE, sheet_name="N_Savings")

    # Calculate cost of N using $0.60 per lb N, $1.32 kg N
    df["cost_per_ha"] = df["N_kg_total"] * 1.32

    var = "cost_per_ha"

    df_short = order_ysz(df_short)

    # Fig. 4
    df_difference = pd.pivot(df_short, index=["PublicFieldID", "Year", "YSZ"], columns="Rate Type", values=var)
    df_difference.reset_index(inplace=True)
    df_difference["Delta"] = df_difference["BAU"] - df_difference["VRN"]
    df_difference["PDelta"] = (df_difference["BAU"] - df_difference["VRN"]) / df_difference["BAU"] * 100.
    ylabel = "Difference in " + var_dict[var]
    legend_var = None
    xvar = "YSZ"
    xlabel = "Yield Stability Zone"
    yvar = "Delta"
    legend_title = None
    outfile = os.path.join(OUT_DIR, "Fig4.png")
    create_boxplot(outfile, df_difference, xvar, yvar, xlabel, ylabel, legend_var, legend_title, colors_ysz, True, None)
