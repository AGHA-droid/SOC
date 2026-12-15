import asyncio
import random
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from database import Base, SessionLocal, engine
from models import AlertModel, DeviceModel
from routers import dashboard, devices

app = FastAPI(
    title="Data Center Cybersecurity Platform",
    description="Centralized Network and Security Management",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def seed_initial_data():
    db = SessionLocal()
    try:
        if db.query(DeviceModel).count() == 0:
            db.add_all(
                [
                    DeviceModel(
                        ip_address="192.168.10.1",
                        mac_address="D4:01:C3:8A:11:01",
                        hostname="MikroTik-Core-CCR",
                        vendor="MikroTik",
                        device_type="Router",
                        vlan="VLAN 10 (Management)",
                        status="approved",
                    ),
                    DeviceModel(
                        ip_address="192.168.10.10",
                        mac_address="24:5E:BE:4C:92:10",
                        hostname="QNAP-NAS-Primary",
                        vendor="QNAP Systems",
                        device_type="Storage Server",
                        vlan="VLAN 10 (Management)",
                        status="approved",
                    ),
                    DeviceModel(
                        ip_address="192.168.20.15",
                        mac_address="00:1B:44:11:3A:B7",
                        hostname="SOC-Ubuntu-Collector",
                        vendor="Dell Inc.",
                        device_type="Linux Server",
                        vlan="VLAN 20 (Servers)",
                        status="approved",
                    ),
                    DeviceModel(
                        ip_address="192.168.10.88",
                        mac_address="A8:60:B6:2F:91:E4",
                        hostname="Unknown-Host-88",
                        vendor="Unknown Vendor",
                        device_type="Unclassified",
                        vlan="VLAN 10 (Management)",
                        status="unknown",
                    ),
                ]
            )

        if db.query(AlertModel).count() == 0:
            db.add_all(
                [
                    AlertModel(
                        source="Suricata IDS",
                        severity="High",
                        title="ET SCAN Possible SSH Brute-Force Attempt",
                        src_ip="185.220.101.44",
                        dst_ip="192.168.10.10",
                        acknowledged=False,
                    ),
                    AlertModel(
                        source="Wazuh SIEM",
                        severity="Medium",
                        title="New Unrecognized MAC Address Joined Management VLAN",
                        src_ip="192.168.10.88",
                        dst_ip="192.168.10.1",
                        acknowledged=False,
                    ),
                ]
            )

        db.commit()
    finally:
        db.close()


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine, checkfirst=True)
    seed_initial_data()
app.include_router(dashboard.router)
app.include_router(devices.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Data Center Cybersecurity Platform",
        "status": "Running",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.websocket("/ws/telemetry")
async def telemetry_stream(websocket: WebSocket):
    await websocket.accept()
    # Smooth drifting baselines for Dual-WAN (300 Mbps primary / 100 Mbps backup) and MikroTik CPU
    wan1_dl_base = 155.0
    wan1_ul_base = 38.0
    wan2_dl_base = 12.0
    cpu_base = 19.0
    tick = 0

    try:
        while True:
            tick += 1

            # Gentle mean-reverting drift
            wan1_dl_base = max(90.0, min(230.0, wan1_dl_base + random.uniform(-6.5, 6.5) + (155.0 - wan1_dl_base) * 0.04))
            wan1_ul_base = max(18.0, min(65.0, wan1_ul_base + random.uniform(-2.5, 2.5) + (38.0 - wan1_ul_base) * 0.05))
            wan2_dl_base = max(4.0, min(28.0, wan2_dl_base + random.uniform(-1.5, 1.5) + (12.0 - wan2_dl_base) * 0.06))
            cpu_base = max(12.0, min(35.0, cpu_base + random.uniform(-1.8, 1.8) + (19.0 - cpu_base) * 0.06))

            # Occasional short-lived traffic or CPU spike (~8% chance per 2s tick)
            dl_spike = random.uniform(25.0, 55.0) if random.random() < 0.08 else 0.0
            ul_spike = random.uniform(8.0, 18.0) if random.random() < 0.06 else 0.0
            wan2_spike = random.uniform(10.0, 25.0) if random.random() < 0.05 else 0.0
            cpu_spike = random.uniform(10.0, 24.0) if random.random() < 0.08 else 0.0

            payload = {
                "wan1_download_mbps": round(max(10.0, min(295.0, wan1_dl_base + dl_spike + random.uniform(-3.0, 3.0))), 1),
                "wan1_upload_mbps": round(max(5.0, min(95.0, wan1_ul_base + ul_spike + random.uniform(-1.5, 1.5))), 1),
                "wan2_download_mbps": round(max(1.0, min(90.0, wan2_dl_base + wan2_spike + random.uniform(-1.0, 1.0))), 1),
                "mikrotik_cpu_pct": int(round(max(5.0, min(85.0, cpu_base + cpu_spike + random.uniform(-1.5, 1.5))))),
                "sample_tick": tick,
            }
            await websocket.send_json(payload)
            await asyncio.sleep(2)
    except WebSocketDisconnect:
        pass