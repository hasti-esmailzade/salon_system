# Wellness & Massage Salon Management System

A standalone software system for managing client appointments, therapist allocations, and tiered loyalty discounts.

## Structure
* `models.py`: Clients, Therapists, Appointments, and Membership tiers.
* `exceptions.py`: Resource scheduling collisions and domain validation errors.
* `services.py`: Pricing engine and appointment collision scheduler.
* `tests/`: Automated unit and appointment conflict test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest
