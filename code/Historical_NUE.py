"""
Generate Supplementary Figures showing yield and NUE distributions
across yield stability zones and years.

Associated manuscript:

Plants as sensors: A scalable subfield nitrogen management reduces
fertilizer use without a yield penalty across the US Corn Belt.

Inputs
------
Source_Data.xlsx

Outputs
-------
Supp_Fig8a.png
Supp_Fig8b.png
Supp_Fig8c.png
Supp_Fig2a.png
Supp_Fig2b.png
Supp_Fig2c.png
Supp_Fig3a.png
Supp_Fig3b.png
Supp_Fig3c.png
"""

import os

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pandas.plotting import register_matplotlib_converters

register_matplotlib_converters()

def assign_ysz(df):
    """
    Assign ordered categorical levels to yield stability zones (YSZ)
    for consistent plotting.
    """
    ### Define the order of the stability zones.
    stability_list = [
        "Unstable Depression", "Unstable Slope", "Unstable Hilltop",
        "Low & Stable", "Medium & Stable", "High & Stable",
    ]
    new_stability_list = []
    for stab in stability_list:
        if stab in df["Stability Zone"].unique():
            new_stability_list.append(stab)
    df["Stability Zone"] = pd.Categorical(df["Stability Zone"], new_stability_list, ordered=True)
    return(df)


def add_counts_below_xticks(ax, df_counts, xvar,
                                    count_col="count", fmt="(n={n})",
                                    y_offset=0, x_offset=0.1, fontsize=10, color="gray", rotate=0):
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
            ysz_colors=None, figsize=None, subplot_title=None,
            rotate=None, remove_suptitle_colname=False, legend_inside=False,
            label_counts=None, legend_coord=None, **kwargs):

    fig, ax = plt.subplots()

    # Default parameters
    default_arg = {
        "legend": "full",
        "kind": "box",
        "palette": ysz_colors,
    }
    if figsize:
        default_arg["aspect"] = figsize  # ratio of width to height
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
        ax=ax,
        **default_arg,

    )

    myplot.set(xlabel=xlabel, ylabel=ylabel)
    if xlabel == "Stability Zone":
        ax = myplot.axes[0, 0]
        ax.set_xlabel(xlabel, labelpad=12)

    if var == "yield":
        # Keep ylimits consistent across figures.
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
        print("LEGEND INSIDE")
        ax = myplot.axes[0, 0]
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
                            loc=legend_inside,  # bbox_to_anchor=(0.5, -0.2), # ncol=3,
                            title=lgd_title or "")

    else:
        ax = myplot.axes[0, 0]
        handles, labels = ax.get_legend_handles_labels()
        lgd = ax.legend(handles, labels,
                        loc="upper left",
                        bbox_to_anchor=(1.0, 0.98),  # ncol=3,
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
                y_offset = -0.07
                x_offset = 0.25
                fontsize = 5
                color = "black"
                rotate = rotate
            elif rotate == 90:
                y_offset = -0.04
                x_offset = 0.35
                fontsize = 9
                color = "black"
                rotate = rotate
            add_counts_below_xticks(myplot.axes[0,0], label_counts,
                                    xvar=xvar, count_col="PublicFieldID",
                                    y_offset=y_offset, x_offset=x_offset,
                                    fontsize=fontsize, color=color, rotate=rotate
                                    )

    myplot.figure.savefig(out_image, dpi=300, bbox_inches="tight")  # , bbox_extra_artists=(extra_text,))
    plt.close("all")




def colorblind_distinct_colors(n):
    """
    Returns up to n distinct colors prioritizing colorblind-friendly palette for n<=10,
    then extends with HUSL if n > 10.
    """
    if n <= 0:
        return []
    base = list(sns.color_palette("colorblind", min(n, 10)))
    if n > 10:
        base += list(sns.color_palette("husl", n - 10))
    return base[:n]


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
    #############

    # Dictionary for y-axis labels.
    var_dict = {
        "Yield_Mg": "Yield (Mg ha$^{-1}$)",
        'nue_grain': 'NUE',
    }

    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    REPO_DIR = os.path.dirname(SCRIPT_DIR)

    DATA_FILE = os.path.join(REPO_DIR, "data", "Source_Data.xlsx")
    OUT_DIR = os.path.join(REPO_DIR, "figures")

    os.makedirs(OUT_DIR, exist_ok=True)

    df = pd.read_excel(
        DATA_FILE,
        sheet_name="Historical_NUE"
    )


    ###############################################################################
    # County representation by year
    #################################################################
    outfile = os.path.join(OUT_DIR, "Supp_Fig8b.png")
    df["County, State"] = df["County"] + ", " + df["State"]
    df.sort_values(["County, State"], inplace=True)
    ysz_colors = colorblind_distinct_colors(df["County, State"].nunique())
    df_counts = df.drop_duplicates(subset=["State", "PublicFieldID", "Year"]).groupby(["Year", "County, State"])["PublicFieldID"].count().unstack(fill_value=0)
    ax = df_counts.plot(
        kind="bar",
        stacked=True,
        figsize=(10, 6),
        color=ysz_colors
    )
    ax.legend(
        title="County, State",
        bbox_to_anchor=(1.02, 1),   
        loc="upper left",
    )

    plt.xlabel("Year")
    plt.ylabel("Number of Fields")
    plt.tight_layout()
    plt.savefig(outfile, dpi=300, bbox_inches="tight")
    plt.close()

    ###############################################################################
    # Distribution of uniform N rates
    ###############################################################################
    outfile = os.path.join(OUT_DIR, "Supp_Fig8c.png")
    df_fieldyear_rates = df.drop_duplicates(subset=["State", "PublicFieldID", "Year"])
    df_fieldyear_rates["TAN_kgha"] = df_fieldyear_rates["TAN_lbac"] * 1.121

    plt.figure(figsize=(10, 6))
    sns.histplot(
        data=df_fieldyear_rates,
        x="TAN_kgha",  # your N variable
        bins=15  # adjust as needed
    )
    plt.xlabel("Total N applied (kg N ha$^{-1}$)")
    plt.ylabel("Number of field-years")
    plt.tight_layout()
    plt.savefig(outfile, dpi=300, bbox_inches="tight")
    plt.close()


    # Colorblind-friendly palette used throughout manuscript
    ysz_colors = {
        "Unstable Depression": "#fbb4b9",
        "Unstable Slope": "#f768a1",
        "Unstable Hilltop": "#c51b8a",
        "Low & Stable": "#F0E442",
        "Medium & Stable": "#33a02c",
        "High & Stable": "#0072b2",
    }

    
    df_stable = df.loc[df["Stability Zone"].isin(["Low & Stable", "Medium & Stable", "High & Stable"]), :].copy()
    df_unstable = df.loc[df["Stability Zone"].str.contains("Unstable"), :].copy()

    ###############################################################################
    # Annual NUE and Yield distributions for stable zones
    # Supp Fig 2a (NUE) and Supp Fig 3a (Yield)
    ###############################################################################
    legend_var = "Stability Zone"
    legend_title = "Yield Stability Zone"
    xvar = 'Year'
    xlabel = "Year"
    zero_line = False
    ymin = None
    df_stable.sort_values(by=["Year"], ascending=[True], inplace=True)
    df_count = df_stable.drop_duplicates(subset=["State", "PublicFieldID", xvar]).groupby(xvar, as_index=False)["PublicFieldID"].count()
    legend_loc = "upper left"

    outfile = os.path.join(OUT_DIR, "Supp_Fig2a.png")
    yvar = "nue_grain"
    ylabel = var_dict[yvar]
    catplot(outfile, df_stable, xvar, yvar, xlabel, ylabel,
                    subplot_col=None,
                    legend_col=legend_var, lgd_title="Stability Zone",
                    ysz_colors=ysz_colors, figsize=2.2, subplot_title=None, rotate=90,
                    legend_inside="upper left",
                    kind="box", showfliers=False,
                    linewidth=0.6, legend=True,
                    label_counts=df_count,
                    legend_coord=(0.05, 1.01),
                    hue_order=["Low & Stable", "Medium & Stable", "High & Stable"]
    )

    outfile = os.path.join(OUT_DIR, "Supp_Fig3a.png")
    yvar = "Yield_Mg"
    ylabel = var_dict[yvar]
    catplot(outfile, df_stable, xvar, yvar, xlabel, ylabel,
                    subplot_col=None,
                    legend_col=legend_var, lgd_title="Stability Zone",
                    ysz_colors=ysz_colors, figsize=2.2, subplot_title=None, rotate=90,
                    legend_inside="upper left",
                    kind="box", showfliers=False,
                    linewidth=0.6, legend=True,
                    label_counts=df_count,
                    legend_coord=(0.05, 1.01),
                    hue_order=["Low & Stable", "Medium & Stable", "High & Stable"]

    )

    ###############################################################################
    # Annual NUE and Yield distributions for unstable zones
    # Supp Fig 2b (NUE) and Supp Fig 3b (Yield)
    ################################################################################
    legend_var = "Stability Zone"
    legend_title = "Yield Stability Zone"
    xvar = 'Year'
    xlabel = "Year"
    zero_line = False
    ymin = None
    df_unstable.sort_values(by=["Year"], ascending=[True], inplace=True)
    df_count = df_unstable.drop_duplicates(subset=["State", "PublicFieldID", xvar]).groupby(xvar, as_index=False)["PublicFieldID"].count()
    legend_loc = "upper left"


    outfile = os.path.join(OUT_DIR, "Supp_Fig2b.png")
    yvar = "nue_grain"
    ylabel = var_dict[yvar]
    catplot(outfile, df_unstable, xvar, yvar, xlabel, ylabel,
            subplot_col=None,
            legend_col=legend_var, lgd_title="Stability Zone",
            ysz_colors=ysz_colors, figsize=2.2, subplot_title=None, rotate=90,
            legend_inside="upper left",
            kind="box", showfliers=False,
            linewidth=0.6, legend=True,
            label_counts=df_count,
            legend_coord=(0.05, 1.01),
            hue_order=["Unstable Depression", "Unstable Slope", "Unstable Hilltop"]

            )

    outfile = os.path.join(OUT_DIR, "Supp_Fig3b.png")
    yvar = "Yield_Mg"
    ylabel = var_dict[yvar]
    catplot(outfile, df_unstable, xvar, yvar, xlabel, ylabel,
            subplot_col=None,
            legend_col=legend_var, lgd_title="Stability Zone",
            ysz_colors=ysz_colors, figsize=2.2, subplot_title=None, rotate=90,
            legend_inside="upper left",
            kind="box", showfliers=False,
            linewidth=0.6, legend=True,
            label_counts=df_count,
            legend_coord=(0.05, 1.01),
            hue_order=["Unstable Depression", "Unstable Slope", "Unstable Hilltop"]
            )

    ###############################################################################
    # NUE and Yield distributions for all stability zones
    # Supp Fig 2c (NUE) and Supp Fig 3c (Yield).
    ################################################################################
    xvar = "Stability Zone"
    xlabel = "Stability Zone"
    df_count = df.drop_duplicates(subset=["State", "PublicFieldID", "Stability Zone", "Year"]).groupby("Stability Zone", as_index=False)["PublicFieldID"].count()

    yvar = "nue_grain"
    ylabel = var_dict[yvar]
    out_image = os.path.join(OUT_DIR, "Supp_Fig2c.png")
    catplot(
        out_image, df, xvar, yvar, xlabel, ylabel, subplot_col=None, legend_col=None, lgd_title=None,
        ysz_colors=ysz_colors, label_counts=df_count, figsize=2.2, rotate=None, kind="box", showfliers=False,
        order=["Unstable Depression", "Unstable Slope", "Unstable Hilltop", "Low & Stable", "Medium & Stable", "High & Stable"]
    )

    yvar = "Yield_Mg"
    ylabel = var_dict[yvar]
    out_image = os.path.join(OUT_DIR, "Supp_Fig3c.png")
    catplot(
        out_image, df, xvar, yvar, xlabel, ylabel, subplot_col=None, legend_col=None, lgd_title=None,
        ysz_colors=ysz_colors, label_counts=df_count, figsize=2.2, rotate=None, kind="box", showfliers=False,
        order=["Unstable Depression", "Unstable Slope", "Unstable Hilltop", "Low & Stable", "Medium & Stable", "High & Stable"]
    )
