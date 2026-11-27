"""Flask application and REST API for JobTrack."""

from flask import Flask, jsonify, render_template, request

import database


app = Flask(__name__)

database.init_db()


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/jobs")
def list_jobs():
    status_filter = request.args.get("status")
    search_filter = request.args.get("search")
    jobs = database.get_all_jobs(
        status_filter=status_filter or None,
        search_filter=search_filter or None,
    )
    return jsonify(jobs)


@app.get("/api/stats")
def application_stats():
    return jsonify(database.get_stats())


@app.post("/api/jobs")
def create_job():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Request body must be a JSON object"), 400

    required_fields = ("company", "role", "status", "applied_date")
    if any(
        not isinstance(data.get(field), str) or not data[field].strip()
        for field in required_fields
    ):
        return jsonify(error="company, role, status, and applied_date are required"), 400

    notes = data.get("notes", "")
    if not isinstance(notes, str):
        return jsonify(error="notes must be a string"), 400

    job_id = database.add_job(
        data["company"],
        data["role"],
        data["status"],
        data["applied_date"],
        notes,
    )
    return jsonify(id=job_id), 201


@app.put("/api/jobs/<int:job_id>")
def change_job_status(job_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("new_status"), str):
        return jsonify(error="new_status is required"), 400

    new_status = data["new_status"].strip()
    if not new_status:
        return jsonify(error="new_status cannot be empty"), 400

    if not database.update_status(job_id, new_status):
        return jsonify(error="Application not found"), 404
    return jsonify(message="Application status updated")


@app.delete("/api/jobs/<int:job_id>")
def remove_job(job_id):
    if not database.delete_job(job_id):
        return jsonify(error="Application not found"), 404
    return jsonify(message="Application deleted")


if __name__ == "__main__":
    app.run()
