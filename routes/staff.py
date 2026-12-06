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

staff_bp = Blueprint("staff", __name__, url_prefix="/staff")


@staff_bp.route("/")
def index():
    """List, search, and filter park staff members."""
    search = optional_str(request.args.get("search"))
    habitat_id = optional_str(request.args.get("habitat_id"))
    employment_status = optional_str(request.args.get("employment_status"))

    sql = """
        SELECT
            s.*,
            h.habitat_name
        FROM staff s
        LEFT JOIN habitats h ON s.assigned_habitat_id = h.habitat_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (s.full_name LIKE %s OR s.role LIKE %s OR s.email LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if habitat_id:
        sql += " AND s.assigned_habitat_id = %s"
        params.append(habitat_id)
    if employment_status:
        sql += " AND s.employment_status = %s"
        params.append(employment_status)

    sql += " ORDER BY s.staff_id DESC"
    staff_list = query_all(sql, params)
    habitats_list = query_all("SELECT habitat_id, habitat_name FROM habitats ORDER BY habitat_name")

    return render_template(
        "staff.html",
        staff_list=staff_list,
        habitats_list=habitats_list,
        choices=CHOICES,
        filters={
            "search": search or "",
            "habitat_id": habitat_id or "",
            "employment_status": employment_status or "",
        },
    )


def _extract_staff_form():
    return (
        require_non_empty(request.form.get("full_name"), "Full Name"),
        require_non_empty(request.form.get("role"), "Role"),
        optional_str(request.form.get("phone")),
        optional_str(request.form.get("email")),
        parse_int(request.form.get("assigned_habitat_id"), "Assigned Habitat", gt_zero=True, required=False),
        require_choice(request.form.get("employment_status"), CHOICES["staff_status"], "Employment Status"),
    )


@staff_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_staff_form()
        run_write(
            """
            INSERT INTO staff
                (full_name, role, phone, email, assigned_habitat_id, employment_status)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            data,
            f"Staff member '{data[0]}' added successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("staff.index"))


@staff_bp.route("/edit/<int:staff_id>", methods=["POST"])
def edit(staff_id):
    try:
        data = _extract_staff_form()
        run_write(
            """
            UPDATE staff
            SET full_name = %s,
                role = %s,
                phone = %s,
                email = %s,
                assigned_habitat_id = %s,
                employment_status = %s
            WHERE staff_id = %s
            """,
            data + (staff_id,),
            f"Staff member '{data[0]}' updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("staff.index"))


@staff_bp.route("/delete/<int:staff_id>", methods=["POST"])
def delete(staff_id):
    run_write(
        "DELETE FROM staff WHERE staff_id = %s",
        (staff_id,),
        f"Staff member #{staff_id} deleted successfully.",
    )
    return redirect(url_for("staff.index"))
