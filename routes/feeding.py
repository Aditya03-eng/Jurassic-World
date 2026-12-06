from flask import Blueprint, flash, redirect, render_template, request, url_for

from database import query_all
from routes.helpers import (
    ValidationError,
    optional_str,
    parse_decimal,
    parse_int,
    parse_time,
    require_non_empty,
    run_write,
)

feeding_bp = Blueprint("feeding", __name__, url_prefix="/feeding")


@feeding_bp.route("/")
def index():
    """List, search, and filter dinosaur feeding schedules."""
    search = optional_str(request.args.get("search"))
    dinosaur_id = optional_str(request.args.get("dinosaur_id"))
    frequency = optional_str(request.args.get("frequency"))

    sql = """
        SELECT
            f.*,
            TIME_FORMAT(f.feeding_time, '%H:%i') AS feeding_time_fmt,
            d.dinosaur_name,
            sp.species_name,
            sp.diet
        FROM feeding_schedules f
        JOIN dinosaurs d ON f.dinosaur_id = d.dinosaur_id
        JOIN species sp ON d.species_id = sp.species_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (d.dinosaur_name LIKE %s OR f.food_type LIKE %s OR sp.species_name LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if dinosaur_id:
        sql += " AND f.dinosaur_id = %s"
        params.append(dinosaur_id)
    if frequency:
        sql += " AND f.frequency = %s"
        params.append(frequency)

    sql += " ORDER BY f.feeding_time ASC, f.feeding_id DESC"
    schedules = query_all(sql, params)
    dinosaurs_list = query_all("SELECT dinosaur_id, dinosaur_name FROM dinosaurs ORDER BY dinosaur_name")
    frequencies = query_all("SELECT DISTINCT frequency FROM feeding_schedules WHERE frequency IS NOT NULL ORDER BY frequency")

    return render_template(
        "feeding.html",
        schedules=schedules,
        dinosaurs_list=dinosaurs_list,
        frequencies=[row["frequency"] for row in frequencies],
        filters={
            "search": search or "",
            "dinosaur_id": dinosaur_id or "",
            "frequency": frequency or "",
        },
    )


def _extract_feeding_form():
    return (
        parse_int(request.form.get("dinosaur_id"), "Dinosaur", gt_zero=True),
        require_non_empty(request.form.get("food_type"), "Food Type"),
        parse_decimal(request.form.get("quantity_kg"), "Quantity (kg)", gt_zero=True),
        parse_time(request.form.get("feeding_time"), "Feeding Time"),
        optional_str(request.form.get("frequency")),
    )


@feeding_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_feeding_form()
        run_write(
            """
            INSERT INTO feeding_schedules
                (dinosaur_id, food_type, quantity_kg, feeding_time, frequency)
            VALUES (%s, %s, %s, %s, %s)
            """,
            data,
            "Feeding schedule added successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("feeding.index"))


@feeding_bp.route("/edit/<int:feeding_id>", methods=["POST"])
def edit(feeding_id):
    try:
        data = _extract_feeding_form()
        run_write(
            """
            UPDATE feeding_schedules
            SET dinosaur_id = %s,
                food_type = %s,
                quantity_kg = %s,
                feeding_time = %s,
                frequency = %s
            WHERE feeding_id = %s
            """,
            data + (feeding_id,),
            f"Feeding schedule #{feeding_id} updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("feeding.index"))


@feeding_bp.route("/delete/<int:feeding_id>", methods=["POST"])
def delete(feeding_id):
    run_write(
        "DELETE FROM feeding_schedules WHERE feeding_id = %s",
        (feeding_id,),
        f"Feeding schedule #{feeding_id} deleted successfully.",
    )
    return redirect(url_for("feeding.index"))
