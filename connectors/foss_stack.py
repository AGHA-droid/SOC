import os
import random


def get_foss_stack_snapshot(mode: str | None = None) -> dict:
    active_mode = (mode or os.getenv("FOSS_STACK_MODE", "simulated")).lower()
    if active_mode == "live":
        # TODO: Wire live API/exporter checks for Zeek, ntopng, Prometheus, Zabbix, NetBox, AdGuard, Squid, Headwind MDM, PostgreSQL, Redis
        pass

    return {
        "mode": active_mode,
        "vlan_zones": [
            {
                "vlan_id": 10,
                "name": "Management",
                "subnet": "192.168.10.0/24",
                "interface": "eth0 / bridge-mgmt",
                "policy": "Restricted Admin & Out-of-Band Control",
                "active_hosts": 4,
                "status": "isolated",
            },
            {
                "vlan_id": 20,
                "name": "Core Servers & Storage",
                "subnet": "192.168.20.0/24",
                "interface": "sfp-sfpplus1",
                "policy": "East-West Monitored via SPAN (eth1)",
                "active_hosts": 6,
                "status": "monitored",
            },
            {
                "vlan_id": 30,
                "name": "Corporate Users & Managed Android",
                "subnet": "192.168.30.0/24",
                "interface": "bridge-users",
                "policy": "AdGuard DNS + Squid Proxy + Headwind MDM",
                "active_hosts": 14,
                "status": "enforced",
            },
            {
                "vlan_id": 40,
                "name": "Guest / BYOD Wi-Fi",
                "subnet": "192.168.40.0/24",
                "interface": "vlan40-guest",
                "policy": "Client Isolation + Internet-Only DNS Filter",
                "active_hosts": 5,
                "status": "isolated",
            },
            {
                "vlan_id": 50,
                "name": "DMZ",
                "subnet": "192.168.50.0/24",
                "interface": "vlan50-dmz",
                "policy": "Strict Ingress/Egress ACL + Suricata/Zeek DPI",
                "active_hosts": 2,
                "status": "hardened",
            },
        ],
        "nsm_traffic": {
            "zeek": {
                "name": "Zeek NSM",
                "license": "BSD",
                "capture_iface": "eth1 (SPAN)",
                "active_connections": random.randint(410, 620),
                "dns_queries_min": random.randint(180, 310),
                "tls_handshakes_min": random.randint(95, 175),
                "status": "healthy",
            },
            "ntopng": {
                "name": "ntopng Community",
                "license": "GPLv3",
                "dpi_flows": random.randint(320, 510),
                "top_protocol": "TLS / HTTPS (64%)",
                "top_talker": "192.168.20.10 (QNAP-NAS-Primary)",
                "status": "healthy",
            },
        },
        "monitoring_ipam": [
            {
                "tool": "Prometheus",
                "role": "Time-Series Metrics & Exporters",
                "status": "online",
                "metric": f"{random.randint(24, 28)} targets up",
            },
            {
                "tool": "Grafana",
                "role": "NOC / SOC Dashboards",
                "status": "online",
                "metric": "6 dashboards active",
            },
            {
                "tool": "Zabbix",
                "role": "SNMPv3 Infrastructure Health",
                "status": "online",
                "metric": "0 critical triggers",
            },
            {
                "tool": "NetBox",
                "role": "IPAM & DCIM Source of Truth",
                "status": "online",
                "metric": "5 VLANs / 31 prefixes tracked",
            },
        ],
        "filtering_mdm": {
            "adguard_home": {
                "tool": "AdGuard Home",
                "queries_24h": random.randint(18400, 22900),
                "blocked_pct": round(random.uniform(14.2, 19.8), 1),
                "upstream": "Quad9 / Cloudflare DoH",
                "status": "enforcing",
            },
            "squid": {
                "tool": "Squid Proxy",
                "mode": "Explicit SNI / CONNECT ACL",
                "requests_min": random.randint(75, 140),
                "denied_min": random.randint(2, 9),
                "status": "enforcing",
            },
            "headwind_mdm": {
                "tool": "Headwind MDM Community",
                "enrolled_android": 8,
                "compliant_devices": 8,
                "policy_profile": "Corp-Android-Standard",
                "status": "online",
            },
        },
        "data_platform": {
            "postgresql": {
                "engine": "PostgreSQL 16 (Target) / SQLite (Staging)",
                "role": "System of Record (RBAC, Inventory, Audit Logs)",
                "status": "ready",
            },
            "redis": {
                "engine": "Redis 7",
                "role": "WebSocket Pub/Sub, Worker Queue & Rate Limiting",
                "status": "ready",
            },
        },
    }