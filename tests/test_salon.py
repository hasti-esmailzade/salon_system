from datetime import datetime, timedelta

import pytest

from exceptions import ValidationError, ResourceConflictError
from models import Appointment, Client, Therapist, ServiceType, MembershipTier
from services import SalonPricingCalculator, AppointmentScheduler


@pytest.mark.parametrize("service,tier,expected", [
    (ServiceType.SWEDISH_MASSAGE, MembershipTier.STANDARD, 70.0),
    (ServiceType.SWEDISH_MASSAGE, MembershipTier.SILVER, 63.0),
    (ServiceType.SWEDISH_MASSAGE, MembershipTier.GOLD, 52.5),
    (ServiceType.SWEDISH_MASSAGE, MembershipTier.PLATINUM, 45.5),
    (ServiceType.DEEP_TISSUE, MembershipTier.STANDARD, 95.0),
    (ServiceType.DEEP_TISSUE, MembershipTier.SILVER, 85.5),
    (ServiceType.DEEP_TISSUE, MembershipTier.GOLD, 71.25),
    (ServiceType.DEEP_TISSUE, MembershipTier.PLATINUM, 61.75),
    (ServiceType.HOT_STONE, MembershipTier.STANDARD, 120.0),
    (ServiceType.HOT_STONE, MembershipTier.SILVER, 108.0),
    (ServiceType.HOT_STONE, MembershipTier.GOLD, 90.0),
    (ServiceType.HOT_STONE, MembershipTier.PLATINUM, 78.0),
])
def test_discount_matrix(service, tier, expected):
    assert SalonPricingCalculator.calculate_price(service, tier) == expected


def test_inactive_therapist_raises_error(gold_client, active_therapist):
    active_therapist.is_active = False
    scheduler = AppointmentScheduler()
    with pytest.raises(ValidationError, match="Therapist is inactive"):
        scheduler.book_appointment(
            gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE,
            datetime(2027, 1, 15, 10, 0), 60
        )


def test_therapist_booking_collision(gold_client, active_therapist):
    scheduler = AppointmentScheduler()
    start = datetime(2027, 1, 15, 10, 0)
    first = scheduler.book_appointment(
        gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE, start, 60
    )
    second_client = Client(name="Sara")
    with pytest.raises(ResourceConflictError, match="Therapist is already booked"):
        scheduler.book_appointment(
            second_client, active_therapist, 102, ServiceType.DEEP_TISSUE,
            start + timedelta(minutes=30), 60
        )
    assert scheduler.appointments == [first]
    assert second_client.visits_count == 0


def test_room_booking_collision(gold_client, active_therapist):
    scheduler = AppointmentScheduler()
    start = datetime(2027, 1, 15, 10, 0)
    first = scheduler.book_appointment(
        gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE, start, 60
    )

    other_therapist = Therapist(full_name="Sara", speciality=ServiceType.HOT_STONE)
    other_client = Client(name="Mina")
    assert other_therapist.id != active_therapist.id
    with pytest.raises(ResourceConflictError, match="Room is occupied"):
        scheduler.book_appointment(
            other_client, other_therapist, 101, ServiceType.HOT_STONE,
            start + timedelta(minutes=30), 60
        )
    assert scheduler.appointments == [first]
    assert other_client.visits_count == 0


def test_active_booking_session(active_booking_session, gold_client, active_therapist):
    booking = active_booking_session
    assert isinstance(booking, Appointment)
    assert booking.client_id == gold_client.id
    assert booking.therapist_id == active_therapist.id
    assert booking.room_number == 101
    assert booking.service_type == ServiceType.DEEP_TISSUE
    assert booking.final_price == 71.25
    assert booking.end_time == datetime(2027, 1, 15, 11, 0)
    assert gold_client.visits_count == 1


@pytest.mark.xfail(
    strict=True, raises=ValidationError,
    reason="Overnight appointment booking at 02:00 is not implemented yet."
)
def test_overnight_booking(gold_client, active_therapist):
    scheduler = AppointmentScheduler()
    start = datetime(2027, 1, 16, 2, 0)
    booking = scheduler.book_appointment(
        gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE, start, 60
    )
    assert booking.start_time == start
    assert booking in scheduler.appointments


def test_adjacent_appointments_do_not_overlap(gold_client, active_therapist):
    scheduler = AppointmentScheduler()
    start = datetime(2027, 1, 15, 10, 0)
    first = scheduler.book_appointment(
        gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE, start, 60
    )
    second = scheduler.book_appointment(
        gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE,
        first.end_time, 60
    )
    assert first.end_time == second.start_time
    assert len(scheduler.appointments) == 2


def test_hot_stone_booking(gold_client, active_therapist):
    scheduler = AppointmentScheduler()
    booking = scheduler.book_hot_stone_appointment(
        gold_client, active_therapist, 103, datetime(2027, 1, 15, 12, 0)
    )
    assert booking.service_type == ServiceType.HOT_STONE
    assert booking.final_price == 90.0
    assert booking.duration_minutes == 60
    assert scheduler.appointments == [booking]


@pytest.mark.parametrize("duration", [0, -30])
def test_nonpositive_duration(gold_client, active_therapist, duration):
    scheduler = AppointmentScheduler()
    with pytest.raises(ValidationError, match="Duration must be positive"):
        scheduler.book_appointment(
            gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE,
            datetime(2027, 1, 15, 10, 0), duration
        )


def test_unknown_service():
    with pytest.raises(ValidationError, match="Unknown service"):
        SalonPricingCalculator.calculate_price("unknown", MembershipTier.STANDARD)
