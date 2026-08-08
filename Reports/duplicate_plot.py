from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt

from Reports.chart_style import (
    TH_ZONE_COLORS,
    TH_ZONE_MARKERS,
    COLOR_WARNING,
    COLOR_FAIL,
    COLOR_NEUTRAL_DARK,
    COLOR_EDGE,
    SCATTER_ALPHA,
    TEXT_ALPHA,
    SCATTER_EDGE_WIDTH,
    MARKER_SIZE_TH,
    REFERENCE_LINE_WIDTH,
    WARNING_LINE_WIDTH,
    FAIL_LINE_WIDTH,
    apply_common_axes_style,
    add_footer,
    save_figure
)


PERCENTILE_Z = {
    90: 1.6448536269514722,
    99: 2.5758293035489004
}


TH_ZONE_LABELS = {
    'Inside 90%': 'Inside 90% limit',
    'Between 90% and 99%': 'Between 90% and 99%',
    'Outside 99%': 'Outside 99% limit'
}


def build_precision_coefficient(precision_percent: float, percentile: int) -> float:
    precision_fraction = precision_percent / 100
    z_value = PERCENTILE_Z[percentile]
    return z_value * np.sqrt(2) * precision_fraction


def build_precision_line(x_values, precision_percent: float, percentile: int):
    coefficient = build_precision_coefficient(
        precision_percent=precision_percent,
        percentile=percentile
    )
    return coefficient * x_values


def floor_log10(value: float) -> int:
    return int(np.floor(np.log10(value)))


def ceil_log10(value: float) -> int:
    return int(np.ceil(np.log10(value)))


def classify_th_zones(
    plot_df: pd.DataFrame,
    classification_precision: float = 10.0
) -> pd.DataFrame:
    result_df = plot_df.copy()

    coefficient_90 = build_precision_coefficient(
        precision_percent=classification_precision,
        percentile=90
    )

    coefficient_99 = build_precision_coefficient(
        precision_percent=classification_precision,
        percentile=99
    )

    result_df['TH 90% Limit'] = coefficient_90 * result_df['Mean']
    result_df['TH 99% Limit'] = coefficient_99 * result_df['Mean']

    result_df['TH Ratio To 90% Limit'] = (
        result_df['Absolute Difference'] / result_df['TH 90% Limit']
    )

    result_df['TH Ratio To 99% Limit'] = (
        result_df['Absolute Difference'] / result_df['TH 99% Limit']
    )

    result_df['TH Zone'] = 'Outside 99%'

    inside_90_mask = (
        result_df['Absolute Difference'] <= result_df['TH 90% Limit']
    )

    between_90_99_mask = (
        (result_df['Absolute Difference'] > result_df['TH 90% Limit'])
        & (result_df['Absolute Difference'] <= result_df['TH 99% Limit'])
    )

    result_df.loc[inside_90_mask, 'TH Zone'] = 'Inside 90%'
    result_df.loc[between_90_99_mask, 'TH Zone'] = 'Between 90% and 99%'

    return result_df


def prepare_plot_data(
    duplicate_results: pd.DataFrame,
    element: str,
    classification_precision: float = 10.0
):
    element_df = duplicate_results[duplicate_results['Element'] == element].copy()

    valid_status_df = element_df[element_df['Status'].isin(['Pass', 'Fail'])].copy()

    valid_status_df['Mean'] = pd.to_numeric(
        valid_status_df['Mean'],
        errors='coerce'
    )

    valid_status_df['Absolute Difference'] = pd.to_numeric(
        valid_status_df['Absolute Difference'],
        errors='coerce'
    )

    zero_difference_count = int(
        (
            valid_status_df['Mean'].notna()
            & valid_status_df['Absolute Difference'].notna()
            & (valid_status_df['Mean'] > 0)
            & (valid_status_df['Absolute Difference'] == 0)
        ).sum()
    )

    plot_df = valid_status_df[
        valid_status_df['Mean'].notna()
        & valid_status_df['Absolute Difference'].notna()
        & (valid_status_df['Mean'] > 0)
        & (valid_status_df['Absolute Difference'] > 0)
    ].copy()

    invalid_plot_count = len(valid_status_df) - len(plot_df) - zero_difference_count

    if not plot_df.empty:
        plot_df = classify_th_zones(
            plot_df=plot_df,
            classification_precision=classification_precision
        )

    return plot_df, zero_difference_count, invalid_plot_count


