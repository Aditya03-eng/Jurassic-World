from datetime import datetime
from decimal import Decimal, InvalidOperation
from flask import flash
from mysql.connector import Error

from database import execute_write, format_db_error


class ValidationError(ValueError):
    """Raised when user-submitted form data fails input validation."""


def optional_str(value):
    """Strip string and convert empty strings to None."""
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned if cleaned else None


def require_non_empty(value, label):
    """Return stripped non-empty string or raise ValidationError."""
    cleaned = optional_str(value)
    if not cleaned:
        raise ValidationError(f"{label} is required.")
    return cleaned


def parse_int(value, label, min_val=None, gt_zero=False, required=True):
    """Parse an integer form field with optional lower-bound validation."""
    cleaned = optional_str(value)
    if cleaned is None:
        if required:
            raise ValidationError(f"{label} is required.")
        return None
    try:
        num = int(cleaned)
    except ValueError as exc:
        raise ValidationError(f"{label} must be a whole number.") from exc
    if gt_zero and num <= 0:
        raise ValidationError(f"{label} must be greater than 0.")
    if min_val is not None and num < min_val:
        raise ValidationError(f"{label} must be at least {min_val}.")
    return num


def parse_decimal(value, label, min_val=None, gt_zero=False, required=True):
    """Parse a decimal form field with optional bounds."""
    cleaned = optional_str(value)
    if cleaned is None:
        if required:
            raise ValidationError(f"{label} is required.")
        return None
    try:
        num = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValidationError(f"{label} must be a valid number.") from exc
    if gt_zero and num <= 0:
        raise ValidationError(f"{label} must be greater than 0.")
    if min_val is not None and num < Decimal(str(min_val)):
        raise ValidationError(f"{label} must be at least {min_val}.")
    return num


def parse_date(value, label, required=True):
    """Validate YYYY-MM-DD date string."""
    cleaned = optional_str(value)
    if cleaned is None:
        if required:
            raise ValidationError(f"{label} is required.")
        return None
    try:
        datetime.strptime(cleaned, "%Y-%m-%d")
        return cleaned
    except ValueError as exc:
        raise ValidationError(f"{label} must be a valid date (YYYY-MM-DD).") from exc


def parse_time(value, label, required=True):
    """Validate HH:MM or HH:MM:SS time string and normalize to HH:MM:SS."""
    cleaned = optional_str(value)
    if cleaned is None:
        if required:
            raise ValidationError(f"{label} is required.")
        return None
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            dt = datetime.strptime(cleaned, fmt)
            return dt.strftime("%H:%M:%S")
        except ValueError:
            continue
    raise ValidationError(f"{label} must be a valid time (HH:MM).")


def parse_datetime(value, label, required=True):
    """Validate datetime-local or standard SQL datetime and normalize to YYYY-MM-DD HH:MM:SS."""
    cleaned = optional_str(value)
    if cleaned is None:
        if required:
            raise ValidationError(f"{label} is required.")
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            dt = datetime.strptime(cleaned, fmt)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
    raise ValidationError(f"{label} must be a valid date and time.")


def require_choice(value, choices, label, required=True):
    """Ensure a dropdown value belongs to the schema's allowed CHECK constraint set."""
    cleaned = optional_str(value)
    if cleaned is None:
        if required:
            raise ValidationError(f"{label} is required.")
        return None
    if cleaned not in choices:
        raise ValidationError(f"Invalid {label}. Allowed values: {', '.join(choices)}.")
    return cleaned


def run_write(sql, params, success_message):
    """Execute a write query and flash user feedback."""
    try:
        execute_write(sql, params)
        flash(success_message, "success")
        return True
    except Error as exc:
        flash(format_db_error(exc), "error")
        return False
