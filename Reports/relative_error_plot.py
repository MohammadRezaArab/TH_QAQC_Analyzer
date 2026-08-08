from Reports.chart_style import (
    COLOR_ACCEPTABLE,
    COLOR_FAIL,
    COLOR_EDGE,
    BAR_ALPHA,
    BAR_EDGE_WIDTH,
    FAIL_LINE_WIDTH,
    TEXT_ALPHA,
    apply_common_axes_style,
    add_footer,
    save_figure
)
from pathlib import Path
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import pandas as pd

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt


def prepare_relative_error_plot_data(
    duplicate_summary: pd.DataFrame,
    value_column: str = 'Mean RPD %'
) -> pd.DataFrame:
    if duplicate_summary.empty:
        return pd.DataFrame(columns=['Element', value_column])

    required_columns = ['Element', value_column]

    missing_columns = [
        col for col in required_columns
        if col not in duplicate_summary.columns
    ]

    if missing_columns:
        raise ValueError(
            'Missing required columns for relative error plot: '
            + ', '.join(missing_columns)
        )

    plot_df = duplicate_summary[['Element', value_column]].copy()

    plot_df[value_column] = pd.to_numeric(
        plot_df[value_column],
        errors='coerce'
    )

    plot_df = plot_df[
        plot_df['Element'].notna()
        & plot_df[value_column].notna()
    ].copy()

    plot_df = plot_df.sort_values(
        by=value_column,
        ascending=False
    ).reset_index(drop=True)

    return plot_df


def export_relative_error_plot(
    output: dict,
    output_path: str,
    value_column: str = 'Mean RPD %',
    threshold_percent: float = 10.0
) -> dict:
    duplicate_summary = output.get('duplicate_summary', pd.DataFrame())

    plot_df = prepare_relative_error_plot_data(
        duplicate_summary=duplicate_summary,
        value_column=value_column
    )

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    if plot_df.empty:
        return {
            'Plot Type': 'Relative Error Plot',
            'Chart Style': 'Ranked Bar Chart',
            'Plot Created': False,
            'Plot Path': '',
            'Value Column': value_column,
            'Threshold %': threshold_percent,
            'Plotted Elements': 0,
            'Reason': 'No valid Mean RPD % values available for plotting'
        }

    elements = plot_df['Element'].astype(str).tolist()
    values = plot_df[value_column].tolist()

    element_count = len(elements)
    use_horizontal_layout = element_count > 8

    chart_style = (
        'Ranked Horizontal Bar Chart'
        if use_horizontal_layout
        else 'Ranked Vertical Bar Chart'
    )

    bar_colors = [
        COLOR_FAIL if value > threshold_percent else COLOR_ACCEPTABLE
        for value in values
    ]

    failed_elements = int(
        (plot_df[value_column] > threshold_percent).sum()
    )

    max_value = max(values) if values else 0

    if use_horizontal_layout:
        fig_width = 11.5
        fig_height = min(
            max(6.0, element_count * 0.42),
            22.0
        )

        fig, ax = plt.subplots(figsize=(fig_width, fig_height))

        y_positions = list(range(len(elements)))

        bars = ax.barh(
            y_positions,
            values,
            color=bar_colors,
            alpha=BAR_ALPHA,
            edgecolor=COLOR_EDGE,
            linewidth=BAR_EDGE_WIDTH
        )

        ax.axvline(
            x=threshold_percent,
            color=COLOR_FAIL,
            linestyle='--',
            linewidth=FAIL_LINE_WIDTH,
            label=f'{threshold_percent:.0f}% threshold'
        )

        label_offset = max(max_value * 0.01, 0.15)

        for bar, value in zip(bars, values):
            ax.text(
                bar.get_width() + label_offset,
                bar.get_y() + bar.get_height() / 2,
                f'{value:.1f}',
                ha='left',
                va='center',
                fontsize=8,
                alpha=TEXT_ALPHA
            )

        x_max = max(
            max_value * 1.18,
            threshold_percent * 1.35,
            1
        )

        ax.set_xlim(0, x_max)

        ax.set_yticks(y_positions)
        ax.set_yticklabels(
            elements,
            fontsize=8 if element_count <= 20 else 7
        )
        ax.invert_yaxis()

        ax.set_xlabel(value_column)
        ax.set_ylabel('Elements')
        ax.set_title('Ranked Bar Chart of Mean RPD % by Element')

        apply_common_axes_style(
            ax=ax,
            grid_axis='x',
            grid_which='major'
        )

    else:
        fig, ax = plt.subplots(figsize=(12, 5.5))

        x_positions = list(range(len(elements)))

        bars = ax.bar(
            x_positions,
            values,
            color=bar_colors,
            alpha=BAR_ALPHA,
            edgecolor=COLOR_EDGE,
            linewidth=BAR_EDGE_WIDTH
        )

        ax.axhline(
            y=threshold_percent,
            color=COLOR_FAIL,
            linestyle='--',
            linewidth=FAIL_LINE_WIDTH,
            label=f'{threshold_percent:.0f}% threshold'
        )

        for bar, value in zip(bars, values):
            offset = max(max_value * 0.015, 0.15)

            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + offset,
                f'{value:.1f}',
                ha='center',
                va='bottom',
                fontsize=8,
                alpha=TEXT_ALPHA
            )

        y_max = max(
            max_value * 1.25,
            threshold_percent * 1.4,
            1
        )

        ax.set_ylim(0, y_max)

        ax.set_xticks(x_positions)
        ax.set_xticklabels(
            elements,
            rotation=60,
            ha='right'
        )

        ax.set_xlabel('Elements')
        ax.set_ylabel(value_column)
        ax.set_title('Ranked Bar Chart of Mean RPD % by Element')

        apply_common_axes_style(
            ax=ax,
            grid_axis='y',
            grid_which='major'
        )

    legend_handles = [
        Patch(
            facecolor=COLOR_ACCEPTABLE,
            edgecolor=COLOR_EDGE,
            alpha=BAR_ALPHA,
            label=f'Acceptable (≤ {threshold_percent:.0f}%)'
        ),
        Patch(
            facecolor=COLOR_FAIL,
            edgecolor=COLOR_EDGE,
            alpha=BAR_ALPHA,
            label=f'Above threshold (> {threshold_percent:.0f}%)'
        ),
        Line2D(
            [0],
            [0],
            color=COLOR_FAIL,
            linestyle='--',
            linewidth=FAIL_LINE_WIDTH,
            label=f'{threshold_percent:.0f}% threshold'
        )
    ]

    ax.legend(handles=legend_handles, loc='best')

    footer = (
        'Bars are ranked from highest to lowest Mean RPD %. '
        'Values are calculated from valid duplicate pairs only. '
        'Censored, missing, and non-numeric pairs are excluded.'
    )

    add_footer(
        fig=fig,
        text=footer,
        y_position=0.01,
        fontsize=8
    )

    save_figure(
        fig=fig,
        output_path=str(output_file),
        tight_rect=[0, 0.08, 1, 1]
    )

    failed_elements = int((plot_df[value_column] > threshold_percent).sum())

    return {
        'Plot Type': 'Relative Error Plot',
        'Chart Style': chart_style,
        'Plot Created': True,
        'Plot Path': str(output_file),
        'Value Column': value_column,
        'Threshold %': threshold_percent,
        'Plotted Elements': int(len(plot_df)),
        'Elements Above Threshold': failed_elements,
        'Reason': ''
    }