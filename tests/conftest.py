from datetime import datetime

import pytest
from models import Client, Therapist, ServiceType, MembershipTier
from services import AppointmentScheduler

@pytest.fixture
def gold_client():
    return Client(name="Maryam", phone="09120000000", membership=MembershipTier.GOLD)

@pytest.fixture
def active_therapist():
    return Therapist(full_name="Neda", speciality=ServiceType.DEEP_TISSUE, is_active=True)

@pytest.fixture
def active_booking_session(gold_client, active_therapist):
    scheduler = AppointmentScheduler()
    return scheduler.book_appointment(
        gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE,
        datetime(2027, 1, 15, 10, 0), 60
    )
