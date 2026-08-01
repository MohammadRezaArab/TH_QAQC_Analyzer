from pathlib import Path
from datetime import datetime
from Reports.excel_utils import reorder_sheets
import pandas as pd

from openpyxl.drawing.image import Image as ExcelImage

from Reports.duplicate_plot import export_thompson_howarth_plots
from Reports.relative_error_plot import export_relative_error_plot


def get_output_dataframe(output: dict, key: str) -> pd.DataFrame:
    value = output.get(key, pd.DataFrame())

    if value is None:
        return pd.DataFrame()

    if isinstance(value, pd.DataFrame):
        return value

    return pd.DataFrame(value)


def build_metadata(
    output: dict,
    input_file: str,
    rpd_limit: float,
    include_plots: bool,
    plots_dir: str,
    mean_rpd_threshold: float
) -> pd.DataFrame:
    measurement_columns = output.get('measurement_columns', [])

    metadata_rows = [
        {
            'Item': 'Report Type',
            'Value': 'Duplicate QA/QC Report'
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
            'Item': 'Duplicate Input Schema',
            'Value': 'Element + Element_DUP paired columns'
        },
        {
            'Item': 'RPD Formula',
            'Value': 'RPD % = ABS(Original - Duplicate) / ((Original + Duplicate) / 2) * 100'
        },
        {
            'Item': 'RPD Limit %',
            'Value': rpd_limit
        },
        {
            'Item': 'Relative Error Plot Value',
            'Value': 'Mean RPD % by element'
        },
        {
            'Item': 'Relative Error Plot Threshold %',
            'Value': mean_rpd_threshold
        },
        {
            'Item': 'Thompson & Howarth Plot X Axis',
            'Value': 'Mean of duplicate pair'
        },
        {
            'Item': 'Thompson & Howarth Plot Y Axis',
            'Value': 'Absolute difference between duplicate pair'
        },
        {
            'Item': 'Thompson & Howarth Axis Layout',
            'Value': 'Automatic log-log axis layout anchored to 90th percentile at 10% precision'
        },
        {
            'Item': 'Censored Data Policy',
            'Value': 'Censored, missing, and non-numeric values are excluded from numeric QA/QC calculations only. Original rows are not deleted.'
        },
        {
            'Item': 'Included Plots',
            'Value': 'Yes' if include_plots else 'No'
        },
        {
            'Item': 'Plots Directory',
            'Value': plots_dir
        },
        {
            'Item': 'Measurement Columns',
            'Value': ', '.join(map(str, measurement_columns))
        }
    ]

    return pd.DataFrame(metadata_rows)


def build_references() -> pd.DataFrame:
    rows = [
        {
            'Topic': 'Thompson & Howarth duplicate precision plot',
            'Reference': 'Thompson and Howarth duplicate precision chart concept: mean of duplicate pair versus absolute difference, with precision percentile lines.',
            'URL': ''
        },
        {
            'Topic': 'Duplicate relative precision summary',
            'Reference': 'Mean RPD % by element is used as an element-level duplicate precision summary in this report.',
            'URL': ''
        },
        {
            'Topic': 'Censored data handling',
            'Reference': 'Censored values are flagged and excluded from numeric calculations that require exact values. They are not replaced or corrected in v1.0.0.',
            'URL': ''
        },
        {
            'Topic': 'Eurachem proficiency testing guidance',
            'Reference': 'Selection, Use and Interpretation of Proficiency Testing Schemes by Laboratories, Eurachem Guide, 2011.',
            'URL': 'https://www.eurachem.org/images/stories/Guides/pdf/Eurachem_PT_Guide_2011.pdf'
        }
    ]

    return pd.DataFrame(rows)


def build_plot_summary(
    th_plot_summary: pd.DataFrame,
    relative_error_plot_result: dict
) -> pd.DataFrame:
    frames = []

    if th_plot_summary is not None and not th_plot_summary.empty:
        th_df = th_plot_summary.copy()
        th_df.insert(0, 'Plot Type', 'Thompson & Howarth Plot')
        th_df.insert(1, 'Chart Style', 'Log-log scatter plot')
        frames.append(th_df)

    if relative_error_plot_result:
        relative_df = pd.DataFrame([relative_error_plot_result])
        frames.append(relative_df)

    if not frames:
        return pd.DataFrame(columns=[
            'Plot Type',
            'Chart Style',
            'Plot Created',
            'Plot Path',
            'Reason'
        ])

    return pd.concat(frames, ignore_index=True)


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
    target_width_px: int = 760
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


def add_relative_error_plot_sheet(
    workbook,
    relative_error_plot_result: dict
):
    if not relative_error_plot_result:
        return

    if not relative_error_plot_result.get('Plot Created', False):
        return

    plot_path = relative_error_plot_result.get('Plot Path', '')

    worksheet = workbook.create_sheet('Relative_Error_Plot')

    worksheet['A1'] = 'Relative Error Plot'
    worksheet['A2'] = 'Ranked Bar Chart of Mean RPD % by Element'
    worksheet['A3'] = 'Values above the threshold indicate elements with weaker duplicate precision.'

    add_image_to_worksheet(
        worksheet=worksheet,
        image_path=plot_path,
        cell_address='A5',
        target_width_px=850
    )

    worksheet.column_dimensions['A'].width = 28


def add_th_plots_sheet(
    workbook,
    th_plot_summary: pd.DataFrame
):
    if th_plot_summary is None or th_plot_summary.empty:
        return

    created_plots = th_plot_summary[
        th_plot_summary['Plot Created'] == True
    ].copy()

    if created_plots.empty:
        return

    worksheet = workbook.create_sheet('TH_Plots')

    current_row = 1

    for _, row in created_plots.iterrows():
        element = row.get('Element', '')
        plot_path = row.get('Plot Path', '')

        worksheet[f'A{current_row}'] = f'Thompson & Howarth Plot - {element}'
        worksheet[f'A{current_row + 1}'] = (
            'Auto log-log axis layout. '
            'X = mean of duplicate pair, Y = absolute difference.'
        )

        add_image_to_worksheet(
            worksheet=worksheet,
            image_path=plot_path,
            cell_address=f'A{current_row + 3}',
            target_width_px=760
        )

        current_row += 38

    worksheet.column_dimensions['A'].width = 28


def export_duplicate_report(
    output: dict,
    output_path: str,
    input_file: str = '',
    rpd_limit: float = 20.0,
    include_plots: bool = True,
    plots_dir: str | None = None,
    mean_rpd_threshold: float = 10.0
) -> str:
    path = Path(output_path)

    if path.suffix.lower() != '.xlsx':
        path = path.with_suffix('.xlsx')

    path.parent.mkdir(parents=True, exist_ok=True)

    if plots_dir is None:
        plots_dir_path = path.parent / f'{path.stem}_plots'
    else:
        plots_dir_path = Path(plots_dir)

    plots_dir_path.mkdir(parents=True, exist_ok=True)

    duplicate_summary = get_output_dataframe(output, 'duplicate_summary')
    duplicate_results = get_output_dataframe(output, 'duplicate_results')
    censored_summary = get_output_dataframe(output, 'censored_summary')

    th_plot_summary = pd.DataFrame()
    relative_error_plot_result = {}

    if include_plots:
        th_plot_summary = export_thompson_howarth_plots(
            output=output,
            output_dir=str(plots_dir_path)
        )

        relative_error_plot_result = export_relative_error_plot(
            output=output,
            output_path=str(plots_dir_path / 'Relative_Error_Mean_RPD.png'),
            value_column='Mean RPD %',
            threshold_percent=mean_rpd_threshold
        )

    plot_summary = build_plot_summary(
        th_plot_summary=th_plot_summary,
        relative_error_plot_result=relative_error_plot_result
    )

    metadata = build_metadata(
        output=output,
        input_file=input_file,
        rpd_limit=rpd_limit,
        include_plots=include_plots,
        plots_dir=str(plots_dir_path),
        mean_rpd_threshold=mean_rpd_threshold
    )

    references = build_references()

    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        duplicate_summary.to_excel(
            writer,
            sheet_name='Duplicate_Summary',
            index=False
        )

        duplicate_results.to_excel(
            writer,
            sheet_name='Duplicate_Results',
            index=False
        )

        censored_summary.to_excel(
            writer,
            sheet_name='Censored_Summary',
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

        add_relative_error_plot_sheet(
            workbook=workbook,
            relative_error_plot_result=relative_error_plot_result
        )

        add_th_plots_sheet(
            workbook=workbook,
            th_plot_summary=th_plot_summary
        )
        reorder_sheets(
            writer.book,
            [
                "Relative_Error_Plot",
                "TH_Plots",
                "Plot_Summary",
                "Duplicate_Summary",
                "Duplicate_Results",
                "Censored_Summary",
                "Metadata",
                "References",
            ],
        )
        for worksheet in workbook.worksheets:
            autofit_worksheet_columns(worksheet)

    return str(path)
