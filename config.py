import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
if (BASE_DIR / ".env").exists():
    load_dotenv(BASE_DIR / ".env")
elif (BASE_DIR / "project.env").exists():
    load_dotenv(BASE_DIR / "project.env")
else:
    load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    SECRET_KEY = os.getenv("SECRET_KEY", "jurassic-world-dev-key-change-me")
    DEBUG = os.getenv("FLASK_DEBUG", "0").lower() in ("1", "true", "yes")

    DB_HOST = os.getenv("DB_HOST") or os.getenv("MYSQLHOST") or "localhost"
    DB_PORT = int(os.getenv("DB_PORT") or os.getenv("MYSQLPORT") or "3306")
    DB_USER = os.getenv("DB_USER") or os.getenv("MYSQLUSER") or "root"
    DB_PASSWORD = os.getenv("DB_PASSWORD") or os.getenv("MYSQLPASSWORD") or ""
    DB_NAME = os.getenv("DB_NAME") or os.getenv("MYSQLDATABASE") or "jurassic_world_db"


# Exact ENUM / CHECK constraint choices verified from Dump20261206.sql
CHOICES = {
    "species_diet": ("Carnivore", "Herbivore", "Omnivore"),
    "habitat_security": ("Low", "Medium", "High", "Maximum"),
    "habitat_status": ("Active", "Maintenance", "Closed"),
    "dino_sex": ("Male", "Female", "Unknown"),
    "dino_health": ("Healthy", "Injured", "Sick", "Under Observation"),
    "dino_status": ("Alive", "Deceased", "Transferred"),
    "staff_status": ("Active", "Inactive", "On Leave"),
    "booking_status": ("Confirmed", "Cancelled", "Completed"),
    "attraction_status": ("Open", "Closed", "Maintenance"),
    "activity_status": ("Scheduled", "Completed", "Cancelled"),
    "breeding_status": ("In Progress", "Successful", "Failed"),
    "incident_severity": ("Low", "Medium", "High", "Critical"),
    "incident_resolution": ("Pending", "Investigating", "Resolved"),
}
