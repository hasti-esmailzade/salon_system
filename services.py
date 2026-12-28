from typing import List
from datetime import datetime, timedelta
from exceptions import ValidationError, ResourceConflictError
from models import Client, Therapist, Appointment, ServiceType, MembershipTier

class SalonPricingCalculator:
    SERVICE_BASE_PRICES = {
        ServiceType.SWEDISH_MASSAGE: 70.0,
        ServiceType.DEEP_TISSUE: 95.0,
        ServiceType.HOT_STONE: 120.0
    }

    MEMBERSHIP_DISCOUNTS = {
        MembershipTier.STANDARD: 0.0,
        MembershipTier.SILVER: 0.10,
        MembershipTier.GOLD: 0.25,
        MembershipTier.PLATINUM: 0.35
    }

    @classmethod
    def membership_discount(cls, membership: MembershipTier) -> float:
        return cls.MEMBERSHIP_DISCOUNTS.get(membership, 0.0)

    @classmethod
    def calculate_price(cls, service_type: ServiceType, membership: MembershipTier) -> float:
        base = cls.SERVICE_BASE_PRICES.get(service_type)
        if base is None:
            raise ValidationError(f"Unknown service: {service_type}")

        discount = cls.membership_discount(membership)
        return round(base * (1.0 - discount), 2)


class AppointmentScheduler:
    def __init__(self):
        self.appointments: List[Appointment] = []

    def book_appointment(self, client: Client, therapist: Therapist, room: int,
                         service: ServiceType, start_time: datetime, duration_minutes: int) -> Appointment:
        if not therapist.is_active:
            raise ValidationError("Therapist is inactive.")

        if duration_minutes <= 0:
            raise ValidationError("Duration must be positive.")

        # Overnight scheduling is not implemented yet (00:00-05:59).
        if start_time.hour < 6:
            raise ValidationError("Overnight appointments are not supported yet.")

        end_time = start_time + timedelta(minutes=duration_minutes)

        # Collision detection
        for existing in self.appointments:
            has_overlap = (start_time < existing.end_time) and (existing.start_time < end_time)
            if has_overlap:
                if existing.therapist_id == therapist.id:
                    raise ResourceConflictError("Therapist is already booked for this interval.")
                if existing.room_number == room:
                    raise ResourceConflictError("Room is occupied for this interval.")

        price = SalonPricingCalculator.calculate_price(service, client.membership)
        appt = Appointment(
            client_id=client.id,
            therapist_id=therapist.id,
            room_number=room,
            service_type=service,
            start_time=start_time,
            duration_minutes=duration_minutes,
            final_price=price
        )

        self.appointments.append(appt)
        client.visits_count += 1
        return appt

    def book_hot_stone_appointment(self, client: Client, therapist: Therapist,
                                   room: int, start_time: datetime,
                                   duration_minutes: int = 60) -> Appointment:
        return self.book_appointment(client, therapist, room, ServiceType.HOT_STONE,
                                     start_time, duration_minutes)
