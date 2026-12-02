# Import 1,000 demo users and login events

This patch addresses the dashboard's 3-user issue without hardcoding the KPI.

## What was wrong

- `backend/app/utils/sample_data.py` seeds only `admin`, `john`, and `sara`.
- Its `if db.query(User).count(): return` guard prevents any further sample seeding once a user exists.
- `frontend/src/pages/DashboardPage.jsx` used a hardcoded `total_users: 3` fallback when the dashboard API request failed.
- The existing CSV contains 1,000 login events but only 859 unique student usernames.

## What this patch changes

1. Adds `backend/app/utils/import_demo_data.py`.
   - Creates accounts for all 859 distinct usernames in the CSV.
   - Adds clearly labelled synthetic demo accounts until the database has 1,000 users.
   - Imports the 1,000 CSV login events and links them to the matching student accounts.
   - Can be run repeatedly: it skips existing usernames and login-event fingerprints.
   - Does not delete existing users or events.
   - Generates random password hashes for imported demo accounts. These accounts are for dashboard/demo analytics and their passwords are not provided.
2. Updates `frontend/src/pages/DashboardPage.jsx` so API failures show an error notice instead of pretending that the dashboard contains 3 users.

## Apply the patch

Copy the files from this patch ZIP into the matching locations in your project, overwriting `frontend/src/pages/DashboardPage.jsx` and adding the new backend importer.

Keep your own `backend/.env` file. Do not replace it with any `.env` from an archive.

## Run the importer

1. Stop the backend server with `Ctrl+C` so SQLite is not locked.
2. Open PowerShell in the project root.
3. Run:

```powershell
cd .\backend
python -m app.utils.import_demo_data
```

Run this from the `backend` directory so the application reads the same `backend/.env` and `DATABASE_URL` used by the backend server.

Expected output for the supplied CSV and the original three seeded users:

```text
Database users: 1000
New login events imported: 1000
Import complete. Synthetic demo accounts have random passwords and are not intended for login.
```

If your database already contains more than 1,000 users, the importer stops without deleting any accounts. Back up the database before running any data import.

## Restart and verify

Start the backend again using your usual command, then refresh the frontend. The `Total Users` card reads `COUNT(users.id)` from `/api/security/dashboard/summary`; it is not set to a fixed number.

You can verify the count with SQLite:

```sql
SELECT COUNT(*) AS total_users FROM users;
SELECT COUNT(*) AS login_events FROM login_events;
SELECT COUNT(DISTINCT username) AS unique_login_usernames FROM login_events;
```

The imported IP addresses and login events are synthetic test data, not real authentication activity.
