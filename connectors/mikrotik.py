import os
import random


def get_wan_and_router_metrics(mode: str | None = None) -> dict:
    active_mode = (mode or os.getenv("MIKROTIK_MODE", "simulated")).lower()
    if active_mode == "live":
        # TODO: Wire MikroTik RouterOS API / SNMPv3 client using env credentials
        pass

    return {
        "source": "mikrotik-simulated",
        "mikrotik_cpu_pct": random.randint(14, 28),
        "mikrotik_ram_pct": random.randint(30, 42),
        "wan1": {
            "id": "wan1",
            "name": "WAN 1 (Primary Fiber)",
            "capacity_mbps": 300,
            "download_mbps": round(random.uniform(120.0, 220.0), 1),
            "upload_mbps": round(random.uniform(25.0, 60.0), 1),
            "latency_ms": round(random.uniform(9.0, 15.0), 1),
            "packet_loss_pct": 0.0,
        },
        "wan2": {
            "id": "wan2",
            "name": "WAN 2 (Backup Link)",
            "capacity_mbps": 100,
            "download_mbps": round(random.uniform(8.0, 24.0), 1),
            "upload_mbps": round(random.uniform(3.0, 10.0), 1),
            "latency_ms": round(random.uniform(20.0, 32.0), 1),
            "packet_loss_pct": 0.1,
        },
    }
