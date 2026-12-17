# Open-Source Data Center Cybersecurity Platform

## Overview
A full-stack Security Operations Center (SOC) and infrastructure telemetry control plane built with a FastAPI backend, React + TypeScript + Vite frontend, and PostgreSQL persistence.

## Repository Structure
- `backend/`: FastAPI routers, database models/schemas, audit logging, and connectors.
- `frontend/`: React + TypeScript SOC dashboard across Overview, Telemetry, Devices, and Alerts & Audit views.
- `docs/`: Architecture notes and system documentation.

## Core APIs & Streams
- REST endpoints under `/api/v1` for overview metrics, WAN status, device discovery/classification, alert triage, and audit logs.
- WebSocket stream at `/ws/telemetry` for real-time telemetry updates.
