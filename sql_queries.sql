-- ============================================================================
-- Jurassic World - Dinosaur Park Management System
-- Comprehensive SQL Queries Reference (jurassic_world_db)
-- Organized by DBMS Concept (22 Queries)
-- ============================================================================

USE jurassic_world_db;

-- ----------------------------------------------------------------------------
-- SECTION 1: BASIC SELECT, FILTERING & ORDERING
-- ----------------------------------------------------------------------------

-- Q1. List all alive dinosaurs ordered by birth date (oldest first)
SELECT dinosaur_id, dinosaur_name, sex, birth_date, health_status, status
FROM dinosaurs
WHERE status = 'Alive'
ORDER BY birth_date ASC;

-- Q2. Find all maximum-security habitats currently active
SELECT habitat_id, habitat_name, habitat_type, capacity, location
FROM habitats
WHERE security_level = 'Maximum' AND status = 'Active';

-- Q3. Find all VIP bookings with total amount >= 2500
SELECT booking_id, visitor_id, visit_date, number_of_tickets, total_amount, booking_status
FROM bookings
WHERE ticket_type = 'VIP' AND total_amount >= 2500.00
ORDER BY visit_date ASC;

-- ----------------------------------------------------------------------------
-- SECTION 2: INNER JOINS (MULTI-TABLE RELATIONSHIPS)
-- ----------------------------------------------------------------------------

-- Q4. Display dinosaurs with their species diet and assigned habitat details
SELECT
    d.dinosaur_id,
    d.dinosaur_name,
    sp.species_name,
    sp.diet,
    h.habitat_name,
    h.security_level
FROM dinosaurs d
INNER JOIN species sp ON d.species_id = sp.species_id
INNER JOIN habitats h ON d.habitat_id = h.habitat_id
ORDER BY d.dinosaur_id;

-- Q5. List all feeding schedules with dinosaur name and species diet
SELECT
    f.feeding_id,
    d.dinosaur_name,
    sp.species_name,
    sp.diet,
    f.food_type,
    f.quantity_kg,
    f.feeding_time,
    f.frequency
FROM feeding_schedules f
INNER JOIN dinosaurs d ON f.dinosaur_id = d.dinosaur_id
INNER JOIN species sp ON d.species_id = sp.species_id
ORDER BY f.feeding_time ASC;

-- Q6. Retrieve veterinary examination history with dinosaur and attending veterinarian
SELECT
    v.record_id,
    v.examination_date,
    d.dinosaur_name,
    s.full_name AS veterinarian,
    s.role,
    v.diagnosis,
    v.treatment,
    v.next_checkup
FROM veterinary_records v
INNER JOIN dinosaurs d ON v.dinosaur_id = d.dinosaur_id
INNER JOIN staff s ON v.staff_id = s.staff_id
ORDER BY v.examination_date DESC;

-- Q7. List scheduled visitor activities with visitor name, booking ticket type, and attraction
SELECT
    va.activity_id,
    vis.full_name AS visitor_name,
    b.ticket_type,
    a.attraction_name,
    a.location,
    va.scheduled_time,
    va.participants_count,
    va.activity_status
FROM visitor_activities va
INNER JOIN bookings b ON va.booking_id = b.booking_id
INNER JOIN visitors vis ON b.visitor_id = vis.visitor_id
INNER JOIN attractions a ON va.attraction_id = a.attraction_id
ORDER BY va.scheduled_time ASC;

-- ----------------------------------------------------------------------------
-- SECTION 3: LEFT JOINS & SELF-REFERENCING JOINS
-- ----------------------------------------------------------------------------

-- Q8. List all staff members including park-wide staff with no assigned habitat
SELECT
    s.staff_id,
    s.full_name,
    s.role,
    COALESCE(h.habitat_name, 'Park-Wide') AS assigned_habitat,
    s.employment_status
FROM staff s
LEFT JOIN habitats h ON s.assigned_habitat_id = h.habitat_id
ORDER BY s.staff_id;

-- Q9. List all security incidents including general incidents without a specific dinosaur
SELECT
    i.incident_id,
    i.incident_type,
    i.severity,
    i.resolution_status,
    i.incident_datetime,
    h.habitat_name,
    COALESCE(d.dinosaur_name, 'General / None') AS dinosaur_involved,
    s.full_name AS reported_by
FROM incidents i
INNER JOIN habitats h ON i.habitat_id = h.habitat_id
LEFT JOIN dinosaurs d ON i.dinosaur_id = d.dinosaur_id
INNER JOIN staff s ON i.reported_by_staff_id = s.staff_id
ORDER BY i.incident_datetime DESC;

-- Q10. Self-referencing joins on dinosaurs for breeding lineage (Parent 1, Parent 2, Offspring)
SELECT
    br.breeding_id,
    p1.dinosaur_name AS parent1_name,
    p2.dinosaur_name AS parent2_name,
    COALESCE(off.dinosaur_name, 'Not Yet Hatched') AS offspring_name,
    br.breeding_date,
    br.expected_hatch_date,
    br.actual_hatch_date,
    br.status
FROM breeding_records br
INNER JOIN dinosaurs p1 ON br.parent1_dinosaur_id = p1.dinosaur_id
INNER JOIN dinosaurs p2 ON br.parent2_dinosaur_id = p2.dinosaur_id
LEFT JOIN dinosaurs off ON br.offspring_dinosaur_id = off.dinosaur_id;

-- ----------------------------------------------------------------------------
-- SECTION 4: GROUP BY & AGGREGATE FUNCTIONS
-- ----------------------------------------------------------------------------

-- Q11. Count dinosaurs per species (including species with zero dinosaurs)
SELECT
    sp.species_name,
    sp.diet,
    COUNT(d.dinosaur_id) AS dinosaur_count
FROM species sp
LEFT JOIN dinosaurs d ON sp.species_id = d.species_id
GROUP BY sp.species_id, sp.species_name, sp.diet
ORDER BY dinosaur_count DESC;

-- Q12. Calculate habitat occupancy and utilization percentage
SELECT
    h.habitat_id,
    h.habitat_name,
    h.capacity,
    COUNT(CASE WHEN d.status = 'Alive' THEN 1 END) AS alive_dinosaurs,
    ROUND((COUNT(CASE WHEN d.status = 'Alive' THEN 1 END) / h.capacity) * 100, 1) AS occupancy_pct
FROM habitats h
LEFT JOIN dinosaurs d ON h.habitat_id = d.habitat_id
GROUP BY h.habitat_id, h.habitat_name, h.capacity
ORDER BY occupancy_pct DESC;

-- Q13. Health status distribution across all dinosaurs
SELECT
    health_status,
    COUNT(*) AS total_dinosaurs
FROM dinosaurs
GROUP BY health_status
ORDER BY total_dinosaurs DESC;

-- Q14. Total revenue, ticket count, and average order value grouped by ticket type & status
SELECT
    ticket_type,
    booking_status,
    COUNT(*) AS booking_count,
    SUM(number_of_tickets) AS total_tickets,
    SUM(total_amount) AS total_revenue,
    ROUND(AVG(total_amount), 2) AS avg_amount
FROM bookings
GROUP BY ticket_type, booking_status
ORDER BY total_revenue DESC;

-- Q15. Daily feeding statistics grouped by food type
SELECT
    food_type,
    COUNT(*) AS schedule_count,
    SUM(quantity_kg) AS total_kg,
    ROUND(AVG(quantity_kg), 2) AS avg_kg,
    MAX(quantity_kg) AS max_kg
FROM feeding_schedules
GROUP BY food_type
ORDER BY total_kg DESC;

-- Q16. Incident counts grouped by severity and resolution status
SELECT
    severity,
    resolution_status,
    COUNT(*) AS incident_count
FROM incidents
GROUP BY severity, resolution_status
ORDER BY FIELD(severity, 'Critical', 'High', 'Medium', 'Low');

-- ----------------------------------------------------------------------------
-- SECTION 5: HAVING CLAUSE
-- ----------------------------------------------------------------------------

-- Q17. Visitors who have spent at least 2500 across their bookings
SELECT
    v.visitor_id,
    v.full_name,
    COUNT(b.booking_id) AS booking_count,
    SUM(b.number_of_tickets) AS total_tickets,
    SUM(b.total_amount) AS total_spent
FROM visitors v
INNER JOIN bookings b ON v.visitor_id = b.visitor_id
GROUP BY v.visitor_id, v.full_name
HAVING SUM(b.total_amount) >= 2500.00
ORDER BY total_spent DESC;

-- Q18. Habitats hosting more than one living dinosaur
SELECT
    h.habitat_name,
    COUNT(d.dinosaur_id) AS dinosaur_count
FROM habitats h
INNER JOIN dinosaurs d ON h.habitat_id = d.habitat_id
WHERE d.status = 'Alive'
GROUP BY h.habitat_id, h.habitat_name
HAVING COUNT(d.dinosaur_id) > 1;

-- ----------------------------------------------------------------------------
-- SECTION 6: SUBQUERIES
-- ----------------------------------------------------------------------------

-- Q19. Dinosaurs whose feeding portion is above the overall average feeding quantity
SELECT
    d.dinosaur_name,
    sp.species_name,
    f.food_type,
    f.quantity_kg
FROM feeding_schedules f
INNER JOIN dinosaurs d ON f.dinosaur_id = d.dinosaur_id
INNER JOIN species sp ON d.species_id = sp.species_id
WHERE f.quantity_kg > (
    SELECT AVG(quantity_kg)
    FROM feeding_schedules
)
ORDER BY f.quantity_kg DESC;

-- Q20. Dinosaurs that have been involved in at least one logged security incident
SELECT dinosaur_id, dinosaur_name, health_status, status
FROM dinosaurs
WHERE dinosaur_id IN (
    SELECT DISTINCT dinosaur_id
    FROM incidents
    WHERE dinosaur_id IS NOT NULL
);

-- Q21. Staff members who have never reported a security incident (NOT IN / LEFT check)
SELECT staff_id, full_name, role
FROM staff s
WHERE NOT EXISTS (
    SELECT 1
    FROM incidents i
    WHERE i.reported_by_staff_id = s.staff_id
);

-- ----------------------------------------------------------------------------
-- SECTION 7: TRANSACTION & ROLLBACK DEMONSTRATION
-- ----------------------------------------------------------------------------

-- Q22. Safe transaction rollback test (demonstrates atomicity without altering data)
START TRANSACTION;
UPDATE habitats SET status = 'Maintenance' WHERE habitat_id = 1;
SELECT habitat_id, habitat_name, status FROM habitats WHERE habitat_id = 1;
ROLLBACK;
SELECT habitat_id, habitat_name, status FROM habitats WHERE habitat_id = 1;
