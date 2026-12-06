from flask import Blueprint, flash, redirect, render_template, request, url_for

from config import CHOICES
from database import query_all
from routes.helpers import (
    ValidationError,
    optional_str,
    parse_date,
    parse_int,
    require_choice,
    require_non_empty,
    run_write,
)

dinosaurs_bp = Blueprint("dinosaurs", __name__, url_prefix="/dinosaurs")


@dinosaurs_bp.route("/")
def index():
    """List, search, and filter dinosaurs with species and habitat JOINs."""
    search = optional_str(request.args.get("search"))
    species_id = optional_str(request.args.get("species_id"))
    habitat_id = optional_str(request.args.get("habitat_id"))
    health_status = optional_str(request.args.get("health_status"))
    status = optional_str(request.args.get("status"))

    sql = """
        SELECT
            d.*,
            sp.species_name,
            sp.diet,
            h.habitat_name
        FROM dinosaurs d
        JOIN species sp ON d.species_id = sp.species_id
        LEFT JOIN habitats h ON d.habitat_id = h.habitat_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (d.dinosaur_name LIKE %s OR sp.species_name LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like])
    if species_id:
        sql += " AND d.species_id = %s"
        params.append(species_id)
    if habitat_id:
        sql += " AND d.habitat_id = %s"
        params.append(habitat_id)
    if health_status:
        sql += " AND d.health_status = %s"
        params.append(health_status)
    if status:
        sql += " AND d.status = %s"
        params.append(status)

    sql += " ORDER BY d.dinosaur_id DESC"

    dinosaurs = query_all(sql, params)
    species_list = query_all("SELECT species_id, species_name FROM species ORDER BY species_name")
    habitats_list = query_all("SELECT habitat_id, habitat_name, capacity FROM habitats ORDER BY habitat_name")

    return render_template(
        "dinosaurs.html",
        dinosaurs=dinosaurs,
        species_list=species_list,
        habitats_list=habitats_list,
        choices=CHOICES,
        filters={
            "search": search or "",
            "species_id": species_id or "",
            "habitat_id": habitat_id or "",
            "health_status": health_status or "",
            "status": status or "",
        },
    )


def _extract_dinosaur_form():
    return (
        require_non_empty(request.form.get("dinosaur_name"), "Dinosaur Name"),
        parse_int(request.form.get("species_id"), "Species", gt_zero=True),
        parse_int(request.form.get("habitat_id"), "Habitat", gt_zero=True, required=False),
        require_choice(request.form.get("sex"), CHOICES["dino_sex"], "Sex", required=False),
        parse_date(request.form.get("birth_date"), "Birth Date", required=False),
        require_choice(request.form.get("health_status"), CHOICES["dino_health"], "Health Status"),
        require_choice(request.form.get("status"), CHOICES["dino_status"], "Status"),
    )


@dinosaurs_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_dinosaur_form()
        run_write(
            """
            INSERT INTO dinosaurs
                (dinosaur_name, species_id, habitat_id, sex, birth_date, health_status, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            data,
            f"Dinosaur '{data[0]}' added successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("dinosaurs.index"))


@dinosaurs_bp.route("/edit/<int:dinosaur_id>", methods=["POST"])
def edit(dinosaur_id):
    try:
        data = _extract_dinosaur_form()
        run_write(
            """
            UPDATE dinosaurs
            SET dinosaur_name = %s,
                species_id = %s,
                habitat_id = %s,
                sex = %s,
                birth_date = %s,
                health_status = %s,
                status = %s
            WHERE dinosaur_id = %s
            """,
            data + (dinosaur_id,),
            f"Dinosaur '{data[0]}' updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("dinosaurs.index"))


@dinosaurs_bp.route("/delete/<int:dinosaur_id>", methods=["POST"])
def delete(dinosaur_id):
    run_write(
        "DELETE FROM dinosaurs WHERE dinosaur_id = %s",
        (dinosaur_id,),
        f"Dinosaur #{dinosaur_id} deleted successfully.",
    )
    return redirect(url_for("dinosaurs.index"))
