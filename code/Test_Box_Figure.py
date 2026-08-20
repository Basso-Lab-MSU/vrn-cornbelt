"""
Generate Figure 3 and Supplementary Figures 4 and 12 for:

Plants as sensors: A scalable subfield nitrogen management reduces fertilizer use
without a yield penalty across the US Corn Belt.

Inputs:
    Source_Data.xlsx
        Sheet: Test Box

Outputs:
    Fig3.png
    Supp_Fig4.png
    Supp_Fig12a.png
    Supp_Fig12b.png
    Supp_Table13.csv
"""

import os
import pandas as pd
from pandas.plotting import register_matplotlib_converters
register_matplotlib_converters()
import seaborn as sns  
import matplotlib.pyplot as plt



def add_counts_below_xticks(ax, df_counts, xvar,
                                    count_col="count", fmt="(n={n})",
                                    y_offset=0, x_offset=0.1, fontsize=10, color="gray", rotate=0):
    """
    Add sample-size labels below categorical x-axis tick labels.
    """
    # This is set up for vertical (rotated) x-axis labels.
    # Build a lookup dict from your counts df
    counts = dict(zip(df_counts[xvar].astype(str), df_counts[count_col].astype(int)))

    # Current ticks and their label texts (as strings for robust matching)
    ticks = ax.get_xticks()
    labels = [t.get_text() for t in ax.get_xticklabels()]
    for x, lab in zip(ticks, labels):
        n = counts.get(lab, counts.get(str(lab), 0))
        ax.text(x + x_offset, y_offset, fmt.format(n=int(n)),
                ha="center", va="top",
                fontsize=fontsize, color=color, fontstyle="italic",
                rotation=rotate,
                transform=ax.get_xaxis_transform())


def create_boxplot(outfile, df2, x_var, y_var, x_label, y_label, legend_var, legend_title, colors, zero_line, ymin, label_counts=None, **kwargs):
    """
    Create a boxplot with optional group counts displayed beneath the x-axis.
    Used for manuscript figure comparing N-rate responses across stability zones.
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
    if legend_var is not None:
        args_dict["hue"] = legend_var
        if legend_var not in df2.columns:
            raise ValueError("Cannot find legend var", df2.columns)

    if df2.empty:
        print("WARNING empty dataframe, skipping plot")
        return
    sns_plot = sns.catplot(x=x_var, y=y_var, data=df2,
                           palette=colors,
                           legend=True,
                           kind="box",
                           showfliers=False,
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
        rotate = kwargs["rotate"]
        sns_plot.set_xticklabels(rotation=rotate, horizontalalignment="right")
    else:
        rotate = None

    lower_legend_flag = False
    if label_counts is not None:
        # Add the counts as a label to the xaxis
        if not rotate:
            lower_legend_flag = True
            y_offset = -0.09
            x_offset = 0.0
            fontsize = 11
            color = "black"
            rotate = 0
            add_counts_below_xticks(sns_plot.axes[0, 0], label_counts,
                                    xvar=xvar, count_col="PublicFieldID",
                                    y_offset=y_offset, x_offset=x_offset,
                                    fontsize=fontsize, color=color, rotate=rotate
                                    )
        else:
            if rotate == 45:
                y_offset = -0.05
                x_offset = 0.25
                fontsize = 5
                color = "black"
                rotate = rotate
            elif rotate == 90:
                y_offset = -0.040
                x_offset = 0.35
                fontsize = 5
                color = "black"
                rotate = rotate
            add_counts_below_xticks(sns_plot.axes[0,0], label_counts,
                                    xvar=xvar, count_col="PublicFieldID",
                                    y_offset=y_offset, x_offset=x_offset,
                                    fontsize=fontsize, color=color, rotate=rotate
                                    )
    if lower_legend_flag:
        ax = sns_plot.axes[0, 0]
        ax.set_xlabel(xlabel, labelpad=14)
    else:
        sns_plot.set(xlabel=xlabel, ylabel=ylabel)
    # -------------------------
    # FIX LEGEND HANDLING
    # -------------------------
    ax = sns_plot.axes[0, 0]

    # Remove FacetGrid legend (important!)
    if sns_plot._legend is not None:
        sns_plot._legend.remove()

    # Get handles from Axes
    handles, labels = ax.get_legend_handles_labels()

    # Add legend INSIDE axes
    lgd = ax.legend(
        handles,
        labels,
        loc="upper left",
        bbox_to_anchor=(0.01, 1.05),
        frameon=True,
        title=legend_title or "",
        ncol=3
    )

    for text in lgd.get_texts():
        text.set_fontsize("small")
    lgd.get_title().set_fontsize("small")

    if "title" in kwargs:
        plt.title(kwargs["title"])
    plt.savefig(outfile, bbox_inches="tight", dpi=400) #, bbox_extra_artists=(lgd,), dpi=400)
    plt.close('all')

def create_scatter(outfile, df2, x_var, y_var, x_label, y_label, legend_var, legend_title, colors):
    """
    Create a simple scatterplot with an optional reference line at y = 0.
    Used for supplemental figures comparing nitrogen rate categories.
    """
    plt.figure()
    sns_plot = sns.scatterplot(x=x_var, y=y_var,
                               color="0.65",
                               alpha=0.3,
                               s=60,
                               data=df2, legend=False)
    plt.ylabel(y_label)
    plt.xlabel(x_label)
    sns_plot.axhline(
        y=0,
        color="0.5",
        linestyle=":",
        linewidth=1
    )
    plt.savefig(outfile, bbox_inches="tight", dpi=300)# , bbox_extra_artists=(lgd,))
    plt.close('all')

# Function to create a lineplot.
def create_lineplot(outfile, df2, x_var, y_var, x_label, y_label, legend_var, legend_title, colors):
    """
    Connect low, medium, and high nitrogen rate categories within each
    field-year-stability-zone combination.
    Each line represents one unique field-year-zone combination.
    """
    plt.figure()
    for group, d in df2.groupby(legend_var):
        plt.plot(
            d[x_var],
            d[y_var],
            "-o",
            color="0.65",
            alpha=0.6,
            linewidth=1.0,
            markersize=7
        )
    plt.ylabel(y_label)
    plt.xlabel(x_label)
    plt.savefig(outfile, bbox_inches="tight", dpi=300) #, bbox_extra_artists=(lgd,))
    plt.close('all')



def order_ysz(df_group):
    """
    Apply the manuscript-standard yield stability zone ordering.
    """
    ysz_list = [
              "Unstable Depression",
              "Unstable Slope",
              "Unstable Hilltop",
              "Low & Stable",
              "Medium & Stable",
              "High & Stable",
    ]
    ysz_actual_list = df_group["Stability Zone"].unique().tolist()
    ysz_list = [x for x in ysz_list if x in ysz_actual_list]

    df_group["Stability Zone"] = pd.Categorical(df_group["Stability Zone"], ordered=True, categories=ysz_list)
    return(df_group)



if __name__ == "__main__":
    pd.set_option('display.max_rows', 500)
    pd.set_option('display.max_columns', 500)
    pd.set_option('display.width', 1000)

    #############
    sns.set_theme(style="white")  # white background, minimal look
    sns.set_context("talk", # larger than "paper"; good for journal figs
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

        # Clean axis lines + readable tick marks
        # "axes.linewidth": 1.0,
        # "xtick.major.size": 4,
        # "ytick.major.size": 4,
        # "xtick.major.width": 0.8,
        # "ytick.major.width": 0.8,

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
        'yield_Mg': 'Yield (Mg ha$^{-1}$)',
        'nue_grain': 'NUE',
    }


    
    # Repository directories
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    REPO_DIR = os.path.dirname(SCRIPT_DIR)

    DATA_FILE = os.path.join(REPO_DIR, "data", "Source_Data.xlsx")
    OUT_DIR = os.path.join(REPO_DIR, "figures")

    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)

    # Load de-identified test box data used for manuscript analyses.
    df = pd.read_excel(DATA_FILE, sheet_name="Test_Box")

    # Convert kg/ha to Mg/ha
    df["yield_Mg"] = df["yield_kg"] / 1000.

    # Retain only field-year-zone combinations that contain all three
    # nitrogen rate categories (Low, Medium, and High). This ensures
    # that comparisons are made using complete nitrogen response sets.
    group_cols = ["PublicFieldID", "Year", "Stability Zone"]
    df = df.groupby(group_cols).filter(lambda g: g["N_kg_total_generic"].nunique(dropna=True) >= 3)

    # Supplemental Figure 12a
    # Visualize the actual nitrogen rates assigned to the generic
    # Low, Medium, and High treatment categories. Each line represents
    # an individual field-year-stability-zone combination.
    legend_var = "ID"
    xvar = "N_kg_total_generic"
    xlabel = "N Rate Category"
    yvar = "N_kg_total"
    ylabel = "N Rate (kg N ha$^{-1}$)"
    legend_title = ""
    colors = []
    outfile = os.path.join(OUT_DIR, "Supp_Fig12a.png")
    df2 = df.copy()
    df2["ID"] = df2.groupby(["PublicFieldID", "Year", "Stability Zone"], dropna=False, sort=False).ngroup()
    df2["N_kg_total_generic"] = pd.Categorical(df2["N_kg_total_generic"], ordered=True,
                                                       categories=["Low", "Medium", "High"])
    df2.drop_duplicates(["PublicFieldID", "Year", "N_kg_total_generic"], inplace=True)
    df2 = df2.sort_values("N_kg_total_generic")
    create_lineplot(outfile, df2, xvar, yvar, xlabel, ylabel, legend_var, legend_title, colors)


    # Supplemental Figure 12b
    # Plot the percent difference in applied nitrogen relative to
    # the Medium rate category across all observations.
    legend_var = "ID"
    xvar = "N_kg_total_generic"
    xlabel = "N Rate Category"
    yvar = "N_kg_total_delta_from_medium"
    ylabel = "Change in N Rate from Medium (kg N/ha)"
    legend_title = ""
    colors = []
    outfile = os.path.join(OUT_DIR, "Supp_Fig12b.png")
    df2 = df.copy()
    df2["ID"] = df2.groupby(["PublicFieldID", "Year", "Stability Zone"], dropna=False,
                                            sort=False).ngroup()
    df3 = df2.loc[df2["N_kg_total_generic"] != "Medium", :].copy()
    yvar = "N_percent_total_delta_from_medium"
    ylabel = "Change in N Rate from Medium (%)"
    outfile = os.path.join(OUT_DIR, "Supp_Fig12b.png")
    create_scatter(outfile, df3, xvar, yvar, xlabel, ylabel, legend_var, legend_title, colors)


    # Supplementary Table 13.
    # Average N rates per state per category.
    df_state = df2.drop_duplicates(["PublicFieldID", "Year", "N_kg_total_generic"])
    df_state = df_state.groupby(["State", "N_kg_total_generic"])["N_kg_total"].agg(["min", "max", "mean", "median", "count", "size"])
    outfile_nrates_csv = os.path.join(OUT_DIR, "Supp_Table13.csv")
    df_state.to_csv(outfile_nrates_csv)


    # Figure 3
    # Compare yield response among yield stability zones and nitrogen
    # rate categories using field-year-zone mean values.
    outfile = os.path.join(OUT_DIR, "Fig3.png")
    var = "yield_Mg"
    df_gmean = df.groupby(["PublicFieldID", "Year", "Stability Zone", "N_kg_total_generic"], as_index=False)[var].mean()
    df_gmean = order_ysz(df_gmean)
    df_gmean["N_kg_total_generic"] = pd.Categorical(df_gmean["N_kg_total_generic"], ordered=True, categories=["Low", "Medium", "High"])
    df_counts = df_gmean.groupby(["Stability Zone"], as_index=False)["PublicFieldID"].count()
    legend_var = "N_kg_total_generic"
    xvar = "Stability Zone"
    xlabel = "Yield Stability Zone"
    yvar = var
    ylabel = var_dict[var]
    legend_title = "N Rate Category"
    df_gmean.sort_values(legend_var, inplace=True)
    colors = ["#d95f02", "#1b9e77", "#7570b3"]
    create_boxplot(outfile, df_gmean, xvar, yvar, xlabel, ylabel, legend_var, legend_title, colors, None, None, label_counts=df_counts)

    # Supplemental Figure 4
    # Compare NUE among yield stability zones and nitrogen
    # rate categories using field-year-zone mean values.
    outfile = os.path.join(OUT_DIR, "Supp_Fig4.png")
    var = "nue_grain"
    df_gmean = df.groupby(["PublicFieldID", "Year", "Stability Zone", "N_kg_total_generic"], as_index=False)[var].mean()
    df_gmean = order_ysz(df_gmean)
    df_gmean["N_kg_total_generic"] = pd.Categorical(df_gmean["N_kg_total_generic"], ordered=True, categories=["Low", "Medium", "High"])
    df_counts = df_gmean.groupby(["Stability Zone"], as_index=False)["PublicFieldID"].count()
    legend_var = "N_kg_total_generic"
    xvar = "Stability Zone"
    xlabel = "Yield Stability Zone"
    yvar = var
    ylabel = var_dict[var]
    legend_title = "N Rate Category"
    df_gmean.sort_values(legend_var, inplace=True)
    colors = ["#d95f02", "#1b9e77", "#7570b3"]
    create_boxplot(outfile, df_gmean, xvar, yvar, xlabel, ylabel, legend_var, legend_title, colors, None, None, label_counts=df_counts)