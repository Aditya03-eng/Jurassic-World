from flask import Blueprint, flash, redirect, render_template, request, url_for

from database import query_all
from routes.helpers import (
    ValidationError,
    optional_str,
    require_non_empty,
    run_write,
)

visitors_bp = Blueprint("visitors", __name__, url_prefix="/visitors")


@visitors_bp.route("/")
def index():
    """List and search park visitors along with their booking count."""
    search = optional_str(request.args.get("search"))

    sql = """
        SELECT
            v.*,
            COUNT(b.booking_id) AS booking_count
        FROM visitors v
        LEFT JOIN bookings b ON v.visitor_id = b.visitor_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (v.full_name LIKE %s OR v.email LIKE %s OR v.phone LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])

    sql += " GROUP BY v.visitor_id ORDER BY v.visitor_id DESC"
    visitors = query_all(sql, params)

    return render_template(
        "visitors.html",
        visitors=visitors,
        filters={"search": search or ""},
    )


def _extract_visitor_form():
    return (
        require_non_empty(request.form.get("full_name"), "Full Name"),
        optional_str(request.form.get("email")),
        optional_str(request.form.get("phone")),
    )


@visitors_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_visitor_form()
        run_write(
            "INSERT INTO visitors (full_name, email, phone) VALUES (%s, %s, %s)",
            data,
            f"Visitor '{data[0]}' added successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("visitors.index"))


@visitors_bp.route("/edit/<int:visitor_id>", methods=["POST"])
def edit(visitor_id):
    try:
        data = _extract_visitor_form()
        run_write(
            """
            UPDATE visitors
            SET full_name = %s, email = %s, phone = %s
            WHERE visitor_id = %s
            """,
            data + (visitor_id,),
            f"Visitor '{data[0]}' updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("visitors.index"))


@visitors_bp.route("/delete/<int:visitor_id>", methods=["POST"])
def delete(visitor_id):
    run_write(
        "DELETE FROM visitors WHERE visitor_id = %s",
        (visitor_id,),
        f"Visitor #{visitor_id} deleted successfully.",
    )
    return redirect(url_for("visitors.index"))
