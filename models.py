from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class DutyShifts(Base):
    __tablename__ = "duty_shifts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, nullable=True)
    site_location = Column(String)
    shift_date_dt = Column(DateTime, server_default=text_sql("now()"))
    start_time_dt = Column(DateTime, server_default=text_sql("now()"))
    end_time_dt = Column(DateTime, server_default=text_sql("now()"))
    duty_type = Column(String, nullable=True)
    shift_status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EquipmentAssignments(Base):
    __tablename__ = "equipment_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, nullable=True)
    inventory_item_id = Column(Integer, nullable=True)
    issued_date_dt = Column(DateTime, server_default=text_sql("now()"))
    expected_return_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    actual_return_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    assignment_status = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SecurityEmployees(Base):
    __tablename__ = "security_employees"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    full_name = Column(String)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    job_role = Column(String, nullable=True)
    site_location = Column(String, nullable=True)
    employment_status = Column(String, nullable=True)
    join_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    profile_photo = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SecurityInventory(Base):
    __tablename__ = "security_inventory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    item_name = Column(String)
    category = Column(String, nullable=True)
    total_quantity = Column(Integer, nullable=True)
    available_quantity = Column(Integer, nullable=True)
    item_condition = Column(String, nullable=True)
    last_updated_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


