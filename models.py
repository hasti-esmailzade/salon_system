from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import uuid

class MembershipTier(Enum):
    STANDARD = "standard"
    SILVER = "silver"
    GOLD = "gold"
    PLATINUM = "platinum"

class ServiceType(Enum):
    SWEDISH_MASSAGE = "swedish_massage"
    DEEP_TISSUE = "deep_tissue"
    HOT_STONE = "hot_stone"

@dataclass
class Client:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    phone: str = ""
    membership: MembershipTier = MembershipTier.STANDARD
    visits_count: int = 0

@dataclass
class Therapist:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    full_name: str = ""
    speciality: ServiceType = ServiceType.SWEDISH_MASSAGE
    is_active: bool = True

@dataclass
class Appointment:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    client_id: str = ""
    therapist_id: str = ""
    room_number: int = 101
    service_type: ServiceType = ServiceType.SWEDISH_MASSAGE
    start_time: datetime = field(default_factory=datetime.utcnow)
    duration_minutes: int = 60
    final_price: float = 0.0

    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(minutes=self.duration_minutes)
