import os
import random

ALERT_TEMPLATES = [
    {
        "source": "Suricata IDS",
        "severity": "High",
        "title": "ET SCAN Possible SSH Brute-Force Attempt",
        "src_ip": "185.220.101.44",
        "dst_ip": "192.168.10.10",
    },
    {
        "source": "Wazuh SIEM",
        "severity": "Medium",
        "title": "New Unrecognized MAC Address Joined Management VLAN",
        "src_ip": "192.168.10.88",
        "dst_ip": "192.168.10.1",
    },
    {
        "source": "Suricata IDS",
        "severity": "High",
        "title": "ET POLICY Suspicious Outbound Port Scan Detected",
        "src_ip": "192.168.20.15",
        "dst_ip": "198.51.100.77",
    },
]


def generate_simulated_alert(mode: str | None = None) -> dict:
    active_mode = (mode or os.getenv("SENSORS_MODE", "simulated")).lower()
    if active_mode == "live":
        # TODO: Pull or ingest live events from Suricata / Wazuh
        pass
    return random.choice(ALERT_TEMPLATES).copy()
