from flask import Blueprint, flash, redirect, render_template, request, url_for

from config import CHOICES
from database import query_all
from routes.helpers import (
    ValidationError,
    optional_str,
    parse_datetime,
    parse_int,
    require_choice,
    require_non_empty,
    run_write,
)

incidents_bp = Blueprint("incidents", __name__, url_prefix="/incidents")


@incidents_bp.route("/")
def index():
    """List, search, and filter park security incidents."""
    search = optional_str(request.args.get("search"))
    severity = optional_str(request.args.get("severity"))
    resolution_status = optional_str(request.args.get("resolution_status"))
    habitat_id = optional_str(request.args.get("habitat_id"))

    sql = """
        SELECT
            i.*,
            DATE_FORMAT(i.incident_datetime, '%Y-%m-%dT%H:%i') AS incident_datetime_input,
            h.habitat_name,
            d.dinosaur_name,
            s.full_name AS staff_name
        FROM incidents i
        JOIN habitats h ON i.habitat_id = h.habitat_id
        LEFT JOIN dinosaurs d ON i.dinosaur_id = d.dinosaur_id
        JOIN staff s ON i.reported_by_staff_id = s.staff_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (i.incident_type LIKE %s OR i.description LIKE %s OR h.habitat_name LIKE %s OR s.full_name LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like, like])
    if severity:
        sql += " AND i.severity = %s"
        params.append(severity)
    if resolution_status:
        sql += " AND i.resolution_status = %s"
        params.append(resolution_status)
    if habitat_id:
        sql += " AND i.habitat_id = %s"
        params.append(habitat_id)

    sql += " ORDER BY i.incident_datetime DESC, i.incident_id DESC"
    incidents = query_all(sql, params)
    habitats_list = query_all("SELECT habitat_id, habitat_name FROM habitats ORDER BY habitat_name")
    dinosaurs_list = query_all("SELECT dinosaur_id, dinosaur_name FROM dinosaurs ORDER BY dinosaur_name")
    staff_list = query_all("SELECT staff_id, full_name, role FROM staff ORDER BY full_name")

    return render_template(
        "incidents.html",
        incidents=incidents,
        habitats_list=habitats_list,
        dinosaurs_list=dinosaurs_list,
        staff_list=staff_list,
        choices=CHOICES,
        filters={
            "search": search or "",
            "severity": severity or "",
            "resolution_status": resolution_status or "",
            "habitat_id": habitat_id or "",
        },
    )


def _extract_incident_form():
    return (
        parse_int(request.form.get("habitat_id"), "Habitat", gt_zero=True),
        parse_int(request.form.get("dinosaur_id"), "Dinosaur", gt_zero=True, required=False),
        parse_int(request.form.get("reported_by_staff_id"), "Reported By Staff", gt_zero=True),
        require_non_empty(request.form.get("incident_type"), "Incident Type"),
        optional_str(request.form.get("description")),
        parse_datetime(request.form.get("incident_datetime"), "Incident Date & Time"),
        require_choice(request.form.get("severity"), CHOICES["incident_severity"], "Severity", required=False),
        require_choice(request.form.get("resolution_status"), CHOICES["incident_resolution"], "Resolution Status"),
    )


@incidents_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_incident_form()
        run_write(
            """
            INSERT INTO incidents
                (habitat_id, dinosaur_id, reported_by_staff_id, incident_type,
                 description, incident_datetime, severity, resolution_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            data,
            "Security incident logged successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("incidents.index"))


@incidents_bp.route("/edit/<int:incident_id>", methods=["POST"])
def edit(incident_id):
    try:
        data = _extract_incident_form()
        run_write(
            """
            UPDATE incidents
            SET habitat_id = %s,
                dinosaur_id = %s,
                reported_by_staff_id = %s,
                incident_type = %s,
                description = %s,
                incident_datetime = %s,
                severity = %s,
                resolution_status = %s
            WHERE incident_id = %s
            """,
            data + (incident_id,),
            f"Incident #{incident_id} updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("incidents.index"))


@incidents_bp.route("/delete/<int:incident_id>", methods=["POST"])
def delete(incident_id):
    run_write(
        "DELETE FROM incidents WHERE incident_id = %s",
        (incident_id,),
        f"Incident #{incident_id} deleted successfully.",
    )
    return redirect(url_for("incidents.index"))
