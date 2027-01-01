# Wellness & Massage Salon Management System

[![CI](https://github.com/hasti-esmailzade/salon_system/actions/workflows/ci.yml/badge.svg)](https://github.com/hasti-esmailzade/salon_system/actions/workflows/ci.yml)

A Python domain-layer coursework project for managing client appointments, therapist allocations, room scheduling, and tiered loyalty discounts. It focuses on business rules and automated testing rather than a graphical or web interface.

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
```

## Loyalty rates after the merge

| Tier | Discount |
| --- | ---: |
| Standard | 0% |
| Silver | 10% |
| Gold | 25% |
| Platinum | 35% |

The rates for Gold and Platinum are illustrative values selected for the
merge-conflict exercise. Overnight bookings between 00:00 and 05:59 are
not supported; the 02:00 booking test is marked as a strict expected failure.

## Run checks

```bash
python -m pip install -r requirements.txt
python -m pytest -ra
python -m pytest --cov=services --cov=models --cov=exceptions --cov-report=term-missing
```

The test suite covers therapist and room collisions, the complete price
matrix, fixture composition, hot-stone bookings and overnight xfail.