def compute_auto_axis_limits(
    x_values,
    y_values,
    anchor_precision: float = 10,
    anchor_percentile: int = 90,
    min_half_span_decades: int = 2
):
    x_values = np.asarray(x_values, dtype=float)
    y_values = np.asarray(y_values, dtype=float)

    x_values = x_values[np.isfinite(x_values) & (x_values > 0)]
    y_values = y_values[np.isfinite(y_values) & (y_values > 0)]

    if x_values.size == 0 or y_values.size == 0:
        raise ValueError('No positive values available for log-log axis limits.')

    x_min_data = x_values.min()
    x_max_data = x_values.max()

    y_min_data = y_values.min()
    y_max_data = y_values.max()

    anchor_coefficient = build_precision_coefficient(
        precision_percent=anchor_precision,
        percentile=anchor_percentile
    )

    x_center_log = (np.log10(x_min_data) + np.log10(x_max_data)) / 2
    x_center = 10 ** x_center_log

    y_center = anchor_coefficient * x_center
    y_center_log = np.log10(y_center)

    x_data_logs = np.log10(x_values)
    y_data_logs = np.log10(y_values)

    x_deviation = np.max(np.abs(x_data_logs - x_center_log))
    y_deviation = np.max(np.abs(y_data_logs - y_center_log))

    half_span = int(np.ceil(max(x_deviation, y_deviation)))
    half_span = max(half_span, min_half_span_decades)

    x_min = 10 ** np.floor(x_center_log - half_span)
    x_max = 10 ** np.ceil(x_center_log + half_span)

    y_min = 10 ** np.floor(y_center_log - half_span)
    y_max = 10 ** np.ceil(y_center_log + half_span)

    if x_min >= x_min_data:
        x_min = 10 ** (floor_log10(x_min_data) - 1)

    if x_max <= x_max_data:
        x_max = 10 ** (ceil_log10(x_max_data) + 1)

    if y_min >= y_min_data:
        y_min = 10 ** (floor_log10(y_min_data) - 1)

    if y_max <= y_max_data:
        y_max = 10 ** (ceil_log10(y_max_data) + 1)

    return {
        'x_min': x_min,
        'x_max': x_max,
        'y_min': y_min,
        'y_max': y_max,
        'x_center': x_center,
        'y_center': y_center,
        'anchor_precision': anchor_precision,
        'anchor_percentile': anchor_percentile,
        'half_span_decades': half_span
    }


def get_precision_line_style(
    precision: float,
    percentile: int,
    classification_precision: float
) -> dict:
    if precision == classification_precision and percentile == 90:
        return {
            'color': COLOR_WARNING,
            'linewidth': WARNING_LINE_WIDTH,
            'alpha': 0.88
        }

    if precision == classification_precision and percentile == 99:
        return {
            'color': COLOR_FAIL,
            'linewidth': FAIL_LINE_WIDTH,
            'alpha': 0.90
        }

    return {
        'color': COLOR_NEUTRAL_DARK,
        'linewidth': REFERENCE_LINE_WIDTH,
        'alpha': 0.45
    }


def build_annotation_label(row: pd.Series) -> str:
    sample_id = str(row.get('Sample ID', '')).strip()
    duplicate_id = str(row.get('Duplicate ID', '')).strip()

    if sample_id and duplicate_id:
        return f'{sample_id}/{duplicate_id}'

    if sample_id:
        return sample_id

    if duplicate_id:
        return duplicate_id

    return ''



