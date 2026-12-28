class SalonException(Exception):
    """Base domain exception for salon system."""
    pass

class ValidationError(SalonException):
    pass

class ResourceConflictError(SalonException):
    pass
