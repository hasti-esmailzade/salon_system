import pytest
from models import Client, Therapist, ServiceType, MembershipTier

@pytest.fixture
def gold_client():
    return Client(name="Maryam", phone="09120000000", membership=MembershipTier.GOLD)

@pytest.fixture
def active_therapist():
    return Therapist(full_name="Neda", speciality=ServiceType.DEEP_TISSUE, is_active=True)
