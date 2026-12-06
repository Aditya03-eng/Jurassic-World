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

species_bp = Blueprint("species", __name__, url_prefix="/species")


@species_bp.route("/")
def index():
    """List, search, and filter dinosaur species."""
    search = optional_str(request.args.get("search"))
    diet = optional_str(request.args.get("diet"))

    sql = """
        SELECT
            s.*,
            COUNT(d.dinosaur_id) AS dinosaur_count
        FROM species s
        LEFT JOIN dinosaurs d ON s.species_id = d.species_id
        WHERE 1=1
    """
    params = []

    if search:
        sql += " AND (s.species_name LIKE %s OR s.scientific_name LIKE %s OR s.conservation_status LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if diet:
        sql += " AND s.diet = %s"
        params.append(diet)

    sql += " GROUP BY s.species_id ORDER BY s.species_id DESC"
    species_list = query_all(sql, params)

    return render_template(
        "species.html",
        species_list=species_list,
        choices=CHOICES,
        filters={"search": search or "", "diet": diet or ""},
    )


def _extract_species_form():
    return (
        require_non_empty(request.form.get("species_name"), "Species Name"),
        optional_str(request.form.get("scientific_name")),
        require_choice(request.form.get("diet"), CHOICES["species_diet"], "Diet"),
        parse_int(request.form.get("average_lifespan"), "Average Lifespan", gt_zero=True, required=False),
        optional_str(request.form.get("conservation_status")),
    )


@species_bp.route("/add", methods=["POST"])
def add():
    try:
        data = _extract_species_form()
        run_write(
            """
            INSERT INTO species
                (species_name, scientific_name, diet, average_lifespan, conservation_status)
            VALUES (%s, %s, %s, %s, %s)
            """,
            data,
            f"Species '{data[0]}' added successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("species.index"))


@species_bp.route("/edit/<int:species_id>", methods=["POST"])
def edit(species_id):
    try:
        data = _extract_species_form()
        run_write(
            """
            UPDATE species
            SET species_name = %s,
                scientific_name = %s,
                diet = %s,
                average_lifespan = %s,
                conservation_status = %s
            WHERE species_id = %s
            """,
            data + (species_id,),
            f"Species '{data[0]}' updated successfully.",
        )
    except ValidationError as exc:
        flash(str(exc), "error")
    return redirect(url_for("species.index"))


@species_bp.route("/delete/<int:species_id>", methods=["POST"])
def delete(species_id):
    run_write(
        "DELETE FROM species WHERE species_id = %s",
        (species_id,),
        f"Species #{species_id} deleted successfully.",
    )
    return redirect(url_for("species.index"))
