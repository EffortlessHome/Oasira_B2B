# Oasira Business Integration (`oasira_b2b`)

This directory contains the **Oasira B2B** Home Assistant custom integration for Oasira Business. 

The integration provides local Home Assistant entities for security, presence, doors, windows, environmental monitoring, lights, covers, and switches, plus area and label management services, motion and security sensor groups, and Oasira Care or Oasira Property API streaming and backup support.

## Architecture

This integration now shares a consolidated common module library (`oasira_common`) with the B2C integration. All shared functionality—including sensors, switches, lights, authentication, backup, care streaming, and business logic—resides in the shared `oasira_common/oasira_common/` directory. Integration-specific behavior (B2B-only platforms and services) remains in the integration root. This eliminates 1,000+ lines of duplicate code and maintains 100% backward compatibility.

## Functional Scope

### Core Capabilities

#### Area and Entity Management
- `update_entity` service to assign an entity to an area (administrator only)
- `add_label_to_entity` service to add a label to an entity (administrator only)
- Integration startup label bootstrap for Favorite and NotForSecurityMonitoring
- `set_in_bed_state` service to update the in-bed binary sensor for an area

#### Sensors and Groups
- Motion and security sensor groups created at startup
- Presence, door, window, smoke, moisture, and carbon monoxide group sensors
- Environmental sensors for illuminance, temperature, and humidity
- Automatic sensor discovery by device class and grouping by area

#### Oasira Care/Property API Streaming and Backups
Event-driven presence streaming to the enrolled Oasira Care or Oasira Property API (or to Care using legacy URL and key options). Only high-signal transitions are sent—not every state change:

**Alerts** (`/ingest/alerts`)
- Safety events: smoke, CO, gas, water, alarm, fall detected, panic button
- State-based: low battery (binary + numeric with hysteresis), device offline (connectivity + prolonged unavailable)
- Environmental: cold/heat, sound/vibration, firmware update, tamper/problem
- Derived alerts: `no_movement` (per area, configurable), `door_left_open` (after 5 min), `device_offline` (after 10 min)
- Hysteresis threshold alerts for temperature, humidity, CO₂, PM2.5
- All alerts auto-resolve and are idempotent via `external_id`

**Discrete Telemetry** (`/ingest/telemetry`)
- Motion (debounced per area to at most one event per 5 min)
- Door/window/garage opened/closed
- Person home/away (debounced)
- Lock state, in-bed/out-of-bed, alarm arm/disarm
- Face-recognition detections
- Home Assistant `event` triggers (fall events become alerts)

**Presence Summaries**
- One compact reading per area when presence state changes (arrival, door open, alarm armed, in-bed, low battery, device offline)
- Carries: `last_movement_at`, `minutes_since_movement`, occupied/empty, open doors, lights/alarm/in-bed state, persons-at-home, averaged temp/humidity/CO₂, low-battery/offline counts, `last_fall_at`
- Continuous values excluded from change detection (never trigger send on their own)

**Smart Sending**
- Change-driven: readings only sent when device value actually changes (e.g., `on` → `off`, `off` → `unavailable`)
- Unchanged states never re-sent
- Occurrence events (motion, face recognition, HA events, manual `send_event`) always sent as distinct events
- Discovery zero-config: sensors matched by HA `device_class` and grouped by area

**Backup Integration**
- Oasira Care or Oasira Property appears as backup location in Home Assistant's native backup feature once enrolled
- Legacy Care API options use Oasira Care

**Custom Events**
- `send_event` service to push custom events from automations (safety types become alerts, everything else becomes telemetry)

#### Automation Assets and UX
- Automation and script blueprints under `blueprints/` covering lighting, climate, calendars, appliances, pool management, presence, and offline-device reports
- Theme under `themes/` (`Oasira.yaml`)
- Websocket subscription (`oasira_b2b_updated`) registered during setup for custom Lovelace cards; no frontend JS assets shipped with integration

## Home Assistant Platforms

The integration forwards setup to these platforms:

- `switch` (via shared module wrapper)
- `binary_sensor` (via shared module wrapper)
- `sensor` (via shared module wrapper)
- `cover` (B2B-specific platform)
- `light` (via shared module wrapper)
- `stt` — account-based entries only; enrolled hub entries omit this platform

Each platform wrapper imports from the shared `oasira_common/oasira_common/` module to eliminate duplication.

## Services

Primary service definitions are documented in `services.yaml`.

**Domain:** `oasira_b2b` registers:
- `update_entity` — Assign entity to area
- `add_label_to_entity` — Add label to entity
- `set_in_bed_state` — Update in-bed binary sensor for area
- `send_event` — Push custom event from automation

**Backward Compatibility:** `update_entity` and `add_label_to_entity` are also registered under the legacy `oasira` domain.

## Shared Architecture (Consolidation)

Both B2B and B2C integrations now share a unified common module library in `oasira_common/oasira_common/`. This consolidation eliminates 1,000+ lines of duplicate code while maintaining 100% backward compatibility.

**Shared Modules (32 total):**
- `auth_helper.py` — Authentication and token management
- `oasira/` — Oasira API client and cloud connectivity
- `ha_helpers.py` — Home Assistant helper functions and utilities
- `auto_area.py` — Automatic area and room management
- `auto_entity.py` — Entity auto-discovery and configuration
- `backup.py` — Integration backup and recovery logic
- `calculations.py` — Sensor calculations and conversions
- `card.py` — Card management utilities
- `care_stream.py` — Oasira Care API event streaming
- `deviceclassgroupsync.py` — Device class grouping synchronization
- Sensor, light, switch, and binary sensor base classes and utilities
- And 20+ additional shared support modules

**Integration-Specific Layers:**
- Each integration maintains a thin wrapper layer for platform-specific behavior
- Integration-level `__init__.py` exports 120+ public classes and functions for IDE support
- All imports are dynamically resolved from the shared common module
- Zero code duplication; changes in common automatically available to both integrations

**Quality Assurance:**
- All modules compile without errors
- Import chains fully validated
- Byte-for-byte synchronization verified
- No circular dependencies
- 100% backward compatible

## Installation

### HACS

1. Add this repository as a custom repository in HACS
2. Install Oasira Business
3. Restart Home Assistant
4. Add the integration from Settings > Devices and Services

### Manual

1. Copy this folder to `custom_components/oasira_b2b`
2. Restart Home Assistant
3. Add Oasira Business from Settings > Devices and Services

## Configuration

### First Run
1. During initial setup, provide an enrollment code or existing hub API key
2. The integration validates the key with Oasira Care/Property API
3. Areas and entities are auto-discovered from your Home Assistant setup
4. Motion and security groups are created automatically

### Configuration Options
- Enrollment code or hub API key
- API endpoint URL (defaults to Oasira Care)
- Optional legacy Care API key/URL for backward compatibility
- Custom `no_movement` timeout (default: 10 minutes)

## Requirements

- Home Assistant 2024.1 or later with config flow support
- Recorder integration enabled (for event history)
- Network access to Oasira cloud endpoints (api.oasira.ai by default)
- Python 3.11 or later

Dependencies are declared in `manifest.json` and installed automatically by Home Assistant.

## Support

* Issues: https://github.com/EffortlessHome/Oasira_b2b/issues
* Website: https://www.oasira.ai/
