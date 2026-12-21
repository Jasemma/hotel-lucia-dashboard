#!/usr/bin/env python3
"""Convert a reservation XLSX extract to the dashboard's data.js (stdlib only)."""
import argparse
import datetime as dt
import json
import math
import posixpath
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
TEXT_FIELDS = {
    'channel': 'Channel', 'source': 'Secondary_Source', 'room': 'Room_Type_Name',
    'rate': 'Rate_Type_Name', 'status': 'Status',
}
NUMBER_FIELDS = {
    'nights': 'Nights', 'rooms': 'Rooms', 'revenue': 'Reservation_Revenue',
    'lead': 'Booking_Lead_Time', 'guests': 'Total_Guest_Count',
}
DATE_FIELDS = {
    'booked': 'Confirm_Date', 'arrival': 'Arrival_Date', 'departure': 'Departure_Date',
}


def read_rows(path):
    """Read the first worksheet, resolving shared strings and Excel date system."""
    with zipfile.ZipFile(path) as archive:
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(si.itertext()) for si in ET.fromstring(
                archive.read('xl/sharedStrings.xml')).findall('m:si', NS)]
        workbook = ET.fromstring(archive.read('xl/workbook.xml'))
        properties = workbook.find('m:workbookPr', NS)
        use_1904 = properties is not None and properties.get('date1904') in ('1', 'true')
        epoch = dt.datetime(1904, 1, 1) if use_1904 else dt.datetime(1899, 12, 30)
        sheet = workbook.find('m:sheets', NS)[0]
        relationships = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        target = next(r.get('Target') for r in relationships if r.get('Id') == sheet.get(REL))
        sheet_path = target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/' + target)
        root = ET.fromstring(archive.read(sheet_path))
        rows = []
        for row in root.findall('m:sheetData/m:row', NS):
            values = {}
            for cell in row:
                value_node = cell.find('m:v', NS)
                value = value_node.text if value_node is not None else None
                if cell.get('t') == 's' and value is not None:
                    value = strings[int(value)]
                elif cell.get('t') == 'inlineStr':
                    value = ''.join(cell.find('m:is', NS).itertext())
                column = ''.join(c for c in cell.get('r', '') if c.isalpha())
                values[column] = value
            rows.append(values)
    if not rows:
        raise ValueError('The first worksheet is empty.')
    headers = rows[0]
    required = {'Confirm_Number', 'Currency', *TEXT_FIELDS.values(),
                *NUMBER_FIELDS.values(), *DATE_FIELDS.values()}
    missing = required - set(headers.values())
    if missing:
        raise ValueError('Missing required columns: ' + ', '.join(sorted(missing)))
    return [{headers[c]: value for c, value in row.items() if c in headers}
            for row in rows[1:]], epoch


def prepare_data(path):
    rows, epoch = read_rows(path)
    records = []
    skipped = 0
    for index, row in enumerate(rows, start=2):
        # Same inclusion rule as the original conversion. Identifiers are never exported.
        if not row.get('Confirm_Number'):
            skipped += 1
            continue
        if row.get('Currency') != 'USD':
            raise ValueError(f'Row {index}: the dashboard requires USD amounts.')
        record = {}
        try:
            for key, column in DATE_FIELDS.items():
                record[key] = (epoch + dt.timedelta(days=float(row[column]))).date().isoformat()
            for key, column in TEXT_FIELDS.items():
                value = row.get(column)
                record[key] = value if value not in (None, '', 'NULL') else 'Unspecified'
            for key, column in NUMBER_FIELDS.items():
                value = float(row.get(column) or 0)
                if not math.isfinite(value):
                    raise ValueError(f'{column} must be finite')
                record[key] = round(value, 2) if key == 'revenue' else value
        except (TypeError, ValueError, KeyError, OverflowError) as error:
            raise ValueError(f'Row {index}: {error}') from error
        records.append(record)
    return records, skipped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='Source .xlsx file (first worksheet)')
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('data.js'))
    args = parser.parse_args()
    records, skipped = prepare_data(args.input)
    # Escape HTML-sensitive characters so the payload remains safe if embedded later.
    payload = json.dumps(records, separators=(',', ':'), allow_nan=False)
    payload = payload.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    args.output.write_text('window.RESERVATIONS = ' + payload + ';\n', encoding='utf-8')
    print(json.dumps({
        'reservations': len(records), 'skipped_rows_without_confirmation': skipped,
        'revenue_usd': round(sum(r['revenue'] for r in records), 2),
        'room_nights': sum(r['nights'] * r['rooms'] for r in records),
        'output': str(args.output),
    }, indent=2))


if __name__ == '__main__':
    main()
