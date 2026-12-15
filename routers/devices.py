from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from audit import record_audit_log
from database import get_db
from models import DeviceModel
from schemas import DeviceClassifyRequest, DeviceCreateRequest, DeviceRecord

from schemas import (
    DeviceClassifyRequest,
    DeviceCreateRequest,
    DeviceRecord,
    DeviceUpdateRequest,
)
router = APIRouter(prefix="/api/v1/devices", tags=["Device Discovery & Inventory"])


@router.get("/", response_model=list[DeviceRecord])
def list_devices(
    status: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(DeviceModel)
    if status and status != "all":
        query = query.filter(DeviceModel.status == status)
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(
            DeviceModel.hostname.ilike(pattern)
            | DeviceModel.ip_address.ilike(pattern)
            | DeviceModel.mac_address.ilike(pattern)
        )
    return query.order_by(DeviceModel.id).all()


@router.post("/", response_model=DeviceRecord, status_code=201)
def create_device(payload: DeviceCreateRequest, db: Session = Depends(get_db)):
    new_device = DeviceModel(
        ip_address=payload.ip_address.strip(),
        mac_address=payload.mac_address.strip(),
        hostname=payload.hostname.strip(),
        vendor=payload.vendor.strip(),
        device_type=payload.device_type.strip(),
        vlan=payload.vlan.strip(),
        status=payload.status,
    )
    db.add(new_device)
    db.commit()
    db.refresh(new_device)
    record_audit_log(
        db,
        action="DEVICE_ADDED",
        target=new_device.hostname,
        details=f"IP {new_device.ip_address} | MAC {new_device.mac_address} | Status: {new_device.status}",
    )
    return new_device


@router.patch("/{device_id}", response_model=DeviceRecord)
def update_device(
    device_id: int,
    payload: DeviceUpdateRequest,
    db: Session = Depends(get_db),
):
    dev = db.query(DeviceModel).filter(DeviceModel.id == device_id).first()
    if not dev:
        raise HTTPException(status_code=404, detail="Device not found")

    changes: list[str] = []
    if payload.hostname is not None and payload.hostname.strip():
        new_host = payload.hostname.strip()
        if new_host != dev.hostname:
            changes.append(f"hostname: {dev.hostname} -> {new_host}")
            dev.hostname = new_host
    if payload.ip_address is not None and payload.ip_address.strip():
        new_ip = payload.ip_address.strip()
        if new_ip != dev.ip_address:
            changes.append(f"ip: {dev.ip_address} -> {new_ip}")
            dev.ip_address = new_ip
    if payload.mac_address is not None and payload.mac_address.strip():
        new_mac = payload.mac_address.strip()
        if new_mac != dev.mac_address:
            changes.append(f"mac: {dev.mac_address} -> {new_mac}")
            dev.mac_address = new_mac
    if payload.vendor is not None and payload.vendor.strip():
        new_vendor = payload.vendor.strip()
        if new_vendor != dev.vendor:
            changes.append(f"vendor: {dev.vendor} -> {new_vendor}")
            dev.vendor = new_vendor
    if payload.device_type is not None and payload.device_type.strip():
        new_type = payload.device_type.strip()
        if new_type != dev.device_type:
            changes.append(f"type: {dev.device_type} -> {new_type}")
            dev.device_type = new_type
    if payload.vlan is not None and payload.vlan.strip():
        new_vlan = payload.vlan.strip()
        if new_vlan != dev.vlan:
            changes.append(f"vlan: {dev.vlan} -> {new_vlan}")
            dev.vlan = new_vlan
    if payload.status is not None and payload.status.strip():
        new_status = payload.status.strip()
        if new_status != dev.status:
            changes.append(f"status: {dev.status} -> {new_status}")
            dev.status = new_status

    db.commit()
    db.refresh(dev)
    record_audit_log(
        db,
        action="DEVICE_UPDATED",
        target=dev.hostname,
        details=", ".join(changes) if changes else f"Metadata saved ({dev.ip_address})",
    )
    return dev


@router.delete("/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db)):
    dev = db.query(DeviceModel).filter(DeviceModel.id == device_id).first()
    if not dev:
        raise HTTPException(status_code=404, detail="Device not found")

    hostname = dev.hostname
    ip_address = dev.ip_address
    mac_address = dev.mac_address
    db.delete(dev)
    db.commit()
    record_audit_log(
        db,
        action="DEVICE_DELETED",
        target=hostname,
        details=f"Removed IP {ip_address} | MAC {mac_address}",
    )
    return {"status": "deleted", "id": device_id}


@router.delete("/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db)):
    dev = db.query(DeviceModel).filter(DeviceModel.id == device_id).first()
    if not dev:
        raise HTTPException(status_code=404, detail="Device not found")

    hostname = dev.hostname
    ip_address = dev.ip_address
    mac_address = dev.mac_address
    db.delete(dev)
    db.commit()
    record_audit_log(
        db,
        action="DEVICE_DELETED",
        target=hostname,
        details=f"Removed IP {ip_address} | MAC {mac_address}",
    )
    return {"status": "deleted", "id": device_id}