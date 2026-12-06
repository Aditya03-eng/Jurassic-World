from flask import Blueprint, flash, redirect, render_template, request, url_for

from database import query_all
from routes.helpers import (
    ValidationError,
    optional_str,
    parse_date,
    parse_int,
    run_write,
)

veterinary_bp = Blueprint("veterinary", __name__, url_prefix="/veterinary")


@veterinary_bp.route("/")
def index():
    """List, search, and filter veterinary examination records."""
    search = optional_str(request.args.get("search"))
    dinosaur_id = optional_str(request.args.get("dinosaur_id"))
    staff_id = optional_str(request.args.get("staff_id"))

    sql = """
        SELECT
            v.*,
            d.dinosaur_name,
            s.full_name AS staff_name,
            s.role AS staff_role
        FROM veterinary_records v
        JOIN dinosaurs d ON v.dinosaur_id = d.dinosaur_id
        JOIN staff s ON v.staff_id = s.staff_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (d.dinosaur_name LIKE %s OR v.diagnosis LIKE %s OR v.treatment LIKE %s OR s.full_name LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like, like])
    if dinosaur_id:
        sql += " AND v.dinosaur_id = %s"
        params.append(dinosaur_id)
    if staff_id:
        sql += " AND v.staff_id = %s"
        params.append(staff_id)

    sql += " ORDER BY v.examination_date DESC, v.record_id DESC"
    records = query_all(sql, params)
    dinosaurs_list = query_all("SELECT dinosaur_id, dinosaur_name FROM dinosaurs ORDER BY dinosaur_name")
    staff_list = query_all("SELECT staff_id, full_name, role FROM staff ORDER BY full_name")

    return render_template(
        "veterinary.html",
        records=records,
        dinosaurs_list=dinosaurs_list,
        staff_list=staff_list,
        filters={
            "search": search or "",
            "dinosaur_id": dinosaur_id or "",
            "staff_id": staff_id or "",
        },
    )


def _extract_vet_form():
    return (
        parse_int(request.form.get("dinosaur_id"), "Dinosaur", gt_zero=True),
        parse_int(request.form.get("staff_id"), "Veterinarian / Staff", gt_zero=True),
        parse_date(request.form.get("examination_date"), "Examination Date"),
        optional_str(request.form.get("diagnosis")),
        optional_str(request.form.get("treatment")),
        parse_date(request.form.get("next_checkup"), "Next Checkup", required=False),
    )


@veterinary_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_vet_form()
        run_write(
            """
            INSERT INTO veterinary_records
                (dinosaur_id, staff_id, examination_date, diagnosis, treatment, next_checkup)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            data,
            "Veterinary record added successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("veterinary.index"))


@veterinary_bp.route("/edit/<int:record_id>", methods=["POST"])
def edit(record_id):
    try:
        data = _extract_vet_form()
        run_write(
            """
            UPDATE veterinary_records
            SET dinosaur_id = %s,
                staff_id = %s,
                examination_date = %s,
                diagnosis = %s,
                treatment = %s,
                next_checkup = %s
            WHERE record_id = %s
            """,
            data + (record_id,),
            f"Veterinary record #{record_id} updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("veterinary.index"))


@veterinary_bp.route("/delete/<int:record_id>", methods=["POST"])
def delete(record_id):
    run_write(
        "DELETE FROM veterinary_records WHERE record_id = %s",
        (record_id,),
        f"Veterinary record #{record_id} deleted successfully.",
    )
    return redirect(url_for("veterinary.index"))
