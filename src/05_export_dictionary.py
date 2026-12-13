"""Create a styled Excel data dictionary workbook for the project hand-in."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Data_Dictionary.xlsx"
SCHEMAS = {
    "Cardholders": [
        ("cardholder_id", "Text", "Synthetic stable customer key", "CH000001"),
        ("home_state", "Text", "Indian state name", "Maharashtra"),
        ("home_region", "Text", "Indian regional grouping", "West"),
        ("age_band", "Text", "Coarse age band; no exact birth date", "35–44"),
        ("tenure_months", "Integer", "Months since synthetic account relationship began", "42"),
        ("customer_segment", "Text", "Synthetic portfolio segment", "Established"),
    ],
    "Cards": [
        ("card_id", "Text", "Synthetic token-like key; not a PAN", "CD000001"),
        ("cardholder_id", "Text", "Foreign key to cardholders", "CH000001"),
        ("product_type", "Text", "Consumer product tier", "Rewards"),
        ("credit_limit_inr", "Decimal", "Positive portfolio credit limit in Indian rupees", "350000.00"),
        ("account_age_months", "Integer", "Months since this card was issued", "28"),
        ("risk_tier", "Text", "Synthetic baseline portfolio tier", "Standard"),
    ],
    "Merchants": [
        ("merchant_id", "Text", "Synthetic merchant key", "ME00001"),
        ("merchant_name", "Text", "Generated business-style name", "Northstar Market 042"),
        ("merchant_category", "Text", "Merchant category", "Grocery"),
        ("merchant_state", "Text", "Indian state name, or INTL for a foreign merchant", "Maharashtra"),
        ("merchant_region", "Text", "Indian region, or International for foreign merchants", "West"),
        ("merchant_country", "Text", "ISO-style merchant country code; IN is domestic", "IN"),
        ("merchant_size", "Text", "Approximate synthetic merchant tier", "Mid-market"),
    ],
    "Transactions": [
        ("transaction_id", "Text", "Unique transaction event key", "TX000000001"),
        ("card_id", "Text", "Foreign key to cards", "CD000001"),
        ("merchant_id", "Text", "Foreign key to merchants", "ME00001"),
        ("transaction_ts", "ISO-8601 UTC", "Transaction event timestamp", "2025-06-12T14:24:18Z"),
        ("amount_inr", "Decimal", "Positive billed transaction amount in Indian rupees", "1240.00"),
        ("channel", "Text", "Payment channel", "e_commerce"),
        ("entry_mode", "Text", "Card-entry method", "EMV"),
        ("is_international", "Boolean 0/1", "Merchant country is outside India (IN)", "0"),
        ("device_trusted", "Boolean 0/1", "Synthetic device trust signal", "1"),
        ("authorization_status", "Text", "approved, declined, reversed, or unknown", "approved"),
        ("is_fraud", "Boolean 0/1", "Synthetic ground-truth label", "0"),
        ("fraud_type", "Text / blank", "Synthetic fraud typology when labeled", "account_takeover"),
        ("response_time_ms", "Integer", "Simulated authorization response time in ms", "482"),
    ],
}


def create_workbook() -> Path:
    wb = Workbook()
    overview = wb.active
    overview.title = "Read Me"
    overview.append(["AEGIS · CREDIT CARD FRAUD INTELLIGENCE"])
    overview.append(["All records in this workbook describe a synthetic educational dataset. No real payment card numbers or personal data are used."])
    overview.append(["Raw CSVs include injected defects. This dictionary documents intended clean-table fields."])
    overview.append(["Currency: INR | Timestamps: UTC | Fraud labels and signal patterns are programmatically generated."])
    overview.column_dimensions["A"].width = 110
    overview.merge_cells("A1:F1")
    overview.merge_cells("A2:F2")
    overview.merge_cells("A3:F3")
    overview.merge_cells("A4:F4")
    overview["A1"].font = Font(name="Aptos Display", size=16, bold=True, color="FFFFFF")
    overview["A1"].fill = PatternFill("solid", fgColor="102B3D")
    for row in [2, 3, 4]:
        overview.cell(row, 1).font = Font(name="Aptos", size=11, color="29485C")
        overview.cell(row, 1).alignment = Alignment(wrap_text=True, vertical="center")
        overview.row_dimensions[row].height = 26

    for sheet_name, rows in SCHEMAS.items():
        ws = wb.create_sheet(sheet_name)
        ws.append([f"{sheet_name.upper()} · DATA DICTIONARY"])
        ws.merge_cells("A1:D1")
        ws["A1"].font = Font(name="Aptos Display", size=14, bold=True, color="FFFFFF")
        ws["A1"].fill = PatternFill("solid", fgColor="102B3D")
        ws.append(["Column", "Type", "Description / rule", "Example"])
        for row in rows:
            ws.append(list(row))
        for cell in ws[2]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="17695F")
            cell.alignment = Alignment(vertical="center")
        for row in ws.iter_rows(min_row=3):
            for cell in row:
                cell.font = Font(name="Aptos", size=10, color="183348")
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                cell.border = Border(bottom=Side(style="hair", color="D7E4E8"))
            if row[0].row % 2 == 1:
                for cell in row:
                    cell.fill = PatternFill("solid", fgColor="F0F7F6")
        for col, width in enumerate([25, 18, 65, 28], start=1):
            ws.column_dimensions[get_column_letter(col)].width = width
        ws.freeze_panes = "A3"
        ws.auto_filter.ref = f"A2:D{ws.max_row}"
        ws.row_dimensions[1].height = 28
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(f"Wrote styled workbook: {OUT}")
    return OUT


if __name__ == "__main__":
    create_workbook()
