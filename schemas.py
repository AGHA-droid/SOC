from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class WanInterface(BaseModel):
    id: str
    name: str
    isp: str
    capacity_mbps: int
    status: str
    download_mbps: float
    upload_mbps: float
    latency_ms: float
    packet_loss_pct: float
    role: str


class DashboardOverview(BaseModel):
    total_devices: int
    unknown_devices: int
    active_alerts: int
    mikrotik_cpu_pct: int
    mikrotik_ram_pct: int
    qnap_raid_status: str
    wan_links: list[WanInterface]


class DeviceRecord(BaseModel):
    id: int
    ip_address: str
    mac_address: str
    hostname: str
    vendor: str
    device_type: str
    vlan: str
    status: str


class DeviceClassifyRequest(BaseModel):
    status: str
    hostname: Optional[str] = None


class DeviceCreateRequest(BaseModel):
    ip_address: str
    mac_address: str
    hostname: str
    vendor: str = "Unknown Vendor"
    device_type: str = "Endpoint"
    vlan: str = "VLAN 10 (Management)"
    status: str = "unknown"


class DeviceUpdateRequest(BaseModel):
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    hostname: Optional[str] = None
    vendor: Optional[str] = None
    device_type: Optional[str] = None
    vlan: Optional[str] = None
    status: Optional[str] = None


class SecurityAlert(BaseModel):
    id: int
    source: str
    severity: str
    title: str
    src_ip: str
    dst_ip: str
    acknowledged: bool


class AlertCreateRequest(BaseModel):
    source: str = "Suricata IDS"
    severity: str = "High"
    title: str
    src_ip: str
    dst_ip: str


class AuditLogEntry(BaseModel):
    id: int
    timestamp: datetime
    actor: str
    action: str
    target: str
    details: str