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

attractions_bp = Blueprint("attractions", __name__, url_prefix="/attractions")


@attractions_bp.route("/")
def index():
    """List, search, and filter park attractions."""
    search = optional_str(request.args.get("search"))
    status = optional_str(request.args.get("status"))

    sql = """
        SELECT
            a.*,
            COUNT(va.activity_id) AS scheduled_activities
        FROM attractions a
        LEFT JOIN visitor_activities va ON a.attraction_id = va.attraction_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (a.attraction_name LIKE %s OR a.location LIKE %s OR a.description LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if status:
        sql += " AND a.status = %s"
        params.append(status)

    sql += " GROUP BY a.attraction_id ORDER BY a.attraction_id DESC"
    attractions = query_all(sql, params)

    return render_template(
        "attractions.html",
        attractions=attractions,
        choices=CHOICES,
        filters={"search": search or "", "status": status or ""},
    )


def _extract_attraction_form():
    return (
        require_non_empty(request.form.get("attraction_name"), "Attraction Name"),
        optional_str(request.form.get("description")),
        optional_str(request.form.get("location")),
        parse_int(request.form.get("capacity"), "Capacity", gt_zero=True),
        require_choice(request.form.get("status"), CHOICES["attraction_status"], "Status"),
    )


@attractions_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_attraction_form()
        run_write(
            """
            INSERT INTO attractions
                (attraction_name, description, location, capacity, status)
            VALUES (%s, %s, %s, %s, %s)
            """,
            data,
            f"Attraction '{data[0]}' added successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("attractions.index"))


@attractions_bp.route("/edit/<int:attraction_id>", methods=["POST"])
def edit(attraction_id):
    try:
        data = _extract_attraction_form()
        run_write(
            """
            UPDATE attractions
            SET attraction_name = %s,
                description = %s,
                location = %s,
                capacity = %s,
                status = %s
            WHERE attraction_id = %s
            """,
            data + (attraction_id,),
            f"Attraction '{data[0]}' updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("attractions.index"))


@attractions_bp.route("/delete/<int:attraction_id>", methods=["POST"])
def delete(attraction_id):
    run_write(
        "DELETE FROM attractions WHERE attraction_id = %s",
        (attraction_id,),
        f"Attraction #{attraction_id} deleted successfully.",
    )
    return redirect(url_for("attractions.index"))
