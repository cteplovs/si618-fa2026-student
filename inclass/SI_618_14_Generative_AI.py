# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = [
#     "marimo==0.24.0",
#     "pandas==3.0.5",
#     "numpy==2.5.2",
#     "matplotlib==3.11.1",
#     "pyarrow==25.0.1",
#     "scipy==1.18.1",
#     "pytest==9.1.1",
# ]
# ///

import marimo

__generated_with = "0.24.0"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def title(mo):
    mo.md(r"""
    # SI 618 - 14: Generative AI as a data tool

    Dr. Chris Teplovs, University of Michigan School of Information

    **Fall 2026** - Session 25 (Wed Dec 2)

    Copyright (c) 2026. This notebook may not be shared outside of the course
    without permission. Notebook version 2026.12.01.1.CT

    ---

    ## Reading

    Chapters 10 and 11 of Bruce, Bruce and Gedeck, *AI-Assisted Statistics for Data
    Scientists*, 3rd ed., as posted on Canvas.

    ### Today you will be able to

    - Break an LLM's description of a plot into separate claims, and say which of them can be
      checked against the data and which cannot
    - Check a claim about where the data are concentrated, about a relationship between two
      columns and about a difference between groups, with quantiles, correlations, binned medians
      and group medians
    - Say which rows a plot leaves out, and whether a description of the plot accounts for them

    ### The main idea

    An LLM describes a plot from the image, not from the data, so each claim in its description
    is something to check against the data before it is reported. Some claims can be checked with
    a line or two of code, and others, such as claims about causes or about the programs a plot
    leaves out, cannot be checked from the plot at all.

    ### Timing

    | Part | Minutes |
    |---|---:|
    | A description as a set of claims | 4 |
    | Checking where the data are | 4 |
    | Checking a relationship and a difference between groups | 4 |
    | The rows a plot leaves out | 3 |
    | Today's question | 35 |
    | After the question: the room's results | 10 |
    """)
    return


@app.cell
def imports():
    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd

    return mo, np, pd, plt


@app.cell(hide_code=True)
def hidden_code_note(mo):
    mo.md(r"""
    ### Hidden and visible code, and the code on its own

    The code you need to follow today's analysis is visible. Code that only draws a chart, loads a
    file or defines a helper function is hidden, and you see only its output. You are welcome to
    reveal any of it. To show or hide one cell's code, click the cell and press Ctrl+H (⌘H on a
    Mac), or hover over the cell, open its menu with the **⋯** button, and choose
    **Show code**. To show all of it at once, open the command palette with
    Ctrl+K (⌘K on a Mac) and choose **Show all code**. The notebook is also a plain Python file, so
    you can read every cell by opening `SI_618_14_Generative_AI.py` in any text editor.

    The teaching ends with a section headed *The code on its own*, which uses only pandas and
    matplotlib, and which saves a plot as an image and runs the checks from the teaching without
    any controls, so that you can copy it into your project or another notebook.
    """)
    return


@app.cell(hide_code=True)
def data_intro(mo):
    mo.md(r"""
    ---
    ## The data

    The data are the College Scorecard's bachelor's degree programs. Each row is one field of study at one institution. The columns you can plot today are listed
    below, and many of them are empty for most programs, because the Department of Education does
    not publish the debt or earnings of a program with too few graduates.
    """)
    return


@app.cell
def load_data(pd):
    DATA_URL = "https://raw.githubusercontent.com/umsi-data-science/data/main/"
    degrees = pd.read_parquet(DATA_URL + "college_scorecard_bachelors.parquet")
    degrees.shape
    return (degrees,)


@app.cell(hide_code=True)
def columns(degrees, mo, pd):
    # The columns a plot can use, with the labels the plots give them.
    COLUMNS = {
        "debt_median": "Median debt at graduation (dollars)",
        "earn_median_1yr": "Median earnings 1 year after graduating (dollars)",
        "earn_median_4yr": "Median earnings 4 years after graduating (dollars)",
        "earn_median_male_1yr": "Median earnings of men, 1 year after (dollars)",
        "earn_median_notmale_1yr": "Median earnings of graduates who are not men, 1 year after (dollars)",
        "earn_median_pell_1yr": "Median earnings of Pell grant recipients, 1 year after (dollars)",
        "earn_median_nopell_1yr": "Median earnings of graduates without a Pell grant, 1 year after (dollars)",
        "n_awards": "Degrees awarded",
    }
    # Okabe and Ito's colours, which stay distinct for the common forms of colour blindness.
    CONTROL_COLOURS = {"Public": "#0072B2", "Private, nonprofit": "#009E73",
                       "Private, for-profit": "#D55E00"}
    mo.ui.table(pd.DataFrame({"column": list(COLUMNS),
                              "label on a plot": list(COLUMNS.values()),
                              "programs with a value": [int(degrees[c].notna().sum())
                                                        for c in COLUMNS]}),
                selection=None, show_column_summaries=False)
    return COLUMNS, CONTROL_COLOURS


@app.cell(hide_code=True)
def plot_helpers(COLUMNS, CONTROL_COLOURS, np, plt):
    from io import BytesIO as _BytesIO


    def plotted_rows(data, kind, x, y, group):
        """The rows a plot of this kind can show: those with a value in every column it uses."""
        used = {"histogram": [x], "box": [y]}.get(kind, [x, y])
        if group is not None or kind == "box":
            used = used + ["control"]
        return data.dropna(subset=used)


    def draw_plot(data, kind, x, y, group):
        """Draw a scatter plot, hexbin plot, histogram or box plot of the rows in `data`."""
        fig, ax = plt.subplots(figsize=(8, 5.5))
        if kind == "scatter":
            if group is None:
                ax.scatter(data[x], data[y], s=4, alpha=0.3, color="#0072B2")
            else:
                for name, colour in CONTROL_COLOURS.items():
                    part = data[data["control"] == name]
                    ax.scatter(part[x], part[y], s=4, alpha=0.3, color=colour, label=name)
                ax.legend(markerscale=4)
            ax.set_xlabel(COLUMNS[x])
            ax.set_ylabel(COLUMNS[y])
        elif kind == "hexbin":
            hb = ax.hexbin(data[x], data[y], gridsize=40, cmap="Blues", mincnt=1)
            fig.colorbar(hb, ax=ax, label="Programs")
            ax.set_xlabel(COLUMNS[x])
            ax.set_ylabel(COLUMNS[y])
        elif kind == "histogram":
            bins = np.linspace(data[x].min(), data[x].max(), 50)
            if group is None:
                ax.hist(data[x], bins=bins, color="#0072B2")
            else:
                for name, colour in CONTROL_COLOURS.items():
                    ax.hist(data.loc[data["control"] == name, x], bins=bins, alpha=0.5,
                            color=colour, label=name)
                ax.legend()
            ax.set_xlabel(COLUMNS[x])
            ax.set_ylabel("Programs")
        elif kind == "box":
            names = list(CONTROL_COLOURS)
            ax.boxplot([data.loc[data["control"] == n, y] for n in names], tick_labels=names)
            ax.set_ylabel(COLUMNS[y])
        ax.set_title(f"{len(data):,} bachelor's degree programs, College Scorecard")
        fig.tight_layout()
        return fig


    def png_bytes(fig):
        """The figure as a PNG image, to give to an LLM."""
        buffer = _BytesIO()
        fig.savefig(buffer, format="png", dpi=150)
        return buffer.getvalue()

    return draw_plot, plotted_rows, png_bytes


@app.cell(hide_code=True)
def claims_intro(mo):
    mo.md(r"""
    ---
    ## A description as a set of claims

    Chapter 11 shows ChatGPT describing a hexbin plot of house values and placing the densest part
    of it in the wrong range, and a second version of ChatGPT returning to a wrong range after it
    was asked what it had missed.
    The plot below is the same kind of plot of today's data, with each program's median debt
    against its graduates' median earnings one year later. In class we will give it to an LLM,
    ask it to describe the main pattern, and paste its description into the box below it.

    A description of a plot is easier to check once it is split into separate claims, and most
    claims about a plot are of one of the kinds in the table below.

    | Kind of claim | Example | How to check it |
    |---|---|---|
    | Where the data are concentrated | Most programs fall between two values | The share of rows in that range |
    | A relationship between two columns | Earnings rise with debt | A correlation, and the median of one column within bands of the other |
    | A difference between groups | For-profit programs leave graduates with more debt | The median of the column in each group |
    | A cause | Larger debts reflect more expensive programs | Not from these columns |
    | Something about the rows the plot shows | These are typical programs | Count and compare the rows that are in the plot with those that are not |
    """)
    return


@app.cell
def demo_plot(degrees, draw_plot, mo, plotted_rows, png_bytes):
    demo_programs = plotted_rows(degrees, "hexbin", "debt_median", "earn_median_1yr", None)
    demo_figure = draw_plot(demo_programs, "hexbin", "debt_median", "earn_median_1yr", None)
    mo.vstack([demo_figure,
               mo.download(data=png_bytes(demo_figure), filename="demo_plot.png",
                           mimetype="image/png", label="Download the plot as an image")])
    return (demo_programs,)


