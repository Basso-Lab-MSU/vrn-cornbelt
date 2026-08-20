"""
Generate Figure 2 and Supplementary Figure 1 for:

Plants as sensors: A scalable subfield nitrogen management reduces fertilizer use
without a yield penalty across the US Corn Belt.

Inputs:
    Source_Data.xlsx
    Sheet: Yield_Hierarchy

Outputs:
    Fig2a.png
    Fig2b.png
    Fig2c.png
    Supp_Fig1.png
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
from pandas.plotting import register_matplotlib_converters
register_matplotlib_converters()
import seaborn as sns


def add_counts_below_xticks(ax, df_counts, xvar,
                            count_col="count", fmt="(n={n})",
                            y_offset=0, x_offset=0.1, fontsize=10, color="gray", rotate=0):
    """
    Add sample size labels beneath x-axis categories.

    Parameters
    ----------
    ax : matplotlib axis
    df_counts : pandas.DataFrame
        Table containing category names and counts.
    xvar : str
        Category column name.
    count_col : str
        Column containing counts.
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



def catplot(out_image, df_tmp, xvar, yvar,
            xlabel=None, ylabel=None, subplot_col=None,
            legend_col=None, lgd_title=None,
            color_list=None, figsize=None, subplot_title=None,
            rotate=None, remove_suptitle_colname=False, legend_inside=False,
            label_counts=None, legend_coord=None, lower_legend_flag=False, **kwargs):
    """
    Wrapper around seaborn.catplot used throughout the manuscript.

    Creates boxplots and exports publication-ready figures.
    """

    plt.figure()

    # Default parameters
    default_arg = {
        "legend": "full",
        "kind": "box",
        "palette": color_list,
    }
    if figsize:
        default_arg["aspect"] = figsize # ratio of width to height
    if legend_col:
        default_arg["hue"] = legend_col
    if subplot_col:
        default_arg["col"] = subplot_col
        default_arg["col"] = subplot_col
        default_arg["col_wrap"] = 1

    # Loop through the kwargs and replace any default parameters.
    for var in kwargs:
        default_arg[var] = kwargs[var]

    myplot = sns.catplot(
        x=xvar,
        y=yvar,
        data=df_tmp,
        **default_arg,

    )
    ax = myplot.axes[0, 0]

    # Fixed limits used for manuscript consistency across Figure 2 panels
    ymin = -0.812
    ymax = 21.892
    ax.set_ylim(ymin, ymax)

    if subplot_col:
        if subplot_title:
            myplot.set_titles(col_template=subplot_title + '{col_name}')
        else:
            myplot.set_titles(col_template='{col_name}')

    # If seaborn made a grid legend, remove it
    if getattr(myplot, "_legend", None) is not None:
        myplot._legend.remove()

    if legend_inside:
        # Add a legend inside the plot
        ax = myplot.axes[0 ,0]
        handles, labels = ax.get_legend_handles_labels()
        # Customize the position of the legend
        if legend_coord:
            lgd = ax.legend(
                handles,
                labels,
                loc=legend_inside,  # anchor corner of legend
                bbox_to_anchor=legend_coord,  # (x, y) in axes coordinates
                title=lgd_title or "",
                frameon=True
            )
        else:
            lgd = ax.legend(handles, labels,
                            loc=legend_inside, # bbox_to_anchor=(0.5, -0.2), # ncol=3,
                            title=lgd_title or "")

    else:
        ax = myplot.axes[0, 0]
        handles, labels = ax.get_legend_handles_labels()
        lgd = ax.legend(handles, labels,
                        loc="upper left",
                        bbox_to_anchor=(1.0, 0.98), # ncol=3,
                        title=lgd_title or "")

    if rotate:
        myplot.tick_params('x', rotation=rotate)

    if remove_suptitle_colname:
        for item, ax in myplot.axes_dict.items():
            ax.grid(False, axis='x')
            ax.set_title(item)  # or ax.set_title('') to remove the title entirely

    if label_counts is not None:
        # Add the counts as a label to the xaxis
        if not rotate:
            lower_legend_flag = True
            y_offset = -0.09
            x_offset = 0.0
            fontsize = 9
            color = "black"
            rotate = 0
            add_counts_below_xticks(myplot.axes[0, 0], label_counts,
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
                x_offset = 0.35
                if xlabel == "State":
                    x_offset = 0.31
                y_offset = -0.040
                fontsize = 9
                color = "black"
                rotate = rotate
            add_counts_below_xticks(myplot.axes[0 ,0], label_counts,
                                    xvar=xvar, count_col="PublicFieldID",
                                    y_offset=y_offset, x_offset=x_offset,
                                    fontsize=fontsize, color=color, rotate=rotate
                                    )
    myplot.set(xlabel=xlabel, ylabel=ylabel)
    if lower_legend_flag:
        ax = myplot.axes[0, 0]
        ax.set_xlabel(xlabel, labelpad=12)
    else:
        ax = myplot.axes[0, 0]
        ax.set_xlabel(xlabel, labelpad=5)

    myplot.figure.savefig(out_image, dpi=300, bbox_inches="tight")  # , bbox_extra_artists=(extra_text,))
    plt.close("all")




if __name__ == '__main__':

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

    # Repository directories
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    REPO_DIR = os.path.dirname(SCRIPT_DIR)

    DATA_FILE = os.path.join(REPO_DIR, "data", "Source_Data.xlsx")
    OUT_DIR = os.path.join(REPO_DIR, "figures")

    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)

    # Fig. 2 and Supplementary Fig. 1
    # De-identified data used for manuscript figures
    df = pd.read_excel(DATA_FILE, sheet_name="Yield_Hierarchy")
    
    # Colorblind-friendly palette used throughout manuscript
    ysz_colors = [
        "#fbb4b9",
        "#f768a1",
        "#c51b8a",
        "#F0E442",
        "#33a02c",
        "#0072b2",
    ]

    ###############################################################################
    # Figure 2a
    # Annual corn yield by stable yield stability zones
    ###############################################################################    
    out_image = os.path.join(OUT_DIR, "Yield_Hierarchy_Fig2a.png")
    df_stable = df.loc[df["Stability Zone"].isin(["Low & Stable", "Medium & Stable", "High & Stable"]), :].copy()
    stable_colors = ysz_colors[-3:]
    xvar = "Year"
    yvar = "Yield_Mg"
    xlabel = "Year"
    ylabel = "Yield (Mg ha$^{-1}$)"
    df_count = df_stable.drop_duplicates(subset=["PublicFieldID", xvar]).groupby(xvar, as_index=False)["PublicFieldID"].count()
    catplot(
        out_image, df_stable, xvar, yvar, xlabel, ylabel, subplot_col=None, legend_col='Stability Zone', lgd_title="Stability Zone",
        color_list=stable_colors, figsize=2.2, subplot_title=None, rotate=90, legend_inside="upper left", kind="box", showfliers=False,
        linewidth=0.6, legend=True, label_counts=df_count, legend_coord=(0.05, 1.12), # boxprops=dict(color="gray") # linewidth=0.1,
    )

    ###############################################################################
    # Figure 2b
    # Annual corn yield by unstable yield stability zones
    ###############################################################################
    out_image = os.path.join(OUT_DIR, "Yield_Hierarchy_Fig2b.png")
    df_unstable = df.loc[df["Stability Zone"].str.contains("Unstable"), :].copy()
    unstable_colors = ysz_colors[0:3]
    xvar = "Year"
    yvar = "Yield_Mg"
    xlabel = "Year"
    ylabel = "Yield (Mg ha$^{-1}$)"
    df_count = df_unstable.drop_duplicates(subset=["PublicFieldID", xvar]).groupby(xvar, as_index=False)["PublicFieldID"].count()
    catplot(
        out_image, df_unstable, xvar, yvar, xlabel, ylabel, subplot_col=None, legend_col='Stability Zone',
        lgd_title="Stability Zone",
        color_list=unstable_colors, figsize=2.2, subplot_title=None, rotate=90, legend_inside="upper left", kind="box",
        showfliers=False,
        linewidth=0.6, legend=True, label_counts=df_count, legend_coord=(0.05, 1.12),
        # boxprops=dict(color="gray") # linewidth=0.1,
    )

    ###############################################################################
    # Figure 2c
    # Corn yield by yield stability zones
    ###############################################################################
    out_image = os.path.join(OUT_DIR, "Yield_Hierarchy_Fig2c.png")
    df_count = df.drop_duplicates(subset=["PublicFieldID", "Stability Zone", "Year"]).groupby("Stability Zone", as_index=False)["PublicFieldID"].count()
    xvar = "Stability Zone"
    yvar = "Yield_Mg"
    xlabel = "Stability Zone"
    ylabel = "Yield (Mg ha$^{-1}$)"
    catplot(
        out_image, df, xvar, yvar, xlabel, ylabel, subplot_col=None, legend_col=None, lgd_title=None,
        color_list=ysz_colors, label_counts=df_count, lower_legend_flag=False, figsize=2.2, rotate=None, kind="box", showfliers=False,
        # order=["Unstable\nDepression", "Unstable\nSlope", "Unstable\nHilltop", "Low\n& Stable", "Medium\n& Stable", "High\n& Stable"]
        order=["Unstable Depression", "Unstable Slope", "Unstable Hilltop", "Low & Stable", "Medium & Stable", "High & Stable"]
    )

    ###############################################################################
    # Supplementary Figure 1
    # Corn yield by state per yield stability zones
    ###############################################################################
    out_image = os.path.join(OUT_DIR, "Yield_Hierarchy_Supp_Fig1.png")
    df_count_state = df.drop_duplicates(subset=["PublicFieldID", "State"]).groupby("State", as_index=False)["PublicFieldID"].count()
    xvar = "State"
    yvar = "Yield_Mg"
    xlabel = "State"
    ylabel = "Yield (Mg ha$^{-1}$)"
    catplot(
        out_image, df, xvar, yvar, xlabel, ylabel, subplot_col=None, legend_col="Stability Zone", lgd_title="Stability Zone",
        color_list=ysz_colors, lower_legend_flag=False, figsize=2.2, rotate=90, kind="box", showfliers=False,
        hue_order=["Unstable Depression", "Unstable Slope", "Unstable Hilltop", "Low & Stable", "Medium & Stable", "High & Stable"],
        label_counts=df_count_state,
    )