from database import Base, SessionLocal, engine
from models import AlertModel, AuditLogModel, DeviceModel


def seed() -> None:
    Base.metadata.create_all(bind=engine, checkfirst=True)
    db = SessionLocal()
    try:
        sample_devices = [
            {
                "ip_address": "192.168.10.1",
                "mac_address": "D4:01:C3:8A:11:01",
                "hostname": "MikroTik-Core-CCR",
                "vendor": "MikroTik",
                "device_type": "Router",
                "vlan": "VLAN 10 (Management)",
                "status": "approved",
            },
            {
                "ip_address": "192.168.10.10",
                "mac_address": "24:5E:BE:4C:92:10",
                "hostname": "QNAP-NAS-Primary",
                "vendor": "QNAP Systems",
                "device_type": "Storage Server",
                "vlan": "VLAN 10 (Management)",
                "status": "approved",
            },
            {
                "ip_address": "192.168.20.15",
                "mac_address": "00:1B:44:11:3A:B7",
                "hostname": "SOC-Ubuntu-Collector",
                "vendor": "Dell Inc.",
                "device_type": "Linux Server",
                "vlan": "VLAN 20 (Servers)",
                "status": "approved",
            },
            {
                "ip_address": "192.168.10.88",
                "mac_address": "A8:60:B6:2F:91:E4",
                "hostname": "Unknown-Host-88",
                "vendor": "Unknown Vendor",
                "device_type": "Unclassified",
                "vlan": "VLAN 10 (Management)",
                "status": "unknown",
            },
        ]

        for dev_data in sample_devices:
            exists = (
                db.query(DeviceModel)
                .filter(
                    DeviceModel.ip_address == dev_data["ip_address"],
                    DeviceModel.mac_address == dev_data["mac_address"],
                )
                .first()
            )
            if not exists:
                db.add(DeviceModel(**dev_data))

        sample_alerts = [
            {
                "source": "Suricata IDS",
                "severity": "High",
                "title": "ET SCAN Possible SSH Brute-Force Attempt",
                "src_ip": "185.220.101.44",
                "dst_ip": "192.168.10.10",
                "acknowledged": False,
            },
            {
                "source": "Wazuh SIEM",
                "severity": "Medium",
                "title": "New Unrecognized MAC Address Joined Management VLAN",
                "src_ip": "192.168.10.88",
                "dst_ip": "192.168.10.1",
                "acknowledged": False,
            },
        ]

        for alert_data in sample_alerts:
            exists = (
                db.query(AlertModel)
                .filter(
                    AlertModel.title == alert_data["title"],
                    AlertModel.src_ip == alert_data["src_ip"],
                    AlertModel.dst_ip == alert_data["dst_ip"],
                )
                .first()
            )
            if not exists:
                db.add(AlertModel(**alert_data))

        sample_audits = [
            {
                "actor": "SOC-Analyst",
                "action": "SEED_INITIALIZED",
                "target": "soc_platform",
                "details": "Seeded baseline devices and security alerts",
            },
        ]

        for audit_data in sample_audits:
            exists = (
                db.query(AuditLogModel)
                .filter(
                    AuditLogModel.action == audit_data["action"],
                    AuditLogModel.target == audit_data["target"],
                    AuditLogModel.details == audit_data["details"],
                )
                .first()
            )
            if not exists:
                db.add(AuditLogModel(**audit_data))

        db.commit()
        print("Seed completed successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