@app.cell
def demo_description(mo):
    # In class, the LLM's description is pasted here. Text typed into this box is not saved
    # in the notebook's file.
    demo_text = mo.ui.text_area(placeholder="Paste the LLM's description here", full_width=True,
                                rows=8)
    demo_text
    return


@app.cell(hide_code=True)
def where_intro(mo):
    mo.md(r"""
    ---
    ## Checking where the data are

    A claim that most programs fall in some range can be checked by computing the share of the
    plotted rows that are in it. Set the two sliders to the ranges in the LLM's description, and
    the box drawn on the plot and the share below it will follow.
    """)
    return


@app.cell
def check_helpers(pd):
    def share_between(data, column, low, high):
        """The share of rows whose value in `column` is between `low` and `high`."""
        return data[column].between(low, high).mean()


    def correlations(data, x, y):
        """Pearson's and Spearman's correlations between two columns."""
        return pd.Series({"Pearson": data[x].corr(data[y]),
                          "Spearman": data[x].corr(data[y], method="spearman")}).round(3)


    def binned_medians(data, x, y, bins=10):
        """The median of `y` in each tenth of the rows, with the rows ordered by `x`."""
        bands = pd.qcut(data[x], bins, duplicates="drop")
        return data.groupby(bands, observed=True)[y].agg(["count", "median"]).round(0)


    def group_medians(data, column, by="control"):
        """The number of rows and the median of `column` in each group."""
        return data.groupby(by)[column].agg(["count", "median"]).round(0)

    return binned_medians, correlations, group_medians, share_between


@app.cell
def where_controls(mo):
    debt_range = mo.ui.range_slider(start=0, stop=60_000, step=1_000, value=[15_000, 30_000],
                                    label="Debt range", full_width=True)
    earn_range = mo.ui.range_slider(start=0, stop=180_000, step=5_000, value=[30_000, 50_000],
                                    label="Earnings range", full_width=True)
    mo.vstack([debt_range, earn_range])
    return debt_range, earn_range


@app.cell
def where_check(debt_range, demo_programs, earn_range, mo, plt, share_between):
    _inside = (demo_programs["debt_median"].between(*debt_range.value)
               & demo_programs["earn_median_1yr"].between(*earn_range.value))
    _fig, _ax = plt.subplots(figsize=(8, 5))
    _ax.hexbin(demo_programs["debt_median"], demo_programs["earn_median_1yr"], gridsize=40,
               cmap="Blues", mincnt=1)
    _ax.add_patch(plt.Rectangle((debt_range.value[0], earn_range.value[0]),
                                debt_range.value[1] - debt_range.value[0],
                                earn_range.value[1] - earn_range.value[0],
                                fill=False, edgecolor="#D55E00", linewidth=2))
    _ax.set_xlabel("Median debt at graduation (dollars)")
    _ax.set_ylabel("Median earnings 1 year after graduating (dollars)")
    _fig.tight_layout()
    mo.vstack([_fig, mo.md(
        f"Of the {len(demo_programs):,} programs in the plot, "
        f"{share_between(demo_programs, 'debt_median', *debt_range.value):.0%} have a median debt "
        f"in the debt range, "
        f"{share_between(demo_programs, 'earn_median_1yr', *earn_range.value):.0%} have median "
        f"earnings in the earnings range, and {_inside.mean():.0%} are inside the box.")])
    return


@app.cell(hide_code=True)
def relation_intro(mo):
    mo.md(r"""
    ---
    ## Checking a relationship and a difference between groups

    A claim that one column rises with another can be checked with a correlation, but a single
    correlation can hide a relationship that holds in part of the range, so the median of one
    column within bands of the other is worth computing as well. The table below shows the median
    earnings in each tenth of the programs, with the programs ordered by their median debt.
    """)
    return


@app.cell
def relation_check(correlations, demo_programs):
    correlations(demo_programs, "debt_median", "earn_median_1yr")
    return


@app.cell
def relation_bands(binned_medians, demo_programs):
    binned_medians(demo_programs, "debt_median", "earn_median_1yr")
    return


@app.cell(hide_code=True)
def group_intro(mo):
    mo.md(r"""
    A claim about a difference between groups can be checked with the median of the column in
    each group, together with the number of rows in each, since a difference between two small
    groups is easier to produce by chance than one between two large ones.
    """)
    return


@app.cell
def group_check(demo_programs, group_medians):
    group_medians(demo_programs, "debt_median")
    return


@app.cell(hide_code=True)
def omitted_intro(mo):
    mo.md(r"""
    ---
    ## The rows a plot leaves out

    A plot shows only the rows with a value in every column it uses, and the image an LLM is given
    contains nothing about which rows those are. We can count them, and compare the programs in
    the plot with the rest on a column that every program has, such as the number of degrees it
    awarded.
    """)
    return


@app.cell
def omitted_check(degrees, demo_programs, pd):
    _in_plot = degrees.index.isin(demo_programs.index)
    pd.DataFrame({
        "programs": pd.Series(_in_plot).value_counts(),
        "median degrees awarded": degrees.groupby(_in_plot)["n_awards"].median(),
    }).rename(index={True: "in the plot", False: "not in the plot"})
    return


@app.cell(hide_code=True)
def code_intro(mo):
    mo.md(r"""
    ### The code on its own

    The code below makes a scatter plot of two columns, saves it as an image to give to an LLM,
    and checks where the rows in the plot are concentrated, how the two columns are related, and
    how many rows the plot leaves out. It starts from a data frame `data`
    and the names of two of its columns.
    """)
    return


@app.cell
def code_alone(degrees):
    def _code_alone(data, x, y, filename="plot.png"):
        import matplotlib.pyplot as plt
        import pandas as pd

        rows = data.dropna(subset=[x, y])
        fig, ax = plt.subplots()
        ax.scatter(rows[x], rows[y], s=4, alpha=0.3)
        ax.set_xlabel(x)
        ax.set_ylabel(y)
        if filename is not None:
            fig.savefig(filename, dpi=150)

        return {
            "share with x between its quartiles": rows[x].between(*rows[x].quantile([0.25, 0.75])).mean(),
            "Spearman correlation": rows[x].corr(rows[y], method="spearman"),
            "median y by tenth of x": rows.groupby(pd.qcut(rows[x], 10, duplicates="drop"),
                                                   observed=True)[y].median(),
            "rows in the plot": len(rows),
            "rows left out": len(data) - len(rows),
        }


    # Here the plot is not saved; give `filename` a name such as "plot.png" to save it.
    _code_alone(degrees, "debt_median", "earn_median_4yr", filename=None)
    return


@app.cell(hide_code=True)
def question(mo):
    mo.md(r"""
    ---
    ## Today's question

    **A university's communications office plans to have an LLM write the descriptions of the
    plots in its reports on graduates' debt and earnings. How far can an LLM's description of the
    main pattern in a plot of these data be relied on? You will make one plot, have an LLM
    describe it, and check its claims before you decide.**

    You can use any chat LLM that accepts an image, including a free one. Your answer rests on a
    single plot and a single description, so it is worth choosing a plot whose pattern is not
    obvious at a glance.

    In Step 1 you will choose your plot, in Step 2 make it and save it as an image, and in Step 3
    record the LLM's description. In Step 4 you will check its claims, and in Step 5 you will
    write your answer.
    """)
    return


@app.cell
def step1_choose():
    # Step 1: choose your plot by editing the four lines below, then save the notebook, so that
    # your choice is in the file you upload. Use the column names from the table under The data.
    my_kind = "scatter"         # "scatter", "hexbin", "histogram" or "box"
    my_x = "debt_median"        # the column across the bottom; a box plot does not use it
    my_y = "earn_median_4yr"    # the column up the side; a histogram does not use it
    my_group = "control"        # "control" to colour or split the programs by control, or None
    return my_group, my_kind, my_x, my_y


@app.cell
def step2_plot(
    COLUMNS,
    degrees,
    draw_plot,
    mo,
    my_group,
    my_kind,
    my_x,
    my_y,
    plotted_rows,
    png_bytes,
):
    # Step 2: run this cell to make your plot, then download it and give the image to your LLM.
    mo.stop(my_kind not in ("scatter", "hexbin", "histogram", "box"),
            mo.md("`my_kind` should be `\"scatter\"`, `\"hexbin\"`, `\"histogram\"` or `\"box\"`."))
    mo.stop(my_kind != "box" and my_x not in COLUMNS,
            mo.md("`my_x` should be one of the column names in the table under *The data*."))
    mo.stop(my_kind != "histogram" and my_y not in COLUMNS,
            mo.md("`my_y` should be one of the column names in the table under *The data*."))
    mo.stop(my_group not in (None, "control"), mo.md("`my_group` should be `\"control\"` or `None`."))
    my_programs = plotted_rows(degrees, my_kind, my_x, my_y, my_group)
    my_figure = draw_plot(my_programs, my_kind, my_x, my_y, my_group)
    mo.vstack([my_figure,
               mo.download(data=png_bytes(my_figure), filename="my_plot.png",
                           mimetype="image/png", label="Download your plot as an image")])
    return (my_programs,)


@app.cell(hide_code=True)
def step3_intro(mo):
    mo.md(r"""
    ### Step 3: the LLM's description

    Give your plot to an LLM and ask it to describe the main pattern. Then replace the three
    placeholder lines in the cell below with the name of the LLM, the prompt you gave it, and its
    description, pasted in full. The cell is markdown, so what you paste there is saved in the
    notebook's file.
    """)
    return


@app.cell
def step3_description(mo):
    mo.md(r"""
    *Replace this line with the name of the LLM you used.*

    *Replace this line with the prompt you gave it.*

    *Replace this line with its description, pasted in full.*
    """)
    return


@app.cell(hide_code=True)
def step4_intro(mo):
    mo.md(r"""
    ### Step 4: check its claims

    Split the description into separate claims, and check as many as you can in the three cells
    below, one claim to a cell. The rows in your plot are in `my_programs`, and the functions from
    the teaching, `share_between`, `correlations`, `binned_medians` and `group_medians`, take it as
    their first argument. Start the name of anything you create in these cells with an
    underscore, such as `_share`, so that the three cells do not clash. You can add cells if you
    check more than three claims. If a claim cannot be checked from these data, say so in a
    comment rather than leaving it out.
    """)
    return


@app.cell
def step4_check1(my_programs):
    # Claim 1, copied from the description:
    # Your check:
    my_programs.shape
    return


@app.cell
def step4_check2(my_programs):
    # Claim 2, copied from the description:
    # Your check:
    my_programs.shape
    return


@app.cell
def step4_check3(my_programs):
    # Claim 3, copied from the description:
    # Your check:
    my_programs.shape
    return


@app.cell(hide_code=True)
def step5_intro(mo):
    mo.md(r"""
    ### Step 5: your answer

    Write your answer in the cell under each prompt, replacing the placeholder text, in your own
    words and with the numbers from your own checks. Then save the notebook and upload your copy
    of `SI_618_14_Generative_AI.py` to *In-class 14* on Canvas before the end of class.
    """)
    return


@app.cell(hide_code=True)
def step5_prompt_claims(mo):
    mo.md(r"""
    **Your plot, and which of the LLM's claims about it held up when you checked them, with the numbers from your checks**
    """)
    return


@app.cell
def step5_answer_claims(mo):
    mo.md(r"""
    *Replace this line with your answer.*
    """)
    return


@app.cell(hide_code=True)
def step5_prompt_unchecked(mo):
    mo.md(r"""
    **The claims you could not check from these data, and what the description said, or did not say, about the programs your plot leaves out**
    """)
    return


@app.cell
def step5_answer_unchecked(mo):
    mo.md(r"""
    *Replace this line with your answer.*
    """)
    return


@app.cell(hide_code=True)
def step5_prompt_office(mo):
    mo.md(r"""
    **What you would tell the communications office about relying on an LLM's descriptions of these plots**
    """)
    return


@app.cell
def step5_answer_office(mo):
    mo.md(r"""
    *Replace this line with your answer.*
    """)
    return


@app.cell(hide_code=True)
def step5_prompt_limitation(mo):
    mo.md(r"""
    **One limitation of your answer**
    """)
    return


@app.cell
def step5_answer_limitation(mo):
    mo.md(r"""
    *Replace this line with your answer.*
    """)
    return


@app.cell(hide_code=True)
def after_intro(mo):
    mo.md(r"""
    ---
    ## After the question: the room's results

    The tables below are for the discussion after the question. The first shows the correlation
    between debt and earnings one year after graduating within each kind of institution, and the
    second shows the median debt and earnings of the fields with at least 100 programs in the demo
    plot, from the lowest median earnings to the highest.
    """)
    return


@app.cell
def after_within(correlations, demo_programs, pd):
    pd.DataFrame({_name: correlations(_part, "debt_median", "earn_median_1yr")
                  for _name, _part in demo_programs.groupby("control")}).T
    return


@app.cell
def after_fields(demo_programs):
    (demo_programs.groupby("field")
     .agg(programs=("field", "size"), debt=("debt_median", "median"),
          earnings=("earn_median_1yr", "median"))
     .query("programs >= 100").sort_values("earnings").round(0))
    return


if __name__ == "__main__":
    app.run()
