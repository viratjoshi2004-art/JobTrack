# JobTrack

JobTrack is a simple placement and internship application tracker. Add job applications, review them in a table, filter by status, update an application's status, or delete an application.

## Tech stack

- Python 3
- Flask
- SQLite using Python's built-in `sqlite3` module
- HTML, CSS, and vanilla JavaScript

## Run locally

Use Python 3.11 or newer. From the project directory, create and activate a virtual environment if desired, then install the dependencies and start the app:

```text
pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. JobTrack creates the local `jobs.db` database when the app starts.

## API

- `GET /api/jobs` — list applications; optionally filter with `?status=` or search with `?search=`
- `POST /api/jobs` — add an application
- `PUT /api/jobs/<id>` — update an application's status
- `DELETE /api/jobs/<id>` — delete an application
- `GET /api/stats` — get application totals grouped by status
