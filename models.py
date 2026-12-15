from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Integer, String
from database import Base


class DeviceModel(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String, nullable=False)
    mac_address = Column(String, nullable=False)
    hostname = Column(String, nullable=False)
    vendor = Column(String, nullable=False)
    device_type = Column(String, nullable=False)
    vlan = Column(String, nullable=False)
    status = Column(String, default="unknown")


class AlertModel(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    title = Column(String, nullable=False)
    src_ip = Column(String, nullable=False)
    dst_ip = Column(String, nullable=False)
    acknowledged = Column(Boolean, default=False)


class AuditLogModel(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    actor = Column(String, default="SOC-Analyst", nullable=False)
    action = Column(String, nullable=False)
    target = Column(String, nullable=False)
    details = Column(String, nullable=False)