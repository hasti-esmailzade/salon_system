import pytest
from datetime import datetime
from exceptions import ValidationError, ResourceConflictError
from models import ServiceType, MembershipTier
from services import SalonPricingCalculator, AppointmentScheduler

@pytest.mark.parametrize("service,tier,expected", [
    (ServiceType.SWEDISH_MASSAGE, MembershipTier.STANDARD, 70.0),
    (ServiceType.SWEDISH_MASSAGE, MembershipTier.GOLD, 56.0),
    (ServiceType.DEEP_TISSUE, MembershipTier.PLATINUM, 66.5),
    (ServiceType.HOT_STONE, MembershipTier.SILVER, 108.0),
])
def test_discount_matrix(service, tier, expected):
    assert SalonPricingCalculator.calculate_price(service, tier) == expected

def test_inactive_therapist_raises_error(gold_client, active_therapist):
    active_therapist.is_active = False
    scheduler = AppointmentScheduler()
    with pytest.raises(ValidationError):
        scheduler.book_appointment(gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE, datetime.utcnow(), 60)

def test_therapist_booking_collision(gold_client, active_therapist):
    scheduler = AppointmentScheduler()
    start = datetime.utcnow()
    scheduler.book_appointment(gold_client, active_therapist, 101, ServiceType.DEEP_TISSUE, start, 60)

    # Second booking overlapping with the same therapist
    with pytest.raises(ResourceConflictError):
        scheduler.book_appointment(gold_client, active_therapist, 102, ServiceType.DEEP_TISSUE, start, 60)
