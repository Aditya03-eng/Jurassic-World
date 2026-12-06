from flask import Blueprint, flash, redirect, render_template, request, url_for

from config import CHOICES
from database import query_all
from routes.helpers import (
    ValidationError,
    optional_str,
    parse_datetime,
    parse_int,
    require_choice,
    run_write,
)

activities_bp = Blueprint("activities", __name__, url_prefix="/activities")


@activities_bp.route("/")
def index():
    """List, search, and filter visitor activities linked to bookings and attractions."""
    search = optional_str(request.args.get("search"))
    attraction_id = optional_str(request.args.get("attraction_id"))
    activity_status = optional_str(request.args.get("activity_status"))

    sql = """
        SELECT
            va.*,
            DATE_FORMAT(va.scheduled_time, '%Y-%m-%dT%H:%i') AS scheduled_time_input,
            b.visit_date,
            b.ticket_type,
            v.full_name AS visitor_name,
            a.attraction_name,
            a.location AS attraction_location
        FROM visitor_activities va
        JOIN bookings b ON va.booking_id = b.booking_id
        JOIN visitors v ON b.visitor_id = v.visitor_id
        JOIN attractions a ON va.attraction_id = a.attraction_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (v.full_name LIKE %s OR a.attraction_name LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like])
    if attraction_id:
        sql += " AND va.attraction_id = %s"
        params.append(attraction_id)
    if activity_status:
        sql += " AND va.activity_status = %s"
        params.append(activity_status)

    sql += " ORDER BY va.scheduled_time DESC, va.activity_id DESC"
    activities = query_all(sql, params)
    bookings_list = query_all(
        """
        SELECT b.booking_id, b.visit_date, b.ticket_type, v.full_name AS visitor_name
        FROM bookings b
        JOIN visitors v ON b.visitor_id = v.visitor_id
        ORDER BY b.booking_id DESC
        """
    )
    attractions_list = query_all("SELECT attraction_id, attraction_name FROM attractions ORDER BY attraction_name")

    return render_template(
        "activities.html",
        activities=activities,
        bookings_list=bookings_list,
        attractions_list=attractions_list,
        choices=CHOICES,
        filters={
            "search": search or "",
            "attraction_id": attraction_id or "",
            "activity_status": activity_status or "",
        },
    )


def _extract_activity_form():
    return (
        parse_int(request.form.get("booking_id"), "Booking", gt_zero=True),
        parse_int(request.form.get("attraction_id"), "Attraction", gt_zero=True),
        parse_datetime(request.form.get("scheduled_time"), "Scheduled Time", required=False),
        parse_int(request.form.get("participants_count"), "Participants Count", gt_zero=True),
        require_choice(request.form.get("activity_status"), CHOICES["activity_status"], "Activity Status"),
    )


@activities_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_activity_form()
        run_write(
            """
            INSERT INTO visitor_activities
                (booking_id, attraction_id, scheduled_time, participants_count, activity_status)
            VALUES (%s, %s, %s, %s, %s)
            """,
            data,
            "Visitor activity scheduled successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("activities.index"))


@activities_bp.route("/edit/<int:activity_id>", methods=["POST"])
def edit(activity_id):
    try:
        data = _extract_activity_form()
        run_write(
            """
            UPDATE visitor_activities
            SET booking_id = %s,
                attraction_id = %s,
                scheduled_time = %s,
                participants_count = %s,
                activity_status = %s
            WHERE activity_id = %s
            """,
            data + (activity_id,),
            f"Visitor activity #{activity_id} updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("activities.index"))


@activities_bp.route("/delete/<int:activity_id>", methods=["POST"])
def delete(activity_id):
    run_write(
        "DELETE FROM visitor_activities WHERE activity_id = %s",
        (activity_id,),
        f"Visitor activity #{activity_id} deleted successfully.",
    )
    return redirect(url_for("activities.index"))
