from pathlib import Path

import pandas as pd

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt

from Reports.chart_style import (
    STATUS_COLORS,
    STATUS_MARKERS,
    COLOR_WARNING,
    COLOR_FAIL,
    COLOR_NEUTRAL_DARK,
    WARNING_LINE_WIDTH,
    FAIL_LINE_WIDTH,
    TARGET_LINE_WIDTH,
    MARKER_SIZE_STANDARD,
    SCATTER_EDGE_WIDTH,
    apply_common_axes_style,
    add_footer,
    save_figure
)


def prepare_crm_plot_data(
    zscore_results: pd.DataFrame,
    element: str
) -> tuple[pd.DataFrame, int]:
    if zscore_results.empty:
        return pd.DataFrame(), 0

    required_columns = [
        'Sample ID',
        'CRM ID',
        'Element',
        'Z-score',
        'Status'
    ]

    missing_columns = [
        col for col in required_columns
        if col not in zscore_results.columns
    ]

    if missing_columns:
        raise ValueError(
            'Missing required columns for CRM plot: '
            + ', '.join(missing_columns)
        )

    element_df = zscore_results[
        zscore_results['Element'] == element
    ].copy()

    element_df['Z-score'] = pd.to_numeric(
        element_df['Z-score'],
        errors='coerce'
    )

    plot_df = element_df[
        element_df['Z-score'].notna()
        & element_df['Status'].isin(['Acceptable', 'Warning', 'Fail'])
    ].copy()

    excluded_count = len(element_df) - len(plot_df)

    plot_df = plot_df.reset_index(drop=True)

    return plot_df, excluded_count


def export_crm_zscore_plot_for_element(
    zscore_results: pd.DataFrame,
    element: str,
    output_path: str
) -> dict:
    plot_df, excluded_count = prepare_crm_plot_data(
        zscore_results=zscore_results,
        element=element
    )

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    if plot_df.empty:
        return {
            'Plot Type': 'CRM Z-score Plot',
            'Element': element,
            'Plot Created': False,
            'Plot Path': '',
            'Plotted CRM Results': 0,
            'Excluded Results Not Plotted': excluded_count,
            'Reason': 'No valid calculated Z-score values available for plotting'
        }

    plot_df['X Position'] = list(range(len(plot_df)))

    labels = (
        plot_df['Sample ID'].astype(str)
        + '\n'
        + plot_df['CRM ID'].astype(str)
    ).tolist()

    z_values = plot_df['Z-score'].tolist()

    max_abs_z = max(abs(value) for value in z_values)
    y_limit = max(3.5, max_abs_z * 1.2)

    fig, ax = plt.subplots(figsize=(12, 5.8))

    for status in ['Acceptable', 'Warning', 'Fail']:
        status_df = plot_df[plot_df['Status'] == status].copy()

        if status_df.empty:
            continue

        ax.scatter(
            status_df['X Position'],
            status_df['Z-score'],
            c=STATUS_COLORS[status],
            marker=STATUS_MARKERS[status],
            s=MARKER_SIZE_STANDARD,
            edgecolor='black',
            linewidth=SCATTER_EDGE_WIDTH,
            zorder=3,
            label=status
        )

    ax.axhline(
        0,
        color=COLOR_NEUTRAL_DARK,
        linewidth=TARGET_LINE_WIDTH,
        label='Target Z = 0'
    )

    ax.axhline(
        2,
        color=COLOR_WARNING,
        linestyle='--',
        linewidth=WARNING_LINE_WIDTH,
        label='Warning limit ±2'
    )

    ax.axhline(
        -2,
        color=COLOR_WARNING,
        linestyle='--',
        linewidth=WARNING_LINE_WIDTH
    )

    ax.axhline(
        3,
        color=COLOR_FAIL,
        linestyle='--',
        linewidth=FAIL_LINE_WIDTH,
        label='Fail limit ±3'
    )

    ax.axhline(
        -3,
        color=COLOR_FAIL,
        linestyle='--',
        linewidth=FAIL_LINE_WIDTH
    )

    ax.set_ylim(-y_limit, y_limit)

    ax.set_xticks(plot_df['X Position'])
    ax.set_xticklabels(labels, rotation=60, ha='right', fontsize=8)

    ax.set_xlabel('Sample ID / CRM ID')
    ax.set_ylabel('Z-score')
    ax.set_title(f'CRM Z-score Control Chart - {element}')

    apply_common_axes_style(
        ax=ax,
        grid_axis='y',
        grid_which='major'
    )

    ax.legend(
        fontsize=8,
        loc='best'
    )

    footer = (
        'Z-score thresholds: |Z| <= 2 Acceptable, '
        '2 < |Z| < 3 Warning, |Z| >= 3 Fail. '
        'Censored, missing, non-numeric, and no-reference values are not plotted.'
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

    fail_count = int((plot_df['Status'] == 'Fail').sum())
    warning_count = int((plot_df['Status'] == 'Warning').sum())
    acceptable_count = int((plot_df['Status'] == 'Acceptable').sum())

    return {
        'Plot Type': 'CRM Z-score Plot',
        'Element': element,
        'Plot Created': True,
        'Plot Path': str(output_file),
        'Plotted CRM Results': int(len(plot_df)),
        'Acceptable Count': acceptable_count,
        'Warning Count': warning_count,
        'Fail Count': fail_count,
        'Excluded Results Not Plotted': excluded_count,
        'Reason': ''
    }


def export_crm_zscore_plots(
    output: dict,
    output_dir: str
) -> pd.DataFrame:
    zscore_results = output.get('zscore_results', pd.DataFrame())

    if zscore_results.empty:
        return pd.DataFrame(columns=[
            'Plot Type',
            'Element',
            'Plot Created',
            'Plot Path',
            'Plotted CRM Results',
            'Acceptable Count',
            'Warning Count',
            'Fail Count',
            'Excluded Results Not Plotted',
            'Reason'
        ])

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    elements = sorted(zscore_results['Element'].dropna().unique())

    rows = []

    for element in elements:
        plot_file = output_path / f'CRM_Zscore_{element}.png'

        result = export_crm_zscore_plot_for_element(
            zscore_results=zscore_results,
            element=element,
            output_path=str(plot_file)
        )

        rows.append(result)

    return pd.DataFrame(rows)
