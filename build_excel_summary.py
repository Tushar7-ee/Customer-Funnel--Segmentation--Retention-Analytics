"""
build_excel_summary.py
------------------------
Builds outputs/Customer_RFM_Segmentation.xlsx with:
  - 'RFM Data' sheet: full per-customer RFM table (raw data)
  - 'Segment Summary' sheet: formula-driven rollup (COUNTIFS/SUMIFS/AVERAGEIFS)
    referencing the raw data sheet, so it recalculates if the data changes.
Follows the xlsx skill: formulas not hardcoded results, Arial font, currency
and percentage number formats, recalculated with LibreOffice before delivery.
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

BASE = "/home/claude/customer-analytics"
rfm = pd.read_csv(f"{BASE}/outputs/rfm_segmented.csv")

wb = Workbook()

# ---------- Sheet 1: RFM Data ----------
ws1 = wb.active
ws1.title = "RFM Data"
headers = ["customer_id", "recency_days", "frequency", "monetary",
           "R_score", "F_score", "M_score", "RFM_score", "RFM_total", "segment"]

for col_idx, h in enumerate(headers, start=1):
    cell = ws1.cell(row=1, column=col_idx, value=h)
    cell.font = Font(name="Arial", bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="2C6E91")

for row_idx, row in enumerate(rfm.itertuples(index=False), start=2):
    for col_idx, value in enumerate(row, start=1):
        c = ws1.cell(row=row_idx, column=col_idx, value=value)
        c.font = Font(name="Arial", size=10)
        if headers[col_idx - 1] == "monetary":
            c.number_format = '$#,##0.00'

for col_idx, h in enumerate(headers, start=1):
    ws1.column_dimensions[get_column_letter(col_idx)].width = 14

n_rows = len(rfm)
last_row = n_rows + 1  # +1 for header

# ---------- Sheet 2: Segment Summary (formula-driven) ----------
ws2 = wb.create_sheet("Segment Summary")
summary_headers = ["Segment", "Customers", "Avg Recency (days)", "Avg Frequency",
                    "Avg Monetary ($)", "Total Revenue ($)", "% of Customers", "% of Revenue"]
for col_idx, h in enumerate(summary_headers, start=1):
    cell = ws2.cell(row=1, column=col_idx, value=h)
    cell.font = Font(name="Arial", bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="2C6E91")
    ws2.column_dimensions[get_column_letter(col_idx)].width = 20

segments = sorted(rfm["segment"].unique())
data_range_seg = f"'RFM Data'!$J$2:$J${last_row}"
data_range_recency = f"'RFM Data'!$B$2:$B${last_row}"
data_range_freq = f"'RFM Data'!$C$2:$C${last_row}"
data_range_mon = f"'RFM Data'!$D$2:$D${last_row}"

for i, seg in enumerate(segments, start=2):
    ws2.cell(row=i, column=1, value=seg).font = Font(name="Arial")
    ws2.cell(row=i, column=2, value=f'=COUNTIF({data_range_seg},A{i})')
    ws2.cell(row=i, column=3, value=f'=ROUND(AVERAGEIF({data_range_seg},A{i},{data_range_recency}),1)')
    ws2.cell(row=i, column=4, value=f'=ROUND(AVERAGEIF({data_range_seg},A{i},{data_range_freq}),1)')
    ws2.cell(row=i, column=5, value=f'=ROUND(AVERAGEIF({data_range_seg},A{i},{data_range_mon}),2)').number_format = '$#,##0.00'
    ws2.cell(row=i, column=6, value=f'=ROUND(SUMIF({data_range_seg},A{i},{data_range_mon}),2)').number_format = '$#,##0.00'
    ws2.cell(row=i, column=7, value=f'=ROUND(B{i}/SUM($B$2:$B${len(segments)+1})*100,1)')
    ws2.cell(row=i, column=8, value=f'=ROUND(F{i}/SUM($F$2:$F${len(segments)+1})*100,1)')
    for col in range(1, 9):
        ws2.cell(row=i, column=col).font = Font(name="Arial", size=10)

# Totals row
total_row = len(segments) + 2
ws2.cell(row=total_row, column=1, value="Total").font = Font(name="Arial", bold=True)
ws2.cell(row=total_row, column=2, value=f"=SUM(B2:B{len(segments)+1})").font = Font(name="Arial", bold=True)
ws2.cell(row=total_row, column=6, value=f"=SUM(F2:F{len(segments)+1})").font = Font(name="Arial", bold=True)
ws2.cell(row=total_row, column=6).number_format = '$#,##0.00'
ws2.cell(row=total_row, column=7, value=f"=SUM(G2:G{len(segments)+1})").font = Font(name="Arial", bold=True)
ws2.cell(row=total_row, column=8, value=f"=SUM(H2:H{len(segments)+1})").font = Font(name="Arial", bold=True)

wb.save(f"{BASE}/outputs/Customer_RFM_Segmentation.xlsx")
print("Workbook saved.")
