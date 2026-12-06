from flask import Blueprint, render_template

from database import query_all

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/")
def index():
    """Render analytical DBMS reports powered by JOINs, GROUP BY, HAVING, and subqueries."""
    by_species = query_all(
        """
        SELECT
            sp.species_name,
            sp.diet,
            COUNT(d.dinosaur_id) AS dinosaur_count
        FROM species sp
        LEFT JOIN dinosaurs d ON sp.species_id = d.species_id
        GROUP BY sp.species_id, sp.species_name, sp.diet
        ORDER BY dinosaur_count DESC, sp.species_name ASC
        """
    )

    by_habitat = query_all(
        """
        SELECT
            h.habitat_name,
            h.habitat_type,
            h.capacity,
            h.security_level,
            COUNT(d.dinosaur_id) AS total_dinosaurs,
            COUNT(CASE WHEN d.status = 'Alive' THEN 1 END) AS alive_dinosaurs,
            ROUND(
                (COUNT(CASE WHEN d.status = 'Alive' THEN 1 END) / h.capacity) * 100,
                1
            ) AS occupancy_pct
        FROM habitats h
        LEFT JOIN dinosaurs d ON h.habitat_id = d.habitat_id
        GROUP BY h.habitat_id, h.habitat_name, h.habitat_type, h.capacity, h.security_level
        ORDER BY occupancy_pct DESC
        """
    )

    health_distribution = query_all(
        """
        SELECT
            health_status,
            COUNT(*) AS dinosaur_count
        FROM dinosaurs
        GROUP BY health_status
        ORDER BY dinosaur_count DESC
        """
    )

    visitor_bookings = query_all(
        """
        SELECT
            v.visitor_id,
            v.full_name,
            v.email,
            COUNT(b.booking_id) AS booking_count,
            COALESCE(SUM(b.number_of_tickets), 0) AS total_tickets,
            COALESCE(SUM(b.total_amount), 0) AS total_spent
        FROM visitors v
        LEFT JOIN bookings b ON v.visitor_id = b.visitor_id
        GROUP BY v.visitor_id, v.full_name, v.email
        HAVING COUNT(b.booking_id) >= 1
        ORDER BY total_spent DESC
        """
    )

    revenue_summary = query_all(
        """
        SELECT
            ticket_type,
            booking_status,
            COUNT(*) AS booking_count,
            SUM(number_of_tickets) AS total_tickets,
            SUM(total_amount) AS total_revenue,
            ROUND(AVG(total_amount), 2) AS avg_booking_amount
        FROM bookings
        GROUP BY ticket_type, booking_status
        ORDER BY total_revenue DESC
        """
    )

    feeding_stats = query_all(
        """
        SELECT
            f.food_type,
            COUNT(*) AS schedule_count,
            SUM(f.quantity_kg) AS total_kg,
            ROUND(AVG(f.quantity_kg), 2) AS avg_kg
        FROM feeding_schedules f
        GROUP BY f.food_type
        ORDER BY total_kg DESC
        """
    )

    above_avg_feedings = query_all(
        """
        SELECT
            d.dinosaur_name,
            sp.species_name,
            f.food_type,
            f.quantity_kg
        FROM feeding_schedules f
        JOIN dinosaurs d ON f.dinosaur_id = d.dinosaur_id
        JOIN species sp ON d.species_id = sp.species_id
        WHERE f.quantity_kg > (SELECT AVG(quantity_kg) FROM feeding_schedules)
        ORDER BY f.quantity_kg DESC
        """
    )

    veterinary_history = query_all(
        """
        SELECT
            v.record_id,
            v.examination_date,
            v.diagnosis,
            v.treatment,
            v.next_checkup,
            d.dinosaur_name,
            sp.species_name,
            s.full_name AS veterinarian
        FROM veterinary_records v
        JOIN dinosaurs d ON v.dinosaur_id = d.dinosaur_id
        JOIN species sp ON d.species_id = sp.species_id
        JOIN staff s ON v.staff_id = s.staff_id
        ORDER BY v.examination_date DESC
        """
    )

    incident_summary = query_all(
        """
        SELECT
            i.severity,
            i.resolution_status,
            COUNT(*) AS incident_count
        FROM incidents i
        GROUP BY i.severity, i.resolution_status
        ORDER BY FIELD(i.severity, 'Critical', 'High', 'Medium', 'Low')
        """
    )

    incident_details = query_all(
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
        """
    )

    breeding_summary = query_all(
        """
        SELECT
            br.breeding_id,
            p1.dinosaur_name AS parent1_name,
            p2.dinosaur_name AS parent2_name,
            off.dinosaur_name AS offspring_name,
            br.breeding_date,
            br.expected_hatch_date,
            br.actual_hatch_date,
            br.status
        FROM breeding_records br
        JOIN dinosaurs p1 ON br.parent1_dinosaur_id = p1.dinosaur_id
        JOIN dinosaurs p2 ON br.parent2_dinosaur_id = p2.dinosaur_id
        LEFT JOIN dinosaurs off ON br.offspring_dinosaur_id = off.dinosaur_id
        ORDER BY br.breeding_date DESC
        """
    )

    return render_template(
        "reports.html",
        by_species=by_species,
        by_habitat=by_habitat,
        health_distribution=health_distribution,
        visitor_bookings=visitor_bookings,
        revenue_summary=revenue_summary,
        feeding_stats=feeding_stats,
        above_avg_feedings=above_avg_feedings,
        veterinary_history=veterinary_history,
        incident_summary=incident_summary,
        incident_details=incident_details,
        breeding_summary=breeding_summary,
    )
