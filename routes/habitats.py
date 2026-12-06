from flask import Blueprint, flash, redirect, render_template, request, url_for

from config import CHOICES
from database import query_all
from routes.helpers import (
    ValidationError,
    optional_str,
    parse_int,
    require_choice,
    require_non_empty,
    run_write,
)

habitats_bp = Blueprint("habitats", __name__, url_prefix="/habitats")


@habitats_bp.route("/")
def index():
    """List habitats with real-time dinosaur occupancy counts."""
    search = optional_str(request.args.get("search"))
    security_level = optional_str(request.args.get("security_level"))
    status = optional_str(request.args.get("status"))

    sql = """
        SELECT
            h.*,
            COUNT(CASE WHEN d.status = 'Alive' THEN 1 END) AS occupancy
        FROM habitats h
        LEFT JOIN dinosaurs d ON h.habitat_id = d.habitat_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (h.habitat_name LIKE %s OR h.habitat_type LIKE %s OR h.location LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if security_level:
        sql += " AND h.security_level = %s"
        params.append(security_level)
    if status:
        sql += " AND h.status = %s"
        params.append(status)

    sql += " GROUP BY h.habitat_id ORDER BY h.habitat_id DESC"
    habitats = query_all(sql, params)

    return render_template(
        "habitats.html",
        habitats=habitats,
        choices=CHOICES,
        filters={
            "search": search or "",
            "security_level": security_level or "",
            "status": status or "",
        },
    )


def _extract_habitat_form():
    return (
        require_non_empty(request.form.get("habitat_name"), "Habitat Name"),
        optional_str(request.form.get("habitat_type")),
        parse_int(request.form.get("capacity"), "Capacity", gt_zero=True),
        require_choice(request.form.get("security_level"), CHOICES["habitat_security"], "Security Level", required=False),
        optional_str(request.form.get("location")),
        require_choice(request.form.get("status"), CHOICES["habitat_status"], "Status"),
    )


@habitats_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_habitat_form()
        run_write(
            """
            INSERT INTO habitats
                (habitat_name, habitat_type, capacity, security_level, location, status)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            data,
            f"Habitat '{data[0]}' added successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("habitats.index"))


@habitats_bp.route("/edit/<int:habitat_id>", methods=["POST"])
def edit(habitat_id):
    try:
        data = _extract_habitat_form()
        run_write(
            """
            UPDATE habitats
            SET habitat_name = %s,
                habitat_type = %s,
                capacity = %s,
                security_level = %s,
                location = %s,
                status = %s
            WHERE habitat_id = %s
            """,
            data + (habitat_id,),
            f"Habitat '{data[0]}' updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("habitats.index"))


@habitats_bp.route("/delete/<int:habitat_id>", methods=["POST"])
def delete(habitat_id):
    run_write(
        "DELETE FROM habitats WHERE habitat_id = %s",
        (habitat_id,),
        f"Habitat #{habitat_id} deleted successfully.",
    )
    return redirect(url_for("habitats.index"))
