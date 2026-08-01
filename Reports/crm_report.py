from pathlib import Path
from datetime import datetime

import pandas as pd
from Reports.excel_utils import reorder_sheets
from openpyxl.drawing.image import Image as ExcelImage

from Reports.crm_plot import export_crm_zscore_plots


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
    reference_file: str,
    include_plots: bool,
    plots_dir: str
) -> pd.DataFrame:
    element_columns = output.get('element_columns', [])

    metadata_rows = [
        {
            'Item': 'Report Type',
            'Value': 'CRM QA/QC Z-score Report'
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
            'Item': 'Reference File',
            'Value': reference_file
        },
        {
            'Item': 'CRM Data Input Schema',
            'Value': 'Sample_ID + CRM_ID + element result columns'
        },
        {
            'Item': 'CRM Reference Schema',
            'Value': 'CRM_ID + Element + Certified_Value + Standard_Deviation'
        },
        {
            'Item': 'Z-score Formula',
            'Value': 'Z-score = (Measured Value - Certified Value) / Standard Deviation'
        },
        {
            'Item': 'Acceptable Threshold',
            'Value': '|Z| <= 2'
        },
        {
            'Item': 'Warning Threshold',
            'Value': '2 < |Z| < 3'
        },
        {
            'Item': 'Fail Threshold',
            'Value': '|Z| >= 3'
        },
        {
            'Item': 'Boundary Rule',
            'Value': '|Z| = 3 is classified as Fail'
        },
        {
            'Item': 'Censored Data Policy',
            'Value': 'Censored, missing, and non-numeric values are excluded from numeric CRM Z-score calculations only. Original rows are not deleted.'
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
            'Item': 'Element Columns',
            'Value': ', '.join(map(str, element_columns))
        }
    ]

    return pd.DataFrame(metadata_rows)


def build_references() -> pd.DataFrame:
    rows = [
        {
            'Topic': 'CRM Z-score interpretation',
            'Reference': 'Selection, Use and Interpretation of Proficiency Testing Schemes by Laboratories, Eurachem Guide, 2011.',
            'URL': 'https://www.eurachem.org/images/stories/Guides/pdf/Eurachem_PT_Guide_2011.pdf'
        },
        {
            'Topic': 'CRM Z-score interpretation',
            'Reference': 'How can proficiency testing help my laboratory?, Eurachem PT Leaflet, 2013.',
            'URL': 'https://www.eurachem.org/images/stories/leaflets/pt/labhelp/how_can_PT_help_my_lab_2013_EN.pdf'
        },
        {
            'Topic': 'Censored data handling',
            'Reference': 'Censored values are flagged and excluded from numeric calculations that require exact values. They are not replaced or corrected in v1.0.0.',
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
    target_width_px: int = 780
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


def add_crm_plots_sheet(
    workbook,
    plot_summary: pd.DataFrame
):
    if plot_summary is None or plot_summary.empty:
        return

    created_plots = plot_summary[
        plot_summary['Plot Created'] == True
    ].copy()

    if created_plots.empty:
        return

    worksheet = workbook.create_sheet('CRM_Zscore_Plots')

    current_row = 1

    for _, row in created_plots.iterrows():
        element = row.get('Element', '')
        plot_path = row.get('Plot Path', '')

        worksheet[f'A{current_row}'] = f'CRM Z-score Control Chart - {element}'
        worksheet[f'A{current_row + 1}'] = (
            'Thresholds: |Z| <= 2 Acceptable, '
            '2 < |Z| < 3 Warning, |Z| >= 3 Fail.'
        )
        worksheet[f'A{current_row + 2}'] = (
            'Censored, missing, non-numeric, no-reference, and invalid-reference values are not plotted.'
        )

        add_image_to_worksheet(
            worksheet=worksheet,
            image_path=plot_path,
            cell_address=f'A{current_row + 4}',
            target_width_px=820
        )

        current_row += 38

    worksheet.column_dimensions['A'].width = 30


def export_crm_report(
    output: dict,
    output_path: str,
    input_file: str = '',
    reference_file: str = '',
    include_plots: bool = True,
    plots_dir: str | None = None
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

    crm_summary = get_output_dataframe(output, 'crm_summary')
    zscore_results = get_output_dataframe(output, 'zscore_results')
    censored_summary = get_output_dataframe(output, 'censored_summary')

    plot_summary = pd.DataFrame()

    if include_plots:
        plot_summary = export_crm_zscore_plots(
            output=output,
            output_dir=str(plots_dir_path)
        )

    metadata = build_metadata(
        output=output,
        input_file=input_file,
        reference_file=reference_file,
        include_plots=include_plots,
        plots_dir=str(plots_dir_path)
    )

    references = build_references()

    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        crm_summary.to_excel(
            writer,
            sheet_name='CRM_Summary',
            index=False
        )

        zscore_results.to_excel(
            writer,
            sheet_name='CRM_Zscore_Results',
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

        add_crm_plots_sheet(
            workbook=workbook,
            plot_summary=plot_summary
        )
        reorder_sheets(
            writer.book,
            [
                "CRM_Zscore_Plots",
                "Plot_Summary",
                "CRM_Summary",
                "CRM_Zscore_Results",
                "Censored_Summary",
                "Metadata",
                "References",
            ],
        )
        for worksheet in workbook.worksheets:
            autofit_worksheet_columns(worksheet)

    return str(path)
