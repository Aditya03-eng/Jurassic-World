from routes.activities import activities_bp
from routes.attractions import attractions_bp
from routes.bookings import bookings_bp
from routes.breeding import breeding_bp
from routes.dashboard import dashboard_bp
from routes.dinosaurs import dinosaurs_bp
from routes.feeding import feeding_bp
from routes.habitats import habitats_bp
from routes.incidents import incidents_bp
from routes.reports import reports_bp
from routes.species import species_bp
from routes.staff import staff_bp
from routes.veterinary import veterinary_bp
from routes.visitors import visitors_bp


def register_blueprints(app):
    """Register all module blueprints onto the Flask application."""
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(dinosaurs_bp)
    app.register_blueprint(species_bp)
    app.register_blueprint(habitats_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(feeding_bp)
    app.register_blueprint(veterinary_bp)
    app.register_blueprint(visitors_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(attractions_bp)
    app.register_blueprint(activities_bp)
    app.register_blueprint(breeding_bp)
    app.register_blueprint(incidents_bp)
    app.register_blueprint(reports_bp)
