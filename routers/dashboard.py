from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from audit import record_audit_log
from connectors.mikrotik import get_wan_and_router_metrics
from connectors.qnap import get_qnap_storage_metrics
from connectors.security_sensors import generate_simulated_alert
from database import get_db
from models import AlertModel, AuditLogModel, DeviceModel
from schemas import (
    AlertCreateRequest,
    AuditLogEntry,
    DashboardOverview,
    SecurityAlert,
    WanInterface,
)

router = APIRouter(prefix="/api/v1", tags=["SOC Overview & Telemetry"])


def _build_wan_links(metrics: dict) -> list[WanInterface]:
    wan1 = metrics["wan1"]
    wan2 = metrics["wan2"]
    return [
        WanInterface(
            id=wan1["id"],
            name=wan1["name"],
            isp="ISP-A Fiber",
            capacity_mbps=wan1["capacity_mbps"],
            status="online",
            download_mbps=wan1["download_mbps"],
            upload_mbps=wan1["upload_mbps"],
            latency_ms=wan1["latency_ms"],
            packet_loss_pct=wan1["packet_loss_pct"],
            role="Primary",
        ),
        WanInterface(
            id=wan2["id"],
            name=wan2["name"],
            isp="ISP-B Broadband",
            capacity_mbps=wan2["capacity_mbps"],
            status="online",
            download_mbps=wan2["download_mbps"],
            upload_mbps=wan2["upload_mbps"],
            latency_ms=wan2["latency_ms"],
            packet_loss_pct=wan2["packet_loss_pct"],
            role="Failover / Load-Balance",
        ),
    ]


@router.get("/overview", response_model=DashboardOverview)
def get_overview(db: Session = Depends(get_db)):
    mt = get_wan_and_router_metrics()
    qnap = get_qnap_storage_metrics()

    total_devices = db.query(DeviceModel).count()
    unknown_devices = (
        db.query(DeviceModel).filter(DeviceModel.status == "unknown").count()
    )
    active_alerts = (
        db.query(AlertModel).filter(AlertModel.acknowledged.is_(False)).count()
    )

    return DashboardOverview(
        total_devices=total_devices,
        unknown_devices=unknown_devices,
        active_alerts=active_alerts,
        mikrotik_cpu_pct=mt["mikrotik_cpu_pct"],
        mikrotik_ram_pct=mt["mikrotik_ram_pct"],
        qnap_raid_status=qnap["raid_status"],
        wan_links=_build_wan_links(mt),
    )


@router.get("/wan", response_model=list[WanInterface])
def get_wan_status():
    mt = get_wan_and_router_metrics()
    return _build_wan_links(mt)


@router.get("/alerts", response_model=list[SecurityAlert])
def get_alerts(db: Session = Depends(get_db)):
    return db.query(AlertModel).order_by(AlertModel.id).all()


@router.post("/alerts", response_model=SecurityAlert, status_code=201)
def create_alert(payload: AlertCreateRequest, db: Session = Depends(get_db)):
    new_alert = AlertModel(
        source=payload.source,
        severity=payload.severity,
        title=payload.title,
        src_ip=payload.src_ip,
        dst_ip=payload.dst_ip,
        acknowledged=False,
    )
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)
    record_audit_log(
        db,
        action="ALERT_CREATED",
        target=new_alert.title,
        details=f"{new_alert.source} [{new_alert.severity}] {new_alert.src_ip} -> {new_alert.dst_ip}",
    )
    return new_alert


@router.post("/alerts/simulate", response_model=SecurityAlert, status_code=201)
def simulate_security_alert(db: Session = Depends(get_db)):
    template = generate_simulated_alert()
    new_alert = AlertModel(
        source=template["source"],
        severity=template["severity"],
        title=template["title"],
        src_ip=template["src_ip"],
        dst_ip=template["dst_ip"],
        acknowledged=False,
    )
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)
    record_audit_log(
        db,
        action="ALERT_CREATED",
        target=new_alert.title,
        details=f"[Simulated] {new_alert.source} [{new_alert.severity}] {new_alert.src_ip} -> {new_alert.dst_ip}",
    )
    return new_alert


@router.post("/alerts/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(AlertModel).filter(AlertModel.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.acknowledged = True
    db.commit()
    record_audit_log(
        db,
        action="ALERT_ACKNOWLEDGED",
        target=alert.title,
        details=f"Alert #{alert.id} acknowledged",
    )
    return {"status": "acknowledged", "id": alert_id}


@router.get("/audit-logs", response_model=list[AuditLogEntry])
def get_audit_logs(limit: int = 25, db: Session = Depends(get_db)):
    return (
        db.query(AuditLogModel)
        .order_by(AuditLogModel.id.desc())
        .limit(limit)
        .all()
    )
from connectors.foss_stack import get_foss_stack_snapshot


@router.get("/stack")
def get_foss_stack():
    return get_foss_stack_snapshot()