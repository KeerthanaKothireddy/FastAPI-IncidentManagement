from enum import Enum

class UserRole(str, Enum):
    EMPLOYEE = "EMPLOYEE"
    SUPPORT_ENGINEER = "SUPPORT_ENGINEER"
    MANAGER = "MANAGER"
    ADMIN = "ADMIN"

class IncidentPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class IncidentStatus(str, Enum):
    OPEN = "OPEN"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    ON_HOLD = "ON_HOLD"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"

class CommentType(str,Enum):
    PUBLIC = "PUBLIC"
    INTERNAL  = "INTERNAL"