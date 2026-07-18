from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_duty_shifts(
    request: Request,
    db: Session,
):

    query = db.query(models.DutyShifts)

    duty_shifts_all = query.all()
    duty_shifts_all = (
        [new_data.to_dict() for new_data in duty_shifts_all]
        if duty_shifts_all
        else duty_shifts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_shifts_all": duty_shifts_all},
    }
    return res


async def get_security_employees(
    request: Request,
    db: Session,
):

    query = db.query(models.SecurityEmployees)

    security_employees_all = query.all()
    security_employees_all = (
        [new_data.to_dict() for new_data in security_employees_all]
        if security_employees_all
        else security_employees_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"security_employees_all": security_employees_all},
    }
    return res


async def get_equipment_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.EquipmentAssignments)

    equipment_assignments_all = query.all()
    equipment_assignments_all = (
        [new_data.to_dict() for new_data in equipment_assignments_all]
        if equipment_assignments_all
        else equipment_assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equipment_assignments_all": equipment_assignments_all},
    }
    return res


async def get_security_inventory(
    request: Request,
    db: Session,
):

    query = db.query(models.SecurityInventory)

    security_inventory_all = query.all()
    security_inventory_all = (
        [new_data.to_dict() for new_data in security_inventory_all]
        if security_inventory_all
        else security_inventory_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"security_inventory_all": security_inventory_all},
    }
    return res


async def get_security_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SecurityEmployees)
    query = query.filter(and_(models.SecurityEmployees.id == id))

    security_employees_one = query.first()

    security_employees_one = (
        (
            security_employees_one.to_dict()
            if hasattr(security_employees_one, "to_dict")
            else vars(security_employees_one)
        )
        if security_employees_one
        else security_employees_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"security_employees_one": security_employees_one},
    }
    return res


async def post_security_employees(
    request: Request,
    db: Session,
    raw_data: schemas.PostSecurityEmployees,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    email: str = raw_data.email
    job_role: str = raw_data.job_role
    site_location: str = raw_data.site_location
    employment_status: str = raw_data.employment_status
    join_date_dt: str = convert_to_datetime(raw_data.join_date_dt)
    profile_photo: str = raw_data.profile_photo
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "email": email,
        "phone": phone,
        "user_id": user_id,
        "job_role": job_role,
        "full_name": full_name,
        "join_date_dt": join_date_dt,
        "created_at_dt": created_at_dt,
        "profile_photo": profile_photo,
        "site_location": site_location,
        "updated_at_dt": updated_at_dt,
        "employment_status": employment_status,
    }
    new_security_employees = models.SecurityEmployees(**record_to_be_added)
    db.add(new_security_employees)
    db.commit()
    db.refresh(new_security_employees)
    security_employees_inserted_record = new_security_employees.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "security_employees_inserted_record": security_employees_inserted_record
        },
    }
    return res


async def put_security_employees_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSecurityEmployeesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    email: str = raw_data.email
    job_role: str = raw_data.job_role
    site_location: str = raw_data.site_location
    employment_status: str = raw_data.employment_status
    join_date_dt: str = convert_to_datetime(raw_data.join_date_dt)
    profile_photo: str = raw_data.profile_photo
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SecurityEmployees)
    query = query.filter(and_(models.SecurityEmployees.id == id))
    security_employees_edited_record = query.first()

    if security_employees_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "phone": phone,
            "user_id": user_id,
            "job_role": job_role,
            "full_name": full_name,
            "join_date_dt": join_date_dt,
            "created_at_dt": created_at_dt,
            "profile_photo": profile_photo,
            "site_location": site_location,
            "updated_at_dt": updated_at_dt,
            "employment_status": employment_status,
        }.items():
            setattr(security_employees_edited_record, key, value)

        db.commit()

        db.refresh(security_employees_edited_record)

        security_employees_edited_record = (
            security_employees_edited_record.to_dict()
            if hasattr(security_employees_edited_record, "to_dict")
            else vars(security_employees_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"security_employees_edited_record": security_employees_edited_record},
    }
    return res


async def delete_security_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SecurityEmployees)
    query = query.filter(and_(models.SecurityEmployees.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        security_employees_deleted = record_to_delete.to_dict()
    else:
        security_employees_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"security_employees_deleted": security_employees_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """bUcVtQroF4CPlBe2bVd12sph9JsaGKaa2YliQOFGJ8Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_equipment_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EquipmentAssignments)
    query = query.filter(and_(models.EquipmentAssignments.id == id))

    equipment_assignments_one = query.first()

    equipment_assignments_one = (
        (
            equipment_assignments_one.to_dict()
            if hasattr(equipment_assignments_one, "to_dict")
            else vars(equipment_assignments_one)
        )
        if equipment_assignments_one
        else equipment_assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equipment_assignments_one": equipment_assignments_one},
    }
    return res


async def post_equipment_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostEquipmentAssignments,
):
    employee_id: Union[int, float] = raw_data.employee_id
    inventory_item_id: Union[int, float] = raw_data.inventory_item_id
    issued_date_dt: str = convert_to_datetime(raw_data.issued_date_dt)
    expected_return_date_dt: str = convert_to_datetime(raw_data.expected_return_date_dt)
    actual_return_date_dt: str = convert_to_datetime(raw_data.actual_return_date_dt)
    assignment_status: str = raw_data.assignment_status
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "employee_id": employee_id,
        "created_at_dt": created_at_dt,
        "issued_date_dt": issued_date_dt,
        "assignment_status": assignment_status,
        "inventory_item_id": inventory_item_id,
        "actual_return_date_dt": actual_return_date_dt,
        "expected_return_date_dt": expected_return_date_dt,
    }
    new_equipment_assignments = models.EquipmentAssignments(**record_to_be_added)
    db.add(new_equipment_assignments)
    db.commit()
    db.refresh(new_equipment_assignments)
    equipment_assignments_inserted_record = new_equipment_assignments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "equipment_assignments_inserted_record": equipment_assignments_inserted_record
        },
    }
    return res


async def put_equipment_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEquipmentAssignmentsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    inventory_item_id: Union[int, float] = raw_data.inventory_item_id
    issued_date_dt: str = convert_to_datetime(raw_data.issued_date_dt)
    expected_return_date_dt: str = convert_to_datetime(raw_data.expected_return_date_dt)
    actual_return_date_dt: str = convert_to_datetime(raw_data.actual_return_date_dt)
    assignment_status: str = raw_data.assignment_status
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EquipmentAssignments)
    query = query.filter(and_(models.EquipmentAssignments.id == id))
    equipment_assignments_edited_record = query.first()

    if equipment_assignments_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "employee_id": employee_id,
            "created_at_dt": created_at_dt,
            "issued_date_dt": issued_date_dt,
            "assignment_status": assignment_status,
            "inventory_item_id": inventory_item_id,
            "actual_return_date_dt": actual_return_date_dt,
            "expected_return_date_dt": expected_return_date_dt,
        }.items():
            setattr(equipment_assignments_edited_record, key, value)

        db.commit()

        db.refresh(equipment_assignments_edited_record)

        equipment_assignments_edited_record = (
            equipment_assignments_edited_record.to_dict()
            if hasattr(equipment_assignments_edited_record, "to_dict")
            else vars(equipment_assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "equipment_assignments_edited_record": equipment_assignments_edited_record
        },
    }
    return res


async def delete_equipment_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EquipmentAssignments)
    query = query.filter(and_(models.EquipmentAssignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        equipment_assignments_deleted = record_to_delete.to_dict()
    else:
        equipment_assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equipment_assignments_deleted": equipment_assignments_deleted},
    }
    return res


async def get_security_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SecurityInventory)
    query = query.filter(and_(models.SecurityInventory.id == id))

    security_inventory_one = query.first()

    security_inventory_one = (
        (
            security_inventory_one.to_dict()
            if hasattr(security_inventory_one, "to_dict")
            else vars(security_inventory_one)
        )
        if security_inventory_one
        else security_inventory_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"security_inventory_one": security_inventory_one},
    }
    return res


async def post_security_inventory(
    request: Request,
    db: Session,
    raw_data: schemas.PostSecurityInventory,
):
    item_name: str = raw_data.item_name
    category: str = raw_data.category
    total_quantity: Union[int, float] = raw_data.total_quantity
    available_quantity: Union[int, float] = raw_data.available_quantity
    item_condition: str = raw_data.item_condition
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "category": category,
        "item_name": item_name,
        "created_at_dt": created_at_dt,
        "item_condition": item_condition,
        "total_quantity": total_quantity,
        "last_updated_dt": last_updated_dt,
        "available_quantity": available_quantity,
    }
    new_security_inventory = models.SecurityInventory(**record_to_be_added)
    db.add(new_security_inventory)
    db.commit()
    db.refresh(new_security_inventory)
    security_inventory_inserted_record = new_security_inventory.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "security_inventory_inserted_record": security_inventory_inserted_record
        },
    }
    return res


async def put_security_inventory_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSecurityInventoryId,
):
    id: str = raw_data.id
    item_name: str = raw_data.item_name
    category: str = raw_data.category
    total_quantity: Union[int, float] = raw_data.total_quantity
    available_quantity: Union[int, float] = raw_data.available_quantity
    item_condition: str = raw_data.item_condition
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SecurityInventory)
    query = query.filter(and_(models.SecurityInventory.id == id))
    security_inventory_edited_record = query.first()

    if security_inventory_edited_record:
        for key, value in {
            "id": id,
            "category": category,
            "item_name": item_name,
            "created_at_dt": created_at_dt,
            "item_condition": item_condition,
            "total_quantity": total_quantity,
            "last_updated_dt": last_updated_dt,
            "available_quantity": available_quantity,
        }.items():
            setattr(security_inventory_edited_record, key, value)

        db.commit()

        db.refresh(security_inventory_edited_record)

        security_inventory_edited_record = (
            security_inventory_edited_record.to_dict()
            if hasattr(security_inventory_edited_record, "to_dict")
            else vars(security_inventory_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"security_inventory_edited_record": security_inventory_edited_record},
    }
    return res


async def delete_security_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SecurityInventory)
    query = query.filter(and_(models.SecurityInventory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        security_inventory_deleted = record_to_delete.to_dict()
    else:
        security_inventory_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"security_inventory_deleted": security_inventory_deleted},
    }
    return res


async def get_duty_shifts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DutyShifts)
    query = query.filter(and_(models.DutyShifts.id == id))

    duty_shifts_one = query.first()

    duty_shifts_one = (
        (
            duty_shifts_one.to_dict()
            if hasattr(duty_shifts_one, "to_dict")
            else vars(duty_shifts_one)
        )
        if duty_shifts_one
        else duty_shifts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_shifts_one": duty_shifts_one},
    }
    return res


async def post_duty_shifts(
    request: Request,
    db: Session,
    raw_data: schemas.PostDutyShifts,
):
    employee_id: Union[int, float] = raw_data.employee_id
    site_location: str = raw_data.site_location
    shift_date_dt: str = convert_to_datetime(raw_data.shift_date_dt)
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    duty_type: str = raw_data.duty_type
    shift_status: str = raw_data.shift_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "duty_type": duty_type,
        "employee_id": employee_id,
        "end_time_dt": end_time_dt,
        "shift_status": shift_status,
        "created_at_dt": created_at_dt,
        "shift_date_dt": shift_date_dt,
        "site_location": site_location,
        "start_time_dt": start_time_dt,
    }
    new_duty_shifts = models.DutyShifts(**record_to_be_added)
    db.add(new_duty_shifts)
    db.commit()
    db.refresh(new_duty_shifts)
    duty_shifts_inserted_record = new_duty_shifts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_shifts_inserted_record": duty_shifts_inserted_record},
    }
    return res


async def put_duty_shifts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDutyShiftsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    site_location: str = raw_data.site_location
    shift_date_dt: str = convert_to_datetime(raw_data.shift_date_dt)
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    duty_type: str = raw_data.duty_type
    shift_status: str = raw_data.shift_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DutyShifts)
    query = query.filter(and_(models.DutyShifts.id == id))
    duty_shifts_edited_record = query.first()

    if duty_shifts_edited_record:
        for key, value in {
            "id": id,
            "duty_type": duty_type,
            "employee_id": employee_id,
            "end_time_dt": end_time_dt,
            "shift_status": shift_status,
            "created_at_dt": created_at_dt,
            "shift_date_dt": shift_date_dt,
            "site_location": site_location,
            "start_time_dt": start_time_dt,
        }.items():
            setattr(duty_shifts_edited_record, key, value)

        db.commit()

        db.refresh(duty_shifts_edited_record)

        duty_shifts_edited_record = (
            duty_shifts_edited_record.to_dict()
            if hasattr(duty_shifts_edited_record, "to_dict")
            else vars(duty_shifts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_shifts_edited_record": duty_shifts_edited_record},
    }
    return res


async def delete_duty_shifts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DutyShifts)
    query = query.filter(and_(models.DutyShifts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        duty_shifts_deleted = record_to_delete.to_dict()
    else:
        duty_shifts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_shifts_deleted": duty_shifts_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJlc2NzdXBlcnZpc2lvckBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI2MGNlNjc4ZTYyNWM0YmZhOWVlZDE0M2I3OGI5M2NjMyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJTdXBlcnZpc2lvckVTQyIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NDk0NTUwMywgImV4cGlyeV90aW1lIjogMTc4NDk0NTUwM32kg0uxLIhgUroJs1uAMj1tG7et_GgWt58j1Cxys59VFTMZPgB8JtwUIKOkOfV62-2f_BQMHHQia-pdzatkmIsI",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_a7c8b6bb6ca54bbfbf704ea67c396077",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """bUcVtQroF4CPlBe2bVd12sph9JsaGKaa2YliQOFGJ8Y=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """bUcVtQroF4CPlBe2bVd12sph9JsaGKaa2YliQOFGJ8Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res
