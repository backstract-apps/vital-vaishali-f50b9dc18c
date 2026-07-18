from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DutyShifts(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    site_location: str
    shift_date_dt: Any
    start_time_dt: Any
    end_time_dt: Any
    duty_type: Optional[str]=None
    shift_status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadDutyShifts(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    site_location: str
    shift_date_dt: Any
    start_time_dt: Any
    end_time_dt: Any
    duty_type: Optional[str]=None
    shift_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EquipmentAssignments(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    inventory_item_id: Optional[Union[int, float]]=None
    issued_date_dt: Any
    expected_return_date_dt: Optional[Any]=None
    actual_return_date_dt: Optional[Any]=None
    assignment_status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadEquipmentAssignments(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    inventory_item_id: Optional[Union[int, float]]=None
    issued_date_dt: Any
    expected_return_date_dt: Optional[Any]=None
    actual_return_date_dt: Optional[Any]=None
    assignment_status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SecurityEmployees(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str
    phone: Optional[str]=None
    email: Optional[str]=None
    job_role: Optional[str]=None
    site_location: Optional[str]=None
    employment_status: Optional[str]=None
    join_date_dt: Optional[Any]=None
    profile_photo: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSecurityEmployees(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str
    phone: Optional[str]=None
    email: Optional[str]=None
    job_role: Optional[str]=None
    site_location: Optional[str]=None
    employment_status: Optional[str]=None
    join_date_dt: Optional[Any]=None
    profile_photo: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SecurityInventory(BaseModel):
    item_name: str
    category: Optional[str]=None
    total_quantity: Optional[Union[int, float]]=None
    available_quantity: Optional[Union[int, float]]=None
    item_condition: Optional[str]=None
    last_updated_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSecurityInventory(BaseModel):
    item_name: str
    category: Optional[str]=None
    total_quantity: Optional[Union[int, float]]=None
    available_quantity: Optional[Union[int, float]]=None
    item_condition: Optional[str]=None
    last_updated_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSecurityEmployees(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=255)
    phone: Optional[str]=None
    email: Optional[str]=None
    job_role: Optional[str]=None
    site_location: Optional[str]=None
    employment_status: Optional[str]=None
    join_date_dt: Optional[str]=None
    profile_photo: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSecurityEmployeesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=255)
    phone: Optional[str]=None
    email: Optional[str]=None
    job_role: Optional[str]=None
    site_location: Optional[str]=None
    employment_status: Optional[str]=None
    join_date_dt: Optional[str]=None
    profile_photo: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEquipmentAssignments(BaseModel):
    employee_id: Optional[int]=None
    inventory_item_id: Optional[int]=None
    issued_date_dt: str = Field(..., max_length=100)
    expected_return_date_dt: Optional[str]=None
    actual_return_date_dt: Optional[str]=None
    assignment_status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEquipmentAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Optional[int]=None
    inventory_item_id: Optional[int]=None
    issued_date_dt: str = Field(..., max_length=100)
    expected_return_date_dt: Optional[str]=None
    actual_return_date_dt: Optional[str]=None
    assignment_status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSecurityInventory(BaseModel):
    item_name: str = Field(..., max_length=255)
    category: Optional[str]=None
    total_quantity: Optional[int]=None
    available_quantity: Optional[int]=None
    item_condition: Optional[str]=None
    last_updated_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSecurityInventoryId(BaseModel):
    id: str = Field(..., max_length=100)
    item_name: str = Field(..., max_length=255)
    category: Optional[str]=None
    total_quantity: Optional[Union[int, float]]=None
    available_quantity: Optional[Union[int, float]]=None
    item_condition: Optional[str]=None
    last_updated_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDutyShifts(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    site_location: str = Field(..., max_length=100)
    shift_date_dt: str = Field(..., max_length=100)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: str = Field(..., max_length=100)
    duty_type: Optional[str]=None
    shift_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDutyShiftsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Optional[Union[int, float]]=None
    site_location: str = Field(..., max_length=100)
    shift_date_dt: str = Field(..., max_length=100)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: str = Field(..., max_length=100)
    duty_type: Optional[str]=None
    shift_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSecurityEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for get_security_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSecurityEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for delete_security_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEquipmentAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_equipment_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEquipmentAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_equipment_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSecurityInventoryIdQueryParams(BaseModel):
    """Query parameter validation for get_security_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSecurityInventoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_security_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDutyShiftsIdQueryParams(BaseModel):
    """Query parameter validation for get_duty_shifts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDutyShiftsIdQueryParams(BaseModel):
    """Query parameter validation for delete_duty_shifts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
