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




class BatchJobs(Base):
    __tablename__ = "batch_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    csv_filename = Column(String, nullable=True)
    total_fields = Column(Integer, nullable=True)
    completed_fields = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    results_json = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CropCalendarTasks(Base):
    __tablename__ = "crop_calendar_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    crop_type = Column(String)
    season = Column(String, nullable=True)
    week_number = Column(Integer, nullable=True)
    task_title = Column(String)
    task_description = Column(String, nullable=True)
    language_code = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Farms(Base):
    __tablename__ = "farms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    nickname = Column(String, nullable=True)
    latitude = Column(Float)
    longitude = Column(Float)
    area_hectares = Column(Float, nullable=True)
    aoi_geojson = Column(String, nullable=True)
    crop_type = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FieldAnalyses(Base):
    __tablename__ = "field_analyses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farm_id = Column(Integer)
    analysis_date = Column(String, nullable=True)
    satellite_source = Column(String, nullable=True)
    health_score = Column(Float, nullable=True)
    ndvi = Column(Float, nullable=True)
    evi = Column(Float, nullable=True)
    ndwi = Column(Float, nullable=True)
    reip = Column(Float, nullable=True)
    savi = Column(Float, nullable=True)
    gndvi = Column(Float, nullable=True)
    pest_risk_score = Column(Float, nullable=True)
    recommendations_json = Column(String, nullable=True)
    hotspot_grid_json = Column(String, nullable=True)
    weather_snapshot_json = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NearbyServices(Base):
    __tablename__ = "nearby_services"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    service_type = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    address = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    district = Column(String, nullable=True)
    state = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PestThreats(Base):
    __tablename__ = "pest_threats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    analysis_id = Column(Integer)
    threat_name = Column(String)
    risk_level = Column(String, nullable=True)
    risk_score = Column(Float, nullable=True)
    organic_control = Column(String, nullable=True)
    chemical_control = Column(String, nullable=True)
    language_code = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    village = Column(String, nullable=True)
    district = Column(String, nullable=True)
    state = Column(String, nullable=True)
    primary_crop = Column(String, nullable=True)
    language_pref = Column(String, nullable=True)
    role = Column(String, nullable=True)
    advanced_mode = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuantumClassifications(Base):
    __tablename__ = "quantum_classifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    analysis_id = Column(Integer)
    crop_type_detected = Column(String, nullable=True)
    classification_confidence = Column(Float, nullable=True)
    irrigation_recommendation = Column(String, nullable=True)
    circuit_metadata_json = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedFarmAnalyses(Base):
    __tablename__ = "saved_farm_analyses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    farm_id = Column(Integer)
    analysis_id = Column(Integer)
    note = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WeatherReadings(Base):
    __tablename__ = "weather_readings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farm_id = Column(Integer)
    reading_date = Column(String)
    temperature_max = Column(Float, nullable=True)
    temperature_min = Column(Float, nullable=True)
    rainfall_mm = Column(Float, nullable=True)
    humidity_pct = Column(Float, nullable=True)
    solar_radiation = Column(Float, nullable=True)
    wind_speed = Column(Float, nullable=True)
    source = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


