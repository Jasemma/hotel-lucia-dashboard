# Hotel Lucia reservation dashboard

[Open dashboard](https://jasemma.github.io/hotel-lucia-dashboard/)

A static HTML, CSS and JavaScript dashboard for the hotel reservation extract, with a beige, white, pale yellow and pale orange theme.

## Features

- Date filters using arrival, booking or departure dates
- Channel, source and room filters
- Reservation revenue, reservation counts, room nights, average stay and lead time
- Booking trends, source share, room mix, stay length and arrival weekday charts
- Searchable, sortable, paginated reservation table
- CSV export of filtered and searched results

## Files

| File | Purpose |
| --- | --- |
| `index.html` | Dashboard layout |
| `style.css` | Styling and responsive layouts |
| `app.js` | Filters, calculations, charts, table and CSV export |
| `data.js` | Fixed reservation snapshot |
| `prepare_data.py` | Excel extraction and preparation |
| `icon.svg` | Browser icon |
| `.nojekyll` | Serve files without Jekyll processing |

## Prepare the data

Requires Python 3.9 or later. Uses only the Python standard library; no package installation is needed.

Keep your source workbook outside the repository, then run from the repository directory:

```bash
python prepare_data.py "/path/to/HUPDXHL October 2026.xlsx"
```

On Windows, `py` can be used instead of `python`.

The script writes `data.js` beside itself by default. To choose another output:

```bash
python prepare_data.py "/path/to/input.xlsx" --output "/path/to/data.js"
```

It prints row counts, reservation revenue and room nights. Review those figures and the dashboard locally before committing a replacement `data.js`. Pushing it to `main` triggers GitHub Pages to publish the new snapshot. The dashboard does not automatically reread Excel.

### Extraction and cleaning rules

The script packages the original extraction logic into a reusable command, with column checks, finite-number validation and a USD check.

1. Read the first worksheet and map source column headers to dashboard fields.
2. Resolve Excel shared strings and inline text.
3. Convert Excel date serials to ISO dates (`YYYY-MM-DD`), dropping time-of-day. Both Excel date systems are supported.
4. Skip rows without a confirmation number; do not export confirmation identifiers.
5. Convert missing, blank or literal `NULL` categorical values to `Unspecified`.
6. Convert numeric fields to numbers. Missing or blank numeric values become zero, matching the original conversion; malformed or nonfinite values fail with the source row number.
7. Round reservation revenue to two decimal places and require USD.
8. Export only the fields used by the dashboard. Do not filter to October or remove duplicate-looking bookings: separate reservations may share identical displayed details.

Booking lead time, nights, room counts and guest counts are taken from the supplied fields. The script does not recalculate lead time, impute ADR or allocate revenue to stay dates. It does not filter statuses: all rows in the current source are Confirmed. If a future extract contains other statuses, update the dashboard labels or filter those rows deliberately before publishing.

## Metrics and limitations

| Metric | Calculation |
| --- | --- |
| Reservations | Count of selected reservation rows |
| Reservation revenue | Sum of supplied Reservation_Revenue in USD |
| Room nights | Sum of Nights × Rooms |
| Average stay | Average Nights per reservation |
| Average lead time | Average supplied Booking_Lead_Time |

Date filters include both endpoints and select full reservations using the chosen date field. Revenue includes the full value of selected reservations, including nights outside the selected date range; it is not recognised stay-night revenue.

The original snapshot has 733 reservations, **$195,077.20** in reservation revenue and **1,738 room nights**. Arrival dates span 25 September–27 November 2026 despite the October filename. Running the preparation script against that workbook was verified to reproduce every exported field in all 733 published records.

All source ADR values are zero, so ADR is omitted. Room inventory is unavailable, so occupancy and RevPAR are omitted. Revenue summary cards display whole dollars; the table and export retain cents.

## Run locally

Open `index.html` in a browser. No build step or application dependencies are needed.

## GitHub Pages

In **Settings → Pages**, use **Deploy from a branch**, select **main**, then **/ (root)** and save. Deployment progress is visible under **Actions**.

## Published data

This is a public repository and website. The underlying data file and CSV export are accessible to visitors. The source workbook is not included, and confirmation identifiers are omitted.
