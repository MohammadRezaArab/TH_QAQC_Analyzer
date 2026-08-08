from Reports.chart_style import (
    COLOR_TECH_BLUE,
    COLOR_EDGE,
    BAR_ALPHA,
    BAR_EDGE_WIDTH,
    TEXT_ALPHA,
    apply_common_axes_style,
    add_footer,
    save_figure
)
from pathlib import Path
from datetime import datetime
from Reports.excel_utils import reorder_sheets
import pandas as pd

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt

from openpyxl.drawing.image import Image as ExcelImage

from Core.censored_detector import (
    build_censored_summary,
    detect_censored_cells,
    is_censored_value
)


COMMON_NON_MEASUREMENT_COLUMNS = {
    'Sample_ID',
    'Sample ID',
    'SampleID',
    'ID',
    'Comment',
    'Comments',
    'Description',
    'Remarks'
}


def get_default_candidate_columns(df: pd.DataFrame) -> list[str]:
    return [
        column for column in df.columns
        if column not in COMMON_NON_MEASUREMENT_COLUMNS
    ]


def classify_censored_value(value) -> str:
    if not is_censored_value(value):
        return ''

    text = str(value).strip().upper()

    if text.startswith('<=') or text.startswith('<'):
        return 'Left-censored'

    if text.startswith('>=') or text.startswith('>'):
        return 'Right-censored'

    if text in ['ND', 'N.D.', 'BDL'] or 'BELOW DETECTION' in text:
        return 'Left-censored / non-detect'

    return 'Censored'


def build_censored_details(
    df: pd.DataFrame,
    columns: list[str],
    sample_id_col: str | None = None
) -> pd.DataFrame:
    if df.empty or not columns:
        return pd.DataFrame(columns=[
            'Row Index',
            'Excel Row Number',
            'Sample ID',
            'Column',
            'Raw Value',
            'Censor Type'
        ])

    valid_columns = [
        column for column in columns
        if column in df.columns
    ]

    if not valid_columns:
        return pd.DataFrame(columns=[
            'Row Index',
            'Excel Row Number',
            'Sample ID',
            'Column',
            'Raw Value',
            'Censor Type'
        ])

    censored_mask = detect_censored_cells(
        df=df,
        columns=valid_columns
    )

    rows = []

    for row_position, row_index in enumerate(df.index):
        for column in valid_columns:
            if not censored_mask.loc[row_index, column]:
                continue

            sample_id = ''

            if sample_id_col and sample_id_col in df.columns:
                sample_id = df.loc[row_index, sample_id_col]

            raw_value = df.loc[row_index, column]

            rows.append({
                'Row Index': row_index,
                'Excel Row Number': row_position + 2,
                'Sample ID': sample_id,
                'Column': column,
                'Raw Value': raw_value,
                'Censor Type': classify_censored_value(raw_value)
            })

    return pd.DataFrame(rows)


def export_censored_percent_plot(
    censored_summary: pd.DataFrame,
    output_path: str
) -> dict:
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    if censored_summary.empty:
        return {
            'Plot Type': 'Censored Percent Plot',
            'Plot Created': False,
            'Plot Path': '',
            'Reason': 'Censored summary is empty'
        }

    required_columns = ['Element', 'Censored Percent']

    missing_columns = [
        column for column in required_columns
        if column not in censored_summary.columns
    ]

    if missing_columns:
        return {
            'Plot Type': 'Censored Percent Plot',
            'Plot Created': False,
            'Plot Path': '',
            'Reason': 'Missing columns: ' + ', '.join(missing_columns)
        }

    plot_df = censored_summary[['Element', 'Censored Percent']].copy()

    plot_df['Censored Percent'] = pd.to_numeric(
        plot_df['Censored Percent'],
        errors='coerce'
    )

    plot_df = plot_df[
        plot_df['Element'].notna()
        & plot_df['Censored Percent'].notna()
    ].copy()

    plot_df = plot_df.sort_values(
        by='Censored Percent',
        ascending=False
    ).reset_index(drop=True)

    if plot_df.empty:
        return {
            'Plot Type': 'Censored Percent Plot',
            'Plot Created': False,
            'Plot Path': '',
            'Reason': 'No valid censored percent values available for plotting'
        }

    elements = plot_df['Element'].astype(str).tolist()
    values = plot_df['Censored Percent'].tolist()

    element_count = len(elements)
    use_horizontal_layout = element_count > 8

    chart_style = (
        'Ranked Horizontal Bar Chart'
        if use_horizontal_layout
        else 'Ranked Vertical Bar Chart'
    )

    max_value = max(values) if values else 0

    if use_horizontal_layout:
        fig_width = 11.5
        fig_height = min(
            max(6.0, element_count * 0.42),
            22.0
        )

        fig, ax = plt.subplots(figsize=(fig_width, fig_height))

        y_positions = list(range(element_count))

        bars = ax.barh(
            y_positions,
            values,
            color=COLOR_TECH_BLUE,
            alpha=BAR_ALPHA,
            edgecolor=COLOR_EDGE,
            linewidth=BAR_EDGE_WIDTH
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

        x_max = max(max_value * 1.18, 5)

        ax.set_xlim(0, x_max)

        ax.set_yticks(y_positions)
        ax.set_yticklabels(
            elements,
            fontsize=8 if element_count <= 20 else 7
        )
        ax.invert_yaxis()

        ax.set_xlabel('Censored Percent %')
        ax.set_ylabel('Elements')
        ax.set_title('Ranked Bar Chart of Censored Percent by Element')

        apply_common_axes_style(
            ax=ax,
            grid_axis='x',
            grid_which='major'
        )

    else:
        fig, ax = plt.subplots(figsize=(12, 5.5))

        x_positions = list(range(element_count))

        bars = ax.bar(
            x_positions,
            values,
            color=COLOR_TECH_BLUE,
            alpha=BAR_ALPHA,
            edgecolor=COLOR_EDGE,
            linewidth=BAR_EDGE_WIDTH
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

        y_max = max(max_value * 1.22, 5)

        ax.set_ylim(0, y_max)

        ax.set_xticks(x_positions)
        ax.set_xticklabels(
            elements,
            rotation=60,
            ha='right'
        )

        ax.set_xlabel('Elements')
        ax.set_ylabel('Censored Percent %')
        ax.set_title('Ranked Bar Chart of Censored Percent by Element')

        apply_common_axes_style(
            ax=ax,
            grid_axis='y',
            grid_which='major'
        )

    footer = (
        'Censored values are reported and flagged only. '
        'They are excluded from numeric QA/QC calculations that require exact values.'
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

    return {
        'Plot Type': 'Censored Percent Plot',
        'Chart Style': chart_style,
        'Plot Created': True,
        'Plot Path': str(output_file),
        'Plotted Elements': int(len(plot_df)),
        'Reason': ''
    }


def build_metadata(
    input_file: str,
    candidate_columns: list[str],
    include_plot: bool,
    plots_dir: str
) -> pd.DataFrame:
    rows = [
        {
            'Item': 'Report Type',
            'Value': 'Censored QA Report'
        },
        {
            'Item': 'Generated At',
            'Value': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            'Item': 'Input File',
            'Value': input_file
        },
        {
            'Item': 'Censored Data Policy',
            'Value': 'Censored values are flagged and reported. They are excluded from numeric QA/QC calculations that require exact values. They are not replaced, corrected, or physically deleted.'
        },
        {
            'Item': 'Correction / Replacement Policy',
            'Value': 'No substitution, no ROS/AROS, no half detection limit replacement in v1.0.0.'
        },
        {
            'Item': 'Included Plot',
            'Value': 'Yes' if include_plot else 'No'
        },
        {
            'Item': 'Plots Directory',
            'Value': plots_dir
        },
        {
            'Item': 'Checked Columns',
            'Value': ', '.join(map(str, candidate_columns))
        }
    ]

    return pd.DataFrame(rows)


def build_references() -> pd.DataFrame:
    rows = [
        {
            'Topic': 'Censored data handling',
            'Reference': 'Censored values are flagged and excluded from numeric calculations that require exact values. They are not replaced or corrected in v1.0.0.',
            'URL': ''
        },
        {
            'Topic': 'Software policy',
            'Reference': 'This tool reports censored values separately to preserve original laboratory results and avoid undocumented numeric substitution.',
            'URL': ''
        }
    ]

    return pd.DataFrame(rows)


def autofit_worksheet_columns(worksheet, max_width: int = 60):
    for column_cells in worksheet.columns:
        column_letter = column_cells[0].column_letter
        max_length = 0

        for cell in column_cells:
            value = cell.value

            if value is None:
                continue

            max_length = max(max_length, len(str(value)))

        adjusted_width = min(max_length + 2, max_width)
        worksheet.column_dimensions[column_letter].width = adjusted_width


def add_image_to_worksheet(
    worksheet,
    image_path: str,
    cell_address: str,
    target_width_px: int = 850
):
    path = Path(image_path)

    if not path.exists():
        return False

    image = ExcelImage(str(path))

    original_width = image.width
    original_height = image.height

    if original_width > 0:
        scale_ratio = target_width_px / original_width
        image.width = target_width_px
        image.height = int(original_height * scale_ratio)

    worksheet.add_image(image, cell_address)

    return True


def add_censored_plot_sheet(
    workbook,
    plot_result: dict
):
    if not plot_result:
        return

    if not plot_result.get('Plot Created', False):
        return

    plot_path = plot_result.get('Plot Path', '')

    worksheet = workbook.create_sheet('Censored_Plot')

    worksheet['A1'] = 'Censored Percent Plot'
    worksheet['A2'] = 'Ranked Bar Chart of Censored Percent by Element'
    worksheet['A3'] = 'This plot shows which elements contain the highest proportion of censored values.'

    add_image_to_worksheet(
        worksheet=worksheet,
        image_path=plot_path,
        cell_address='A5',
        target_width_px=850
    )

    worksheet.column_dimensions['A'].width = 30


def export_censored_report(
    df: pd.DataFrame,
    output_path: str,
    candidate_columns: list[str] | None = None,
    input_file: str = '',
    sample_id_col: str | None = None,
    include_plot: bool = True,
    plots_dir: str | None = None
) -> str:
    path = Path(output_path)

    if path.suffix.lower() != '.xlsx':
        path = path.with_suffix('.xlsx')

    path.parent.mkdir(parents=True, exist_ok=True)

    if candidate_columns is None:
        candidate_columns = get_default_candidate_columns(df)

    candidate_columns = [
        column for column in candidate_columns
        if column in df.columns
    ]

    if plots_dir is None:
        plots_dir_path = path.parent / f'{path.stem}_plots'
    else:
        plots_dir_path = Path(plots_dir)

    plots_dir_path.mkdir(parents=True, exist_ok=True)

    censored_summary = build_censored_summary(
        df=df,
        columns=candidate_columns
    )

    censored_details = build_censored_details(
        df=df,
        columns=candidate_columns,
        sample_id_col=sample_id_col
    )

    plot_result = {}

    if include_plot:
        plot_result = export_censored_percent_plot(
            censored_summary=censored_summary,
            output_path=str(plots_dir_path / 'Censored_Percent_By_Element.png')
        )

    plot_summary = pd.DataFrame([plot_result]) if plot_result else pd.DataFrame()

    metadata = build_metadata(
        input_file=input_file,
        candidate_columns=candidate_columns,
        include_plot=include_plot,
        plots_dir=str(plots_dir_path)
    )

    references = build_references()

    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        censored_summary.to_excel(
            writer,
            sheet_name='Censored_Summary',
            index=False
        )

        censored_details.to_excel(
            writer,
            sheet_name='Censored_Details',
            index=False
        )

        plot_summary.to_excel(
            writer,
            sheet_name='Plot_Summary',
            index=False
        )

        metadata.to_excel(
            writer,
            sheet_name='Metadata',
            index=False
        )

        references.to_excel(
            writer,
            sheet_name='References',
            index=False
        )

        workbook = writer.book

        add_censored_plot_sheet(
            workbook=workbook,
            plot_result=plot_result
        )
        reorder_sheets(
            writer.book,
            [
                "Censored_Plot",
                "Plot_Summary",
                "Censored_Summary",
                "Censored_Details",
                "Metadata",
                "References",
            ],
        )
        for worksheet in workbook.worksheets:
            autofit_worksheet_columns(worksheet)

    return str(path)