def annotate_outside_99_points(
    ax,
    plot_df: pd.DataFrame,
    max_annotations: int = 8
) -> int:
    """
    Annotate the most severe Outside 99% points on a Thompson & Howarth plot.

    Labels are intentionally limited and spaced in log space to keep the plot
    readable when many critical duplicate pairs exist.
    """
    outside_df = plot_df[
        plot_df['TH Zone'] == 'Outside 99%'
    ].copy()

    if outside_df.empty:
        return 0

    outside_df = outside_df.sort_values(
        by='TH Ratio To 99% Limit',
        ascending=False
    )

    annotation_offsets = [
        (6, 6),
        (6, -8),
        (-34, 8),
        (-34, -10),
        (10, 2),
        (2, 10),
        (-42, 2),
        (2, -14),
    ]

    placed_log_points = []
    annotation_count = 0

    for _, row in outside_df.iterrows():
        if annotation_count >= max_annotations:
            break

        label = build_annotation_label(row)

        if not label:
            continue

        x_value = float(row['Mean'])
        y_value = float(row['Absolute Difference'])

        if x_value <= 0 or y_value <= 0:
            continue

        x_log = np.log10(x_value)
        y_log = np.log10(y_value)

        too_close_to_existing_label = any(
            abs(x_log - placed_x) < 0.07
            and abs(y_log - placed_y) < 0.07
            for placed_x, placed_y in placed_log_points
        )

        if too_close_to_existing_label:
            continue

        dx, dy = annotation_offsets[
            annotation_count % len(annotation_offsets)
        ]

        ax.annotate(
            label,
            xy=(x_value, y_value),
            xytext=(dx, dy),
            textcoords='offset points',
            fontsize=7,
            alpha=TEXT_ALPHA,
            arrowprops={
                'arrowstyle': '-',
                'linewidth': 0.4,
                'alpha': 0.45
            }
        )

        placed_log_points.append((x_log, y_log))
        annotation_count += 1

    return annotation_count

def plot_thompson_howarth_for_element(
    duplicate_results: pd.DataFrame,
    element: str,
    output_path: str,
    precision_levels: list[int] | None = None,
    percentiles: list[int] | None = None,
    anchor_precision: int = 10,
    anchor_percentile: int = 90,
    classification_precision: float = 10.0
) -> dict:
    if precision_levels is None:
        precision_levels = [10, 20]

    if percentiles is None:
        percentiles = [90, 99]

    plot_df, zero_difference_count, invalid_plot_count = prepare_plot_data(
        duplicate_results=duplicate_results,
        element=element,
        classification_precision=classification_precision
    )

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    if plot_df.empty:
        return {
            'Element': element,
            'Plot Created': False,
            'Plot Path': '',
            'Plotted Pairs': 0,
            'Inside 90% Count': 0,
            'Between 90% and 99% Count': 0,
            'Outside 99% Count': 0,
            'Annotated Outside 99% Count': 0,
            'Zero Difference Pairs Not Plotted': zero_difference_count,
            'Invalid Pairs Not Plotted': invalid_plot_count,
            'Anchor Precision %': anchor_precision,
            'Anchor Percentile': anchor_percentile,
            'TH Zone Classification Precision %': classification_precision,
            'Reason': 'No valid positive Mean and Absolute Difference values for log-log plot'
        }

    x = plot_df['Mean'].to_numpy(dtype=float)
    y = plot_df['Absolute Difference'].to_numpy(dtype=float)

    axis_info = compute_auto_axis_limits(
        x_values=x,
        y_values=y,
        anchor_precision=anchor_precision,
        anchor_percentile=anchor_percentile
    )

    x_line = np.logspace(
        np.log10(axis_info['x_min']),
        np.log10(axis_info['x_max']),
        300
    )

    fig, ax = plt.subplots(figsize=(8, 6))

    for zone_name in [
        'Inside 90%',
        'Between 90% and 99%',
        'Outside 99%'
    ]:
        zone_df = plot_df[
            plot_df['TH Zone'] == zone_name
        ].copy()

        if zone_df.empty:
            continue

        ax.scatter(
            zone_df['Mean'],
            zone_df['Absolute Difference'],
            c=TH_ZONE_COLORS[zone_name],
            marker=TH_ZONE_MARKERS[zone_name],
            s=MARKER_SIZE_TH,
            edgecolor=COLOR_EDGE,
            linewidth=SCATTER_EDGE_WIDTH,
            alpha=SCATTER_ALPHA,
            label=TH_ZONE_LABELS[zone_name],
            zorder=3
        )

    for precision in precision_levels:
        for percentile in percentiles:
            y_line = build_precision_line(
                x_values=x_line,
                precision_percent=precision,
                percentile=percentile
            )

            line_style = get_precision_line_style(
                precision=precision,
                percentile=percentile,
                classification_precision=classification_precision
            )

            ax.loglog(
                x_line,
                y_line,
                linestyle='--',
                linewidth=line_style['linewidth'],
                alpha=line_style['alpha'],
                color=line_style['color'],
                label=f'{percentile}th percentile at {precision}% precision'
            )

    annotated_count = annotate_outside_99_points(
        ax=ax,
        plot_df=plot_df,
        max_annotations=8
    )

    ax.set_xscale('log')
    ax.set_yscale('log')

    ax.set_xlim(axis_info['x_min'], axis_info['x_max'])
    ax.set_ylim(axis_info['y_min'], axis_info['y_max'])

    ax.set_xlabel(f'Mean of duplicate {element} results')
    ax.set_ylabel(f'Absolute difference between duplicate {element} results')
    ax.set_title(
        f'Thompson & Howarth Plot - {element}\n'
        f'Auto axis layout, TH zones based on {classification_precision:g}% precision'
    )

    apply_common_axes_style(
        ax=ax,
        grid_axis='both',
        grid_which='both'
    )

    ax.legend(fontsize=7, loc='best')

    inside_90_count = int((plot_df['TH Zone'] == 'Inside 90%').sum())
    between_90_99_count = int((plot_df['TH Zone'] == 'Between 90% and 99%').sum())
    outside_99_count = int((plot_df['TH Zone'] == 'Outside 99%').sum())

    footer = (
        f'Plotted pairs: {len(plot_df)} | '
        f'Inside 90%: {inside_90_count} | '
        f'Between 90-99%: {between_90_99_count} | '
        f'Outside 99%: {outside_99_count} | '
        f'Zero-difference not plotted: {zero_difference_count} | '
        f'Invalid not plotted: {invalid_plot_count}'
    )

    add_footer(
        fig=fig,
        text=footer,
        y_position=0.01,
        fontsize=7.5
    )

    save_figure(
        fig=fig,
        output_path=str(output_file),
        tight_rect=[0, 0.06, 1, 1]
    )

    return {
        'Element': element,
        'Plot Created': True,
        'Plot Path': str(output_file),
        'Plotted Pairs': int(len(plot_df)),
        'Inside 90% Count': inside_90_count,
        'Between 90% and 99% Count': between_90_99_count,
        'Outside 99% Count': outside_99_count,
        'Annotated Outside 99% Count': annotated_count,
        'Zero Difference Pairs Not Plotted': zero_difference_count,
        'Invalid Pairs Not Plotted': invalid_plot_count,
        'Anchor Precision %': anchor_precision,
        'Anchor Percentile': anchor_percentile,
        'TH Zone Classification Precision %': classification_precision,
        'X Min': axis_info['x_min'],
        'X Max': axis_info['x_max'],
        'Y Min': axis_info['y_min'],
        'Y Max': axis_info['y_max'],
        'Reason': ''
    }


def export_thompson_howarth_plots(
    output: dict,
    output_dir: str
) -> pd.DataFrame:
    duplicate_results = output.get('duplicate_results', pd.DataFrame())

    if duplicate_results.empty:
        return pd.DataFrame(columns=[
            'Element',
            'Plot Created',
            'Plot Path',
            'Plotted Pairs',
            'Inside 90% Count',
            'Between 90% and 99% Count',
            'Outside 99% Count',
            'Annotated Outside 99% Count',
            'Zero Difference Pairs Not Plotted',
            'Invalid Pairs Not Plotted',
            'Anchor Precision %',
            'Anchor Percentile',
            'TH Zone Classification Precision %',
            'X Min',
            'X Max',
            'Y Min',
            'Y Max',
            'Reason'
        ])

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    elements = sorted(duplicate_results['Element'].dropna().unique())

    rows = []

    for element in elements:
        plot_file = output_path / f'TH_plot_{element}.png'

        result = plot_thompson_howarth_for_element(
            duplicate_results=duplicate_results,
            element=element,
            output_path=str(plot_file)
        )

        rows.append(result)

    return pd.DataFrame(rows)
