# Hotel Lucia reservation dashboard

An interactive, browser-based dashboard for the October 2026 reservation extract.

## Features

- Date, channel, source and room filters
- Reservation, revenue, room-night and booking lead-time summaries
- Interactive charts and searchable, sortable reservation table
- CSV export of filtered results

## Hosting on GitHub Pages

Upload the files in this folder to a GitHub repository. Under **Settings → Pages**, select **Deploy from a branch**, then **main** and **/ (root)**. Save and wait for the deployment to complete.

Open `index.html` in a browser to use the dashboard locally. No build step or dependencies are required.

## Data

The dashboard contains a fixed snapshot of 733 confirmed reservations. Amounts are in USD. Date filters select complete reservations, rather than allocating revenue to individual stay nights. ADR, occupancy and RevPAR are excluded because the necessary source values or inventory are unavailable.
