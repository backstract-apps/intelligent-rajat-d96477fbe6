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


async def get_farms(
    request: Request,
    db: Session,
):

    query = db.query(models.Farms)

    farms_all = query.all()
    farms_all = (
        [new_data.to_dict() for new_data in farms_all] if farms_all else farms_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farms_all": farms_all},
    }
    return res


async def get_farms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Farms)
    query = query.filter(and_(models.Farms.id == id))

    farms_one = query.first()

    farms_one = (
        (farms_one.to_dict() if hasattr(farms_one, "to_dict") else vars(farms_one))
        if farms_one
        else farms_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farms_one": farms_one},
    }
    return res


async def post_farms(
    request: Request,
    db: Session,
    raw_data: schemas.PostFarms,
):
    user_id: Union[int, float] = raw_data.user_id
    nickname: str = raw_data.nickname
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    area_hectares: float = raw_data.area_hectares
    aoi_geojson: str = raw_data.aoi_geojson
    crop_type: str = raw_data.crop_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "latitude": latitude,
        "nickname": nickname,
        "crop_type": crop_type,
        "longitude": longitude,
        "aoi_geojson": aoi_geojson,
        "area_hectares": area_hectares,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_farms = models.Farms(**record_to_be_added)
    db.add(new_farms)
    db.commit()
    db.refresh(new_farms)
    farms_inserted_record = new_farms.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farms_inserted_record": farms_inserted_record},
    }
    return res


async def get_nearby_services(
    request: Request,
    db: Session,
):

    query = db.query(models.NearbyServices)

    nearby_services_all = query.all()
    nearby_services_all = (
        [new_data.to_dict() for new_data in nearby_services_all]
        if nearby_services_all
        else nearby_services_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"nearby_services_all": nearby_services_all},
    }
    return res


async def get_nearby_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NearbyServices)
    query = query.filter(and_(models.NearbyServices.id == id))

    nearby_services_one = query.first()

    nearby_services_one = (
        (
            nearby_services_one.to_dict()
            if hasattr(nearby_services_one, "to_dict")
            else vars(nearby_services_one)
        )
        if nearby_services_one
        else nearby_services_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"nearby_services_one": nearby_services_one},
    }
    return res


async def get_quantum_classifications(
    request: Request,
    db: Session,
):

    query = db.query(models.QuantumClassifications)

    quantum_classifications_all = query.all()
    quantum_classifications_all = (
        [new_data.to_dict() for new_data in quantum_classifications_all]
        if quantum_classifications_all
        else quantum_classifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quantum_classifications_all": quantum_classifications_all},
    }
    return res


async def get_quantum_classifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuantumClassifications)
    query = query.filter(and_(models.QuantumClassifications.id == id))

    quantum_classifications_one = query.first()

    quantum_classifications_one = (
        (
            quantum_classifications_one.to_dict()
            if hasattr(quantum_classifications_one, "to_dict")
            else vars(quantum_classifications_one)
        )
        if quantum_classifications_one
        else quantum_classifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quantum_classifications_one": quantum_classifications_one},
    }
    return res


async def get_weather_readings(
    request: Request,
    db: Session,
):

    query = db.query(models.WeatherReadings)

    weather_readings_all = query.all()
    weather_readings_all = (
        [new_data.to_dict() for new_data in weather_readings_all]
        if weather_readings_all
        else weather_readings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_readings_all": weather_readings_all},
    }
    return res


async def get_weather_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WeatherReadings)
    query = query.filter(and_(models.WeatherReadings.id == id))

    weather_readings_one = query.first()

    weather_readings_one = (
        (
            weather_readings_one.to_dict()
            if hasattr(weather_readings_one, "to_dict")
            else vars(weather_readings_one)
        )
        if weather_readings_one
        else weather_readings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_readings_one": weather_readings_one},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    village: str = raw_data.village
    district: str = raw_data.district
    state: str = raw_data.state
    primary_crop: str = raw_data.primary_crop
    language_pref: str = raw_data.language_pref
    role: str = raw_data.role
    advanced_mode: Union[int, float] = raw_data.advanced_mode
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "role": role,
        "phone": phone,
        "state": state,
        "user_id": user_id,
        "village": village,
        "district": district,
        "primary_crop": primary_crop,
        "advanced_mode": advanced_mode,
        "language_pref": language_pref,
        "updated_at_dt": updated_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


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


async def put_pest_threats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPestThreatsId,
):
    id: str = raw_data.id
    analysis_id: Union[int, float] = raw_data.analysis_id
    threat_name: str = raw_data.threat_name
    risk_level: str = raw_data.risk_level
    risk_score: float = raw_data.risk_score
    organic_control: str = raw_data.organic_control
    chemical_control: str = raw_data.chemical_control
    language_code: str = raw_data.language_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PestThreats)
    query = query.filter(and_(models.PestThreats.id == id))
    pest_threats_edited_record = query.first()

    if pest_threats_edited_record:
        for key, value in {
            "id": id,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "analysis_id": analysis_id,
            "threat_name": threat_name,
            "created_at_dt": created_at_dt,
            "language_code": language_code,
            "organic_control": organic_control,
            "chemical_control": chemical_control,
        }.items():
            setattr(pest_threats_edited_record, key, value)

        db.commit()

        db.refresh(pest_threats_edited_record)

        pest_threats_edited_record = (
            pest_threats_edited_record.to_dict()
            if hasattr(pest_threats_edited_record, "to_dict")
            else vars(pest_threats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_threats_edited_record": pest_threats_edited_record},
    }
    return res


async def delete_pest_threats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PestThreats)
    query = query.filter(and_(models.PestThreats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pest_threats_deleted = record_to_delete.to_dict()
    else:
        pest_threats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_threats_deleted": pest_threats_deleted},
    }
    return res


async def get_saved_farm_analyses(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedFarmAnalyses)

    saved_farm_analyses_all = query.all()
    saved_farm_analyses_all = (
        [new_data.to_dict() for new_data in saved_farm_analyses_all]
        if saved_farm_analyses_all
        else saved_farm_analyses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_farm_analyses_all": saved_farm_analyses_all},
    }
    return res


async def get_saved_farm_analyses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedFarmAnalyses)
    query = query.filter(and_(models.SavedFarmAnalyses.id == id))

    saved_farm_analyses_one = query.first()

    saved_farm_analyses_one = (
        (
            saved_farm_analyses_one.to_dict()
            if hasattr(saved_farm_analyses_one, "to_dict")
            else vars(saved_farm_analyses_one)
        )
        if saved_farm_analyses_one
        else saved_farm_analyses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_farm_analyses_one": saved_farm_analyses_one},
    }
    return res


async def post_saved_farm_analyses(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedFarmAnalyses,
):
    user_id: Union[int, float] = raw_data.user_id
    farm_id: Union[int, float] = raw_data.farm_id
    analysis_id: Union[int, float] = raw_data.analysis_id
    note: str = raw_data.note
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note": note,
        "farm_id": farm_id,
        "user_id": user_id,
        "analysis_id": analysis_id,
        "created_at_dt": created_at_dt,
    }
    new_saved_farm_analyses = models.SavedFarmAnalyses(**record_to_be_added)
    db.add(new_saved_farm_analyses)
    db.commit()
    db.refresh(new_saved_farm_analyses)
    saved_farm_analyses_inserted_record = new_saved_farm_analyses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "saved_farm_analyses_inserted_record": saved_farm_analyses_inserted_record
        },
    }
    return res


async def put_saved_farm_analyses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedFarmAnalysesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    farm_id: Union[int, float] = raw_data.farm_id
    analysis_id: Union[int, float] = raw_data.analysis_id
    note: str = raw_data.note
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SavedFarmAnalyses)
    query = query.filter(and_(models.SavedFarmAnalyses.id == id))
    saved_farm_analyses_edited_record = query.first()

    if saved_farm_analyses_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "farm_id": farm_id,
            "user_id": user_id,
            "analysis_id": analysis_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(saved_farm_analyses_edited_record, key, value)

        db.commit()

        db.refresh(saved_farm_analyses_edited_record)

        saved_farm_analyses_edited_record = (
            saved_farm_analyses_edited_record.to_dict()
            if hasattr(saved_farm_analyses_edited_record, "to_dict")
            else vars(saved_farm_analyses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "saved_farm_analyses_edited_record": saved_farm_analyses_edited_record
        },
    }
    return res


async def delete_saved_farm_analyses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedFarmAnalyses)
    query = query.filter(and_(models.SavedFarmAnalyses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_farm_analyses_deleted = record_to_delete.to_dict()
    else:
        saved_farm_analyses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_farm_analyses_deleted": saved_farm_analyses_deleted},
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


async def get_field_analyses(
    request: Request,
    db: Session,
):

    query = db.query(models.FieldAnalyses)

    field_analyses_all = query.all()
    field_analyses_all = (
        [new_data.to_dict() for new_data in field_analyses_all]
        if field_analyses_all
        else field_analyses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_analyses_all": field_analyses_all},
    }
    return res


async def get_field_analyses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FieldAnalyses)
    query = query.filter(and_(models.FieldAnalyses.id == id))

    field_analyses_one = query.first()

    field_analyses_one = (
        (
            field_analyses_one.to_dict()
            if hasattr(field_analyses_one, "to_dict")
            else vars(field_analyses_one)
        )
        if field_analyses_one
        else field_analyses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_analyses_one": field_analyses_one},
    }
    return res


async def post_field_analyses(
    request: Request,
    db: Session,
    raw_data: schemas.PostFieldAnalyses,
):
    farm_id: Union[int, float] = raw_data.farm_id
    analysis_date: str = convert_to_datetime(raw_data.analysis_date)
    satellite_source: str = raw_data.satellite_source
    health_score: float = raw_data.health_score
    ndvi: float = raw_data.ndvi
    evi: float = raw_data.evi
    ndwi: float = raw_data.ndwi
    reip: float = raw_data.reip
    savi: float = raw_data.savi
    gndvi: float = raw_data.gndvi
    pest_risk_score: float = raw_data.pest_risk_score
    recommendations_json: str = raw_data.recommendations_json
    hotspot_grid_json: str = raw_data.hotspot_grid_json
    weather_snapshot_json: str = raw_data.weather_snapshot_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "evi": evi,
        "ndvi": ndvi,
        "ndwi": ndwi,
        "reip": reip,
        "savi": savi,
        "gndvi": gndvi,
        "farm_id": farm_id,
        "health_score": health_score,
        "analysis_date": analysis_date,
        "created_at_dt": created_at_dt,
        "pest_risk_score": pest_risk_score,
        "satellite_source": satellite_source,
        "hotspot_grid_json": hotspot_grid_json,
        "recommendations_json": recommendations_json,
        "weather_snapshot_json": weather_snapshot_json,
    }
    new_field_analyses = models.FieldAnalyses(**record_to_be_added)
    db.add(new_field_analyses)
    db.commit()
    db.refresh(new_field_analyses)
    field_analyses_inserted_record = new_field_analyses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_analyses_inserted_record": field_analyses_inserted_record},
    }
    return res


async def put_farms_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFarmsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    nickname: str = raw_data.nickname
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    area_hectares: float = raw_data.area_hectares
    aoi_geojson: str = raw_data.aoi_geojson
    crop_type: str = raw_data.crop_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Farms)
    query = query.filter(and_(models.Farms.id == id))
    farms_edited_record = query.first()

    if farms_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "latitude": latitude,
            "nickname": nickname,
            "crop_type": crop_type,
            "longitude": longitude,
            "aoi_geojson": aoi_geojson,
            "area_hectares": area_hectares,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(farms_edited_record, key, value)

        db.commit()

        db.refresh(farms_edited_record)

        farms_edited_record = (
            farms_edited_record.to_dict()
            if hasattr(farms_edited_record, "to_dict")
            else vars(farms_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farms_edited_record": farms_edited_record},
    }
    return res


async def delete_farms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Farms)
    query = query.filter(and_(models.Farms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        farms_deleted = record_to_delete.to_dict()
    else:
        farms_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farms_deleted": farms_deleted},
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


async def get_crop_calendar_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.CropCalendarTasks)

    crop_calendar_tasks_all = query.all()
    crop_calendar_tasks_all = (
        [new_data.to_dict() for new_data in crop_calendar_tasks_all]
        if crop_calendar_tasks_all
        else crop_calendar_tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crop_calendar_tasks_all": crop_calendar_tasks_all},
    }
    return res


async def get_crop_calendar_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CropCalendarTasks)
    query = query.filter(and_(models.CropCalendarTasks.id == id))

    crop_calendar_tasks_one = query.first()

    crop_calendar_tasks_one = (
        (
            crop_calendar_tasks_one.to_dict()
            if hasattr(crop_calendar_tasks_one, "to_dict")
            else vars(crop_calendar_tasks_one)
        )
        if crop_calendar_tasks_one
        else crop_calendar_tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crop_calendar_tasks_one": crop_calendar_tasks_one},
    }
    return res


async def post_crop_calendar_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostCropCalendarTasks,
):
    crop_type: str = raw_data.crop_type
    season: str = raw_data.season
    week_number: Union[int, float] = raw_data.week_number
    task_title: str = raw_data.task_title
    task_description: str = raw_data.task_description
    language_code: str = raw_data.language_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "season": season,
        "crop_type": crop_type,
        "task_title": task_title,
        "week_number": week_number,
        "created_at_dt": created_at_dt,
        "language_code": language_code,
        "task_description": task_description,
    }
    new_crop_calendar_tasks = models.CropCalendarTasks(**record_to_be_added)
    db.add(new_crop_calendar_tasks)
    db.commit()
    db.refresh(new_crop_calendar_tasks)
    crop_calendar_tasks_inserted_record = new_crop_calendar_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "crop_calendar_tasks_inserted_record": crop_calendar_tasks_inserted_record
        },
    }
    return res


async def get_batch_jobs(
    request: Request,
    db: Session,
):

    query = db.query(models.BatchJobs)

    batch_jobs_all = query.all()
    batch_jobs_all = (
        [new_data.to_dict() for new_data in batch_jobs_all]
        if batch_jobs_all
        else batch_jobs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_all": batch_jobs_all},
    }
    return res


async def get_batch_jobs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BatchJobs)
    query = query.filter(and_(models.BatchJobs.id == id))

    batch_jobs_one = query.first()

    batch_jobs_one = (
        (
            batch_jobs_one.to_dict()
            if hasattr(batch_jobs_one, "to_dict")
            else vars(batch_jobs_one)
        )
        if batch_jobs_one
        else batch_jobs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_one": batch_jobs_one},
    }
    return res


async def post_batch_jobs(
    request: Request,
    db: Session,
    raw_data: schemas.PostBatchJobs,
):
    user_id: Union[int, float] = raw_data.user_id
    csv_filename: str = raw_data.csv_filename
    total_fields: Union[int, float] = raw_data.total_fields
    completed_fields: Union[int, float] = raw_data.completed_fields
    status: str = raw_data.status
    results_json: str = raw_data.results_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "csv_filename": csv_filename,
        "results_json": results_json,
        "total_fields": total_fields,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
        "completed_fields": completed_fields,
    }
    new_batch_jobs = models.BatchJobs(**record_to_be_added)
    db.add(new_batch_jobs)
    db.commit()
    db.refresh(new_batch_jobs)
    batch_jobs_inserted_record = new_batch_jobs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_inserted_record": batch_jobs_inserted_record},
    }
    return res


async def put_batch_jobs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBatchJobsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    csv_filename: str = raw_data.csv_filename
    total_fields: Union[int, float] = raw_data.total_fields
    completed_fields: Union[int, float] = raw_data.completed_fields
    status: str = raw_data.status
    results_json: str = raw_data.results_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.BatchJobs)
    query = query.filter(and_(models.BatchJobs.id == id))
    batch_jobs_edited_record = query.first()

    if batch_jobs_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "csv_filename": csv_filename,
            "results_json": results_json,
            "total_fields": total_fields,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
            "completed_fields": completed_fields,
        }.items():
            setattr(batch_jobs_edited_record, key, value)

        db.commit()

        db.refresh(batch_jobs_edited_record)

        batch_jobs_edited_record = (
            batch_jobs_edited_record.to_dict()
            if hasattr(batch_jobs_edited_record, "to_dict")
            else vars(batch_jobs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_edited_record": batch_jobs_edited_record},
    }
    return res


async def post_weather_readings(
    request: Request,
    db: Session,
    raw_data: schemas.PostWeatherReadings,
):
    farm_id: Union[int, float] = raw_data.farm_id
    reading_date: str = convert_to_datetime(raw_data.reading_date)
    temperature_max: float = raw_data.temperature_max
    temperature_min: float = raw_data.temperature_min
    rainfall_mm: float = raw_data.rainfall_mm
    humidity_pct: float = raw_data.humidity_pct
    solar_radiation: float = raw_data.solar_radiation
    wind_speed: float = raw_data.wind_speed
    source: str = raw_data.source
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "source": source,
        "farm_id": farm_id,
        "wind_speed": wind_speed,
        "rainfall_mm": rainfall_mm,
        "humidity_pct": humidity_pct,
        "reading_date": reading_date,
        "created_at_dt": created_at_dt,
        "solar_radiation": solar_radiation,
        "temperature_max": temperature_max,
        "temperature_min": temperature_min,
    }
    new_weather_readings = models.WeatherReadings(**record_to_be_added)
    db.add(new_weather_readings)
    db.commit()
    db.refresh(new_weather_readings)
    weather_readings_inserted_record = new_weather_readings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_readings_inserted_record": weather_readings_inserted_record},
    }
    return res


async def put_weather_readings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWeatherReadingsId,
):
    id: str = raw_data.id
    farm_id: Union[int, float] = raw_data.farm_id
    reading_date: str = convert_to_datetime(raw_data.reading_date)
    temperature_max: float = raw_data.temperature_max
    temperature_min: float = raw_data.temperature_min
    rainfall_mm: float = raw_data.rainfall_mm
    humidity_pct: float = raw_data.humidity_pct
    solar_radiation: float = raw_data.solar_radiation
    wind_speed: float = raw_data.wind_speed
    source: str = raw_data.source
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WeatherReadings)
    query = query.filter(and_(models.WeatherReadings.id == id))
    weather_readings_edited_record = query.first()

    if weather_readings_edited_record:
        for key, value in {
            "id": id,
            "source": source,
            "farm_id": farm_id,
            "wind_speed": wind_speed,
            "rainfall_mm": rainfall_mm,
            "humidity_pct": humidity_pct,
            "reading_date": reading_date,
            "created_at_dt": created_at_dt,
            "solar_radiation": solar_radiation,
            "temperature_max": temperature_max,
            "temperature_min": temperature_min,
        }.items():
            setattr(weather_readings_edited_record, key, value)

        db.commit()

        db.refresh(weather_readings_edited_record)

        weather_readings_edited_record = (
            weather_readings_edited_record.to_dict()
            if hasattr(weather_readings_edited_record, "to_dict")
            else vars(weather_readings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_readings_edited_record": weather_readings_edited_record},
    }
    return res


async def delete_weather_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WeatherReadings)
    query = query.filter(and_(models.WeatherReadings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        weather_readings_deleted = record_to_delete.to_dict()
    else:
        weather_readings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_readings_deleted": weather_readings_deleted},
    }
    return res


async def post_nearby_services(
    request: Request,
    db: Session,
    raw_data: schemas.PostNearbyServices,
):
    name: str = raw_data.name
    service_type: str = raw_data.service_type
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    address: str = raw_data.address
    phone: str = raw_data.phone
    district: str = raw_data.district
    state: str = raw_data.state
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "phone": phone,
        "state": state,
        "address": address,
        "district": district,
        "latitude": latitude,
        "is_active": is_active,
        "longitude": longitude,
        "service_type": service_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_nearby_services = models.NearbyServices(**record_to_be_added)
    db.add(new_nearby_services)
    db.commit()
    db.refresh(new_nearby_services)
    nearby_services_inserted_record = new_nearby_services.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"nearby_services_inserted_record": nearby_services_inserted_record},
    }
    return res


async def put_nearby_services_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNearbyServicesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    service_type: str = raw_data.service_type
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    address: str = raw_data.address
    phone: str = raw_data.phone
    district: str = raw_data.district
    state: str = raw_data.state
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NearbyServices)
    query = query.filter(and_(models.NearbyServices.id == id))
    nearby_services_edited_record = query.first()

    if nearby_services_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "phone": phone,
            "state": state,
            "address": address,
            "district": district,
            "latitude": latitude,
            "is_active": is_active,
            "longitude": longitude,
            "service_type": service_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(nearby_services_edited_record, key, value)

        db.commit()

        db.refresh(nearby_services_edited_record)

        nearby_services_edited_record = (
            nearby_services_edited_record.to_dict()
            if hasattr(nearby_services_edited_record, "to_dict")
            else vars(nearby_services_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"nearby_services_edited_record": nearby_services_edited_record},
    }
    return res


async def delete_nearby_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NearbyServices)
    query = query.filter(and_(models.NearbyServices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        nearby_services_deleted = record_to_delete.to_dict()
    else:
        nearby_services_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"nearby_services_deleted": nearby_services_deleted},
    }
    return res


async def put_field_analyses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFieldAnalysesId,
):
    id: str = raw_data.id
    farm_id: Union[int, float] = raw_data.farm_id
    analysis_date: str = convert_to_datetime(raw_data.analysis_date)
    satellite_source: str = raw_data.satellite_source
    health_score: float = raw_data.health_score
    ndvi: float = raw_data.ndvi
    evi: float = raw_data.evi
    ndwi: float = raw_data.ndwi
    reip: float = raw_data.reip
    savi: float = raw_data.savi
    gndvi: float = raw_data.gndvi
    pest_risk_score: float = raw_data.pest_risk_score
    recommendations_json: str = raw_data.recommendations_json
    hotspot_grid_json: str = raw_data.hotspot_grid_json
    weather_snapshot_json: str = raw_data.weather_snapshot_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FieldAnalyses)
    query = query.filter(and_(models.FieldAnalyses.id == id))
    field_analyses_edited_record = query.first()

    if field_analyses_edited_record:
        for key, value in {
            "id": id,
            "evi": evi,
            "ndvi": ndvi,
            "ndwi": ndwi,
            "reip": reip,
            "savi": savi,
            "gndvi": gndvi,
            "farm_id": farm_id,
            "health_score": health_score,
            "analysis_date": analysis_date,
            "created_at_dt": created_at_dt,
            "pest_risk_score": pest_risk_score,
            "satellite_source": satellite_source,
            "hotspot_grid_json": hotspot_grid_json,
            "recommendations_json": recommendations_json,
            "weather_snapshot_json": weather_snapshot_json,
        }.items():
            setattr(field_analyses_edited_record, key, value)

        db.commit()

        db.refresh(field_analyses_edited_record)

        field_analyses_edited_record = (
            field_analyses_edited_record.to_dict()
            if hasattr(field_analyses_edited_record, "to_dict")
            else vars(field_analyses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_analyses_edited_record": field_analyses_edited_record},
    }
    return res


async def delete_field_analyses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FieldAnalyses)
    query = query.filter(and_(models.FieldAnalyses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        field_analyses_deleted = record_to_delete.to_dict()
    else:
        field_analyses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_analyses_deleted": field_analyses_deleted},
    }
    return res


async def post_quantum_classifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuantumClassifications,
):
    analysis_id: Union[int, float] = raw_data.analysis_id
    crop_type_detected: str = raw_data.crop_type_detected
    classification_confidence: float = raw_data.classification_confidence
    irrigation_recommendation: str = raw_data.irrigation_recommendation
    circuit_metadata_json: str = raw_data.circuit_metadata_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "analysis_id": analysis_id,
        "created_at_dt": created_at_dt,
        "crop_type_detected": crop_type_detected,
        "circuit_metadata_json": circuit_metadata_json,
        "classification_confidence": classification_confidence,
        "irrigation_recommendation": irrigation_recommendation,
    }
    new_quantum_classifications = models.QuantumClassifications(**record_to_be_added)
    db.add(new_quantum_classifications)
    db.commit()
    db.refresh(new_quantum_classifications)
    quantum_classifications_inserted_record = new_quantum_classifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "quantum_classifications_inserted_record": quantum_classifications_inserted_record
        },
    }
    return res


async def put_quantum_classifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuantumClassificationsId,
):
    id: str = raw_data.id
    analysis_id: Union[int, float] = raw_data.analysis_id
    crop_type_detected: str = raw_data.crop_type_detected
    classification_confidence: float = raw_data.classification_confidence
    irrigation_recommendation: str = raw_data.irrigation_recommendation
    circuit_metadata_json: str = raw_data.circuit_metadata_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.QuantumClassifications)
    query = query.filter(and_(models.QuantumClassifications.id == id))
    quantum_classifications_edited_record = query.first()

    if quantum_classifications_edited_record:
        for key, value in {
            "id": id,
            "analysis_id": analysis_id,
            "created_at_dt": created_at_dt,
            "crop_type_detected": crop_type_detected,
            "circuit_metadata_json": circuit_metadata_json,
            "classification_confidence": classification_confidence,
            "irrigation_recommendation": irrigation_recommendation,
        }.items():
            setattr(quantum_classifications_edited_record, key, value)

        db.commit()

        db.refresh(quantum_classifications_edited_record)

        quantum_classifications_edited_record = (
            quantum_classifications_edited_record.to_dict()
            if hasattr(quantum_classifications_edited_record, "to_dict")
            else vars(quantum_classifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "quantum_classifications_edited_record": quantum_classifications_edited_record
        },
    }
    return res


async def delete_batch_jobs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BatchJobs)
    query = query.filter(and_(models.BatchJobs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        batch_jobs_deleted = record_to_delete.to_dict()
    else:
        batch_jobs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_deleted": batch_jobs_deleted},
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

    secret_key = """6sqmsHBcgg4LqokU3B3EHjaIDa4B8YN7DwDO2ZRsDGo="""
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


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    village: str = raw_data.village
    district: str = raw_data.district
    state: str = raw_data.state
    primary_crop: str = raw_data.primary_crop
    language_pref: str = raw_data.language_pref
    role: str = raw_data.role
    advanced_mode: Union[int, float] = raw_data.advanced_mode
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "role": role,
            "phone": phone,
            "state": state,
            "user_id": user_id,
            "village": village,
            "district": district,
            "primary_crop": primary_crop,
            "advanced_mode": advanced_mode,
            "language_pref": language_pref,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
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
            """6sqmsHBcgg4LqokU3B3EHjaIDa4B8YN7DwDO2ZRsDGo=""",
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


async def put_crop_calendar_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCropCalendarTasksId,
):
    id: str = raw_data.id
    crop_type: str = raw_data.crop_type
    season: str = raw_data.season
    week_number: Union[int, float] = raw_data.week_number
    task_title: str = raw_data.task_title
    task_description: str = raw_data.task_description
    language_code: str = raw_data.language_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CropCalendarTasks)
    query = query.filter(and_(models.CropCalendarTasks.id == id))
    crop_calendar_tasks_edited_record = query.first()

    if crop_calendar_tasks_edited_record:
        for key, value in {
            "id": id,
            "season": season,
            "crop_type": crop_type,
            "task_title": task_title,
            "week_number": week_number,
            "created_at_dt": created_at_dt,
            "language_code": language_code,
            "task_description": task_description,
        }.items():
            setattr(crop_calendar_tasks_edited_record, key, value)

        db.commit()

        db.refresh(crop_calendar_tasks_edited_record)

        crop_calendar_tasks_edited_record = (
            crop_calendar_tasks_edited_record.to_dict()
            if hasattr(crop_calendar_tasks_edited_record, "to_dict")
            else vars(crop_calendar_tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "crop_calendar_tasks_edited_record": crop_calendar_tasks_edited_record
        },
    }
    return res


async def delete_crop_calendar_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CropCalendarTasks)
    query = query.filter(and_(models.CropCalendarTasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        crop_calendar_tasks_deleted = record_to_delete.to_dict()
    else:
        crop_calendar_tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crop_calendar_tasks_deleted": crop_calendar_tasks_deleted},
    }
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

    secret_key = """6sqmsHBcgg4LqokU3B3EHjaIDa4B8YN7DwDO2ZRsDGo="""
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


async def delete_quantum_classifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuantumClassifications)
    query = query.filter(and_(models.QuantumClassifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quantum_classifications_deleted = record_to_delete.to_dict()
    else:
        quantum_classifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quantum_classifications_deleted": quantum_classifications_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJBVklJTkRPODYzQEdNQUlMLkNPTSIsICJ1c2VyX2lkIjogIjM2ZDMwNjVjMjIzYTRkOTY4OWE0ZDg4NDA5YjQzMjg1IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjM2ZDMwNjVjMjIzYTRkOTY4OWE0ZDg4NDA5YjQzMjg1IiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxMDkyMjg1LCAiZXhwaXJ5X3RpbWUiOiAxNzgxMDkyMjg1fbLXq4HTn91omUC6Cq1MypAwwC0cm8z14qcZ6Gv5jQOh3Sr2jOq690odVYjRZ4Ff9aEK54XPb0Q0SeKb6EyodA0",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_40fb705ec3024cc38d3386965a27d95e",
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


async def get_pest_threats(
    request: Request,
    db: Session,
):

    query = db.query(models.PestThreats)

    pest_threats_all = query.all()
    pest_threats_all = (
        [new_data.to_dict() for new_data in pest_threats_all]
        if pest_threats_all
        else pest_threats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_threats_all": pest_threats_all},
    }
    return res


async def get_pest_threats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PestThreats)
    query = query.filter(and_(models.PestThreats.id == id))

    pest_threats_one = query.first()

    pest_threats_one = (
        (
            pest_threats_one.to_dict()
            if hasattr(pest_threats_one, "to_dict")
            else vars(pest_threats_one)
        )
        if pest_threats_one
        else pest_threats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_threats_one": pest_threats_one},
    }
    return res


async def post_pest_threats(
    request: Request,
    db: Session,
    raw_data: schemas.PostPestThreats,
):
    analysis_id: Union[int, float] = raw_data.analysis_id
    threat_name: str = raw_data.threat_name
    risk_level: str = raw_data.risk_level
    risk_score: float = raw_data.risk_score
    organic_control: str = raw_data.organic_control
    chemical_control: str = raw_data.chemical_control
    language_code: str = raw_data.language_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "risk_level": risk_level,
        "risk_score": risk_score,
        "analysis_id": analysis_id,
        "threat_name": threat_name,
        "created_at_dt": created_at_dt,
        "language_code": language_code,
        "organic_control": organic_control,
        "chemical_control": chemical_control,
    }
    new_pest_threats = models.PestThreats(**record_to_be_added)
    db.add(new_pest_threats)
    db.commit()
    db.refresh(new_pest_threats)
    pest_threats_inserted_record = new_pest_threats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pest_threats_inserted_record": pest_threats_inserted_record},
    }
    return res
