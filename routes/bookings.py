from flask import Blueprint, flash, redirect, render_template, request, url_for

from config import CHOICES
from database import query_all
from routes.helpers import (
    ValidationError,
    optional_str,
    parse_date,
    parse_decimal,
    parse_int,
    require_choice,
    require_non_empty,
    run_write,
)

bookings_bp = Blueprint("bookings", __name__, url_prefix="/bookings")


@bookings_bp.route("/")
def index():
    """List, search, and filter ticket bookings."""
    search = optional_str(request.args.get("search"))
    booking_status = optional_str(request.args.get("booking_status"))
    ticket_type = optional_str(request.args.get("ticket_type"))

    sql = """
        SELECT
            b.*,
            v.full_name AS visitor_name,
            v.email AS visitor_email
        FROM bookings b
        JOIN visitors v ON b.visitor_id = v.visitor_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (v.full_name LIKE %s OR b.ticket_type LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like])
    if booking_status:
        sql += " AND b.booking_status = %s"
        params.append(booking_status)
    if ticket_type:
        sql += " AND b.ticket_type = %s"
        params.append(ticket_type)

    sql += " ORDER BY b.booking_id DESC"
    bookings = query_all(sql, params)
    visitors_list = query_all("SELECT visitor_id, full_name, email FROM visitors ORDER BY full_name")
    ticket_types = query_all("SELECT DISTINCT ticket_type FROM bookings ORDER BY ticket_type")

    return render_template(
        "bookings.html",
        bookings=bookings,
        visitors_list=visitors_list,
        ticket_types=[row["ticket_type"] for row in ticket_types],
        choices=CHOICES,
        filters={
            "search": search or "",
            "booking_status": booking_status or "",
            "ticket_type": ticket_type or "",
        },
    )


def _extract_booking_form():
    return (
        parse_int(request.form.get("visitor_id"), "Visitor", gt_zero=True),
        parse_date(request.form.get("booking_date"), "Booking Date"),
        parse_date(request.form.get("visit_date"), "Visit Date"),
        require_non_empty(request.form.get("ticket_type"), "Ticket Type"),
        parse_int(request.form.get("number_of_tickets"), "Number of Tickets", gt_zero=True),
        parse_decimal(request.form.get("total_amount"), "Total Amount", min_val=0),
        require_choice(request.form.get("booking_status"), CHOICES["booking_status"], "Booking Status"),
    )


@bookings_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_booking_form()
        run_write(
            """
            INSERT INTO bookings
                (visitor_id, booking_date, visit_date, ticket_type, number_of_tickets, total_amount, booking_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            data,
            "Booking created successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("bookings.index"))


@bookings_bp.route("/edit/<int:booking_id>", methods=["POST"])
def edit(booking_id):
    try:
        data = _extract_booking_form()
        run_write(
            """
            UPDATE bookings
            SET visitor_id = %s,
                booking_date = %s,
                visit_date = %s,
                ticket_type = %s,
                number_of_tickets = %s,
                total_amount = %s,
                booking_status = %s
            WHERE booking_id = %s
            """,
            data + (booking_id,),
            f"Booking #{booking_id} updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("bookings.index"))


@bookings_bp.route("/delete/<int:booking_id>", methods=["POST"])
def delete(booking_id):
    run_write(
        "DELETE FROM bookings WHERE booking_id = %s",
        (booking_id,),
        f"Booking #{booking_id} deleted successfully.",
    )
    return redirect(url_for("bookings.index"))
