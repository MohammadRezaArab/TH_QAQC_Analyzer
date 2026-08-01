def reorder_sheets(workbook, preferred_order):
    """
    Reorder workbook sheets based on preferred_order.
    Sheets not listed in preferred_order keep their relative order after preferred sheets.
    """
    existing = {worksheet.title: worksheet for worksheet in workbook.worksheets}

    ordered_sheets = [
        existing[sheet_name]
        for sheet_name in preferred_order
        if sheet_name in existing
    ]

    remaining_sheets = [
        worksheet
        for worksheet in workbook.worksheets
        if worksheet.title not in preferred_order
    ]

    workbook._sheets = ordered_sheets + remaining_sheets