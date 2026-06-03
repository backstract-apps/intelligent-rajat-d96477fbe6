from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BatchJobs(BaseModel):
    user_id: int
    csv_filename: Optional[str]=None
    total_fields: Optional[Union[int, float]]=None
    completed_fields: Optional[Union[int, float]]=None
    status: Optional[str]=None
    results_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadBatchJobs(BaseModel):
    user_id: int
    csv_filename: Optional[str]=None
    total_fields: Optional[Union[int, float]]=None
    completed_fields: Optional[Union[int, float]]=None
    status: Optional[str]=None
    results_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CropCalendarTasks(BaseModel):
    crop_type: str
    season: Optional[str]=None
    week_number: Optional[Union[int, float]]=None
    task_title: str
    task_description: Optional[str]=None
    language_code: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCropCalendarTasks(BaseModel):
    crop_type: str
    season: Optional[str]=None
    week_number: Optional[Union[int, float]]=None
    task_title: str
    task_description: Optional[str]=None
    language_code: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Farms(BaseModel):
    user_id: int
    nickname: Optional[str]=None
    latitude: float
    longitude: float
    area_hectares: Optional[float]=None
    aoi_geojson: Optional[str]=None
    crop_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFarms(BaseModel):
    user_id: int
    nickname: Optional[str]=None
    latitude: float
    longitude: float
    area_hectares: Optional[float]=None
    aoi_geojson: Optional[str]=None
    crop_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FieldAnalyses(BaseModel):
    farm_id: int
    analysis_date: Optional[str]=None
    satellite_source: Optional[str]=None
    health_score: Optional[float]=None
    ndvi: Optional[float]=None
    evi: Optional[float]=None
    ndwi: Optional[float]=None
    reip: Optional[float]=None
    savi: Optional[float]=None
    gndvi: Optional[float]=None
    pest_risk_score: Optional[float]=None
    recommendations_json: Optional[str]=None
    hotspot_grid_json: Optional[str]=None
    weather_snapshot_json: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadFieldAnalyses(BaseModel):
    farm_id: int
    analysis_date: Optional[str]=None
    satellite_source: Optional[str]=None
    health_score: Optional[float]=None
    ndvi: Optional[float]=None
    evi: Optional[float]=None
    ndwi: Optional[float]=None
    reip: Optional[float]=None
    savi: Optional[float]=None
    gndvi: Optional[float]=None
    pest_risk_score: Optional[float]=None
    recommendations_json: Optional[str]=None
    hotspot_grid_json: Optional[str]=None
    weather_snapshot_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NearbyServices(BaseModel):
    name: str
    service_type: str
    latitude: float
    longitude: float
    address: Optional[str]=None
    phone: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNearbyServices(BaseModel):
    name: str
    service_type: str
    latitude: float
    longitude: float
    address: Optional[str]=None
    phone: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PestThreats(BaseModel):
    analysis_id: int
    threat_name: str
    risk_level: Optional[str]=None
    risk_score: Optional[float]=None
    organic_control: Optional[str]=None
    chemical_control: Optional[str]=None
    language_code: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPestThreats(BaseModel):
    analysis_id: int
    threat_name: str
    risk_level: Optional[str]=None
    risk_score: Optional[float]=None
    organic_control: Optional[str]=None
    chemical_control: Optional[str]=None
    language_code: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    village: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    primary_crop: Optional[str]=None
    language_pref: Optional[str]=None
    role: Optional[str]=None
    advanced_mode: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    village: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    primary_crop: Optional[str]=None
    language_pref: Optional[str]=None
    role: Optional[str]=None
    advanced_mode: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuantumClassifications(BaseModel):
    analysis_id: int
    crop_type_detected: Optional[str]=None
    classification_confidence: Optional[float]=None
    irrigation_recommendation: Optional[str]=None
    circuit_metadata_json: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadQuantumClassifications(BaseModel):
    analysis_id: int
    crop_type_detected: Optional[str]=None
    classification_confidence: Optional[float]=None
    irrigation_recommendation: Optional[str]=None
    circuit_metadata_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedFarmAnalyses(BaseModel):
    user_id: int
    farm_id: int
    analysis_id: int
    note: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSavedFarmAnalyses(BaseModel):
    user_id: int
    farm_id: int
    analysis_id: int
    note: Optional[str]=None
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


class WeatherReadings(BaseModel):
    farm_id: int
    reading_date: str
    temperature_max: Optional[float]=None
    temperature_min: Optional[float]=None
    rainfall_mm: Optional[float]=None
    humidity_pct: Optional[float]=None
    solar_radiation: Optional[float]=None
    wind_speed: Optional[float]=None
    source: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadWeatherReadings(BaseModel):
    farm_id: int
    reading_date: str
    temperature_max: Optional[float]=None
    temperature_min: Optional[float]=None
    rainfall_mm: Optional[float]=None
    humidity_pct: Optional[float]=None
    solar_radiation: Optional[float]=None
    wind_speed: Optional[float]=None
    source: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostFarms(BaseModel):
    user_id: Union[int, float] = Field(...)
    nickname: Optional[str]=None
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    area_hectares: Optional[Any]=None
    aoi_geojson: Optional[str]=None
    crop_type: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    village: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    primary_crop: Optional[str]=None
    language_pref: Optional[str]=None
    role: Optional[str]=None
    advanced_mode: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPestThreatsId(BaseModel):
    id: str = Field(..., max_length=100)
    analysis_id: Union[int, float] = Field(...)
    threat_name: str = Field(..., max_length=100)
    risk_level: Optional[str]=None
    risk_score: Optional[Any]=None
    organic_control: Optional[str]=None
    chemical_control: Optional[str]=None
    language_code: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedFarmAnalyses(BaseModel):
    user_id: Union[int, float] = Field(...)
    farm_id: Union[int, float] = Field(...)
    analysis_id: Union[int, float] = Field(...)
    note: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedFarmAnalysesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    farm_id: Union[int, float] = Field(...)
    analysis_id: Union[int, float] = Field(...)
    note: Optional[str]=None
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



class PostFieldAnalyses(BaseModel):
    farm_id: Union[int, float] = Field(...)
    analysis_date: Optional[str]=None
    satellite_source: Optional[str]=None
    health_score: Optional[Any]=None
    ndvi: Optional[Any]=None
    evi: Optional[Any]=None
    ndwi: Optional[Any]=None
    reip: Optional[Any]=None
    savi: Optional[Any]=None
    gndvi: Optional[Any]=None
    pest_risk_score: Optional[Any]=None
    recommendations_json: Optional[str]=None
    hotspot_grid_json: Optional[str]=None
    weather_snapshot_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFarmsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    nickname: Optional[str]=None
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    area_hectares: Optional[Any]=None
    aoi_geojson: Optional[str]=None
    crop_type: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCropCalendarTasks(BaseModel):
    crop_type: str = Field(..., max_length=50)
    season: Optional[str]=None
    week_number: Optional[Union[int, float]]=None
    task_title: str = Field(..., max_length=200)
    task_description: Optional[str]=None
    language_code: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBatchJobs(BaseModel):
    user_id: Union[int, float] = Field(...)
    csv_filename: Optional[str]=None
    total_fields: Optional[Union[int, float]]=None
    completed_fields: Optional[Union[int, float]]=None
    status: Optional[str]=None
    results_json: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBatchJobsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    csv_filename: Optional[str]=None
    total_fields: Optional[Union[int, float]]=None
    completed_fields: Optional[Union[int, float]]=None
    status: Optional[str]=None
    results_json: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWeatherReadings(BaseModel):
    farm_id: Union[int, float] = Field(...)
    reading_date: str = Field(..., max_length=100)
    temperature_max: Optional[Any]=None
    temperature_min: Optional[Any]=None
    rainfall_mm: Optional[Any]=None
    humidity_pct: Optional[Any]=None
    solar_radiation: Optional[Any]=None
    wind_speed: Optional[Any]=None
    source: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWeatherReadingsId(BaseModel):
    id: str = Field(..., max_length=100)
    farm_id: Union[int, float] = Field(...)
    reading_date: str = Field(..., max_length=100)
    temperature_max: Optional[Any]=None
    temperature_min: Optional[Any]=None
    rainfall_mm: Optional[Any]=None
    humidity_pct: Optional[Any]=None
    solar_radiation: Optional[Any]=None
    wind_speed: Optional[Any]=None
    source: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNearbyServices(BaseModel):
    name: str = Field(..., max_length=200)
    service_type: str = Field(..., max_length=50)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    address: Optional[str]=None
    phone: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNearbyServicesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=200)
    service_type: str = Field(..., max_length=50)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    address: Optional[str]=None
    phone: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFieldAnalysesId(BaseModel):
    id: str = Field(..., max_length=100)
    farm_id: Union[int, float] = Field(...)
    analysis_date: Optional[str]=None
    satellite_source: Optional[str]=None
    health_score: Optional[Any]=None
    ndvi: Optional[Any]=None
    evi: Optional[Any]=None
    ndwi: Optional[Any]=None
    reip: Optional[Any]=None
    savi: Optional[Any]=None
    gndvi: Optional[Any]=None
    pest_risk_score: Optional[Any]=None
    recommendations_json: Optional[str]=None
    hotspot_grid_json: Optional[str]=None
    weather_snapshot_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuantumClassifications(BaseModel):
    analysis_id: Union[int, float] = Field(...)
    crop_type_detected: Optional[str]=None
    classification_confidence: Optional[Any]=None
    irrigation_recommendation: Optional[str]=None
    circuit_metadata_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuantumClassificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    analysis_id: Union[int, float] = Field(...)
    crop_type_detected: Optional[str]=None
    classification_confidence: Optional[Any]=None
    irrigation_recommendation: Optional[str]=None
    circuit_metadata_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    village: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    primary_crop: Optional[str]=None
    language_pref: Optional[str]=None
    role: Optional[str]=None
    advanced_mode: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCropCalendarTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    crop_type: str = Field(..., max_length=50)
    season: Optional[str]=None
    week_number: Optional[Union[int, float]]=None
    task_title: str = Field(..., max_length=200)
    task_description: Optional[str]=None
    language_code: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPestThreats(BaseModel):
    analysis_id: Union[int, float] = Field(...)
    threat_name: str = Field(..., max_length=100)
    risk_level: Optional[str]=None
    risk_score: Optional[Any]=None
    organic_control: Optional[str]=None
    chemical_control: Optional[str]=None
    language_code: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetFarmsIdQueryParams(BaseModel):
    """Query parameter validation for get_farms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNearbyServicesIdQueryParams(BaseModel):
    """Query parameter validation for get_nearby_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuantumClassificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_quantum_classifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWeatherReadingsIdQueryParams(BaseModel):
    """Query parameter validation for get_weather_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePestThreatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_pest_threats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavedFarmAnalysesIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_farm_analyses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedFarmAnalysesIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_farm_analyses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFieldAnalysesIdQueryParams(BaseModel):
    """Query parameter validation for get_field_analyses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFarmsIdQueryParams(BaseModel):
    """Query parameter validation for delete_farms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCropCalendarTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_crop_calendar_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBatchJobsIdQueryParams(BaseModel):
    """Query parameter validation for get_batch_jobs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWeatherReadingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_weather_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNearbyServicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_nearby_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFieldAnalysesIdQueryParams(BaseModel):
    """Query parameter validation for delete_field_analyses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBatchJobsIdQueryParams(BaseModel):
    """Query parameter validation for delete_batch_jobs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCropCalendarTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_crop_calendar_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuantumClassificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quantum_classifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPestThreatsIdQueryParams(BaseModel):
    """Query parameter validation for get_pest_threats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
