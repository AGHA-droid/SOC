import os


def get_qnap_storage_metrics(mode: str | None = None) -> dict:
    active_mode = (mode or os.getenv("QNAP_MODE", "simulated")).lower()
    if active_mode == "live":
        # TODO: Wire QNAP SNMP / management API check using env credentials
        pass

    return {
        "source": "qnap-simulated",
        "raid_status": "Healthy (RAID 5)",
        "pool_usage_pct": 58,
        "link_speed": "10GbE SFP+",
    }
