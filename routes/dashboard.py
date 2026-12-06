from flask import Blueprint, jsonify, render_template

from database import check_connection, query_all, query_one

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    """Render the control-room dashboard populated exclusively from MySQL queries."""
    counts = query_one(
        """
        SELECT
            (SELECT COUNT(*) FROM dinosaurs) AS total_dinosaurs,
            (SELECT COUNT(*) FROM species) AS total_species,
            (SELECT COUNT(*) FROM habitats) AS total_habitats,
            (SELECT COUNT(*) FROM visitors) AS total_visitors,
            (SELECT COUNT(*) FROM bookings) AS total_bookings,
            (SELECT COUNT(*) FROM incidents WHERE resolution_status <> 'Resolved') AS open_incidents,
            (SELECT COALESCE(SUM(total_amount), 0) FROM bookings WHERE booking_status <> 'Cancelled') AS total_revenue
        """
    )

    health_overview = query_all(
        """
        SELECT health_status, COUNT(*) AS total
        FROM dinosaurs
        GROUP BY health_status
        ORDER BY total DESC
        """
    )

    habitat_occupancy = query_all(
        """
        SELECT
            h.habitat_id,
            h.habitat_name,
            h.habitat_type,
            h.capacity,
            h.security_level,
            h.status,
            COUNT(CASE WHEN d.status = 'Alive' THEN 1 END) AS occupied
        FROM habitats h
        LEFT JOIN dinosaurs d ON h.habitat_id = d.habitat_id
        GROUP BY h.habitat_id, h.habitat_name, h.habitat_type, h.capacity, h.security_level, h.status
        ORDER BY h.habitat_id
        """
    )

    recent_incidents = query_all(
        """
        SELECT
            i.incident_id,
            i.incident_type,
            i.severity,
            i.resolution_status,
            i.incident_datetime,
            h.habitat_name,
            d.dinosaur_name,
            s.full_name AS reported_by
        FROM incidents i
        JOIN habitats h ON i.habitat_id = h.habitat_id
        LEFT JOIN dinosaurs d ON i.dinosaur_id = d.dinosaur_id
        JOIN staff s ON i.reported_by_staff_id = s.staff_id
        ORDER BY i.incident_datetime DESC
        LIMIT 5
        """
    )

    recent_vet = query_all(
        """
        SELECT
            v.record_id,
            v.examination_date,
            v.diagnosis,
            v.next_checkup,
            d.dinosaur_name,
            s.full_name AS vet_name
        FROM veterinary_records v
        JOIN dinosaurs d ON v.dinosaur_id = d.dinosaur_id
        JOIN staff s ON v.staff_id = s.staff_id
        ORDER BY v.examination_date DESC
        LIMIT 5
        """
    )

    feeding_overview = query_all(
        """
        SELECT
            f.feeding_id,
            f.food_type,
            f.quantity_kg,
            f.feeding_time,
            f.frequency,
            d.dinosaur_name,
            sp.species_name
        FROM feeding_schedules f
        JOIN dinosaurs d ON f.dinosaur_id = d.dinosaur_id
        JOIN species sp ON d.species_id = sp.species_id
        ORDER BY f.feeding_time ASC
        LIMIT 6
        """
    )

    return render_template(
        "index.html",
        counts=counts,
        health_overview=health_overview,
        habitat_occupancy=habitat_occupancy,
        recent_incidents=recent_incidents,
        recent_vet=recent_vet,
        feeding_overview=feeding_overview,
    )


@dashboard_bp.route("/health")
def health():
    """Return JSON status for MySQL connectivity verification."""
    ok, info = check_connection()
    status_code = 200 if ok else 500
    return jsonify({"connected": ok, "detail": info}), status_code
