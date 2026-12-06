from flask import Blueprint, flash, redirect, render_template, request, url_for

from config import CHOICES
from database import query_all
from routes.helpers import (
    ValidationError,
    optional_str,
    parse_date,
    parse_int,
    require_choice,
    run_write,
)

breeding_bp = Blueprint("breeding", __name__, url_prefix="/breeding")


@breeding_bp.route("/")
def index():
    """List, search, and filter dinosaur breeding records."""
    search = optional_str(request.args.get("search"))
    status = optional_str(request.args.get("status"))

    sql = """
        SELECT
            br.*,
            p1.dinosaur_name AS parent1_name,
            p2.dinosaur_name AS parent2_name,
            off.dinosaur_name AS offspring_name
        FROM breeding_records br
        JOIN dinosaurs p1 ON br.parent1_dinosaur_id = p1.dinosaur_id
        JOIN dinosaurs p2 ON br.parent2_dinosaur_id = p2.dinosaur_id
        LEFT JOIN dinosaurs off ON br.offspring_dinosaur_id = off.dinosaur_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (p1.dinosaur_name LIKE %s OR p2.dinosaur_name LIKE %s OR off.dinosaur_name LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if status:
        sql += " AND br.status = %s"
        params.append(status)

    sql += " ORDER BY br.breeding_date DESC, br.breeding_id DESC"
    records = query_all(sql, params)
    dinosaurs_list = query_all("SELECT dinosaur_id, dinosaur_name, sex FROM dinosaurs ORDER BY dinosaur_name")

    return render_template(
        "breeding.html",
        records=records,
        dinosaurs_list=dinosaurs_list,
        choices=CHOICES,
        filters={"search": search or "", "status": status or ""},
    )


def _extract_breeding_form():
    parent1 = parse_int(request.form.get("parent1_dinosaur_id"), "Parent 1 Dinosaur", gt_zero=True)
    parent2 = parse_int(request.form.get("parent2_dinosaur_id"), "Parent 2 Dinosaur", gt_zero=True)
    if parent1 == parent2:
        raise ValidationError("Parent 1 and Parent 2 must be two different dinosaurs.")

    offspring = parse_int(request.form.get("offspring_dinosaur_id"), "Offspring Dinosaur", gt_zero=True, required=False)
    if offspring is not None and offspring in (parent1, parent2):
        raise ValidationError("Offspring dinosaur cannot be the same as either parent.")

    return (
        parent1,
        parent2,
        offspring,
        parse_date(request.form.get("breeding_date"), "Breeding Date"),
        parse_date(request.form.get("expected_hatch_date"), "Expected Hatch Date", required=False),
        parse_date(request.form.get("actual_hatch_date"), "Actual Hatch Date", required=False),
        require_choice(request.form.get("status"), CHOICES["breeding_status"], "Breeding Status"),
    )


@breeding_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_breeding_form()
        run_write(
            """
            INSERT INTO breeding_records
                (parent1_dinosaur_id, parent2_dinosaur_id, offspring_dinosaur_id,
                 breeding_date, expected_hatch_date, actual_hatch_date, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            data,
            "Breeding record added successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("breeding.index"))


@breeding_bp.route("/edit/<int:breeding_id>", methods=["POST"])
def edit(breeding_id):
    try:
        data = _extract_breeding_form()
        run_write(
            """
            UPDATE breeding_records
            SET parent1_dinosaur_id = %s,
                parent2_dinosaur_id = %s,
                offspring_dinosaur_id = %s,
                breeding_date = %s,
                expected_hatch_date = %s,
                actual_hatch_date = %s,
                status = %s
            WHERE breeding_id = %s
            """,
            data + (breeding_id,),
            f"Breeding record #{breeding_id} updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("breeding.index"))


@breeding_bp.route("/delete/<int:breeding_id>", methods=["POST"])
def delete(breeding_id):
    run_write(
        "DELETE FROM breeding_records WHERE breeding_id = %s",
        (breeding_id,),
        f"Breeding record #{breeding_id} deleted successfully.",
    )
    return redirect(url_for("breeding.index"))
