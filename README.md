# Oasira Business

[![HACS Badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![Version](https://img.shields.io/badge/version-1.2.6-blue.svg)](https://github.com/EffortlessHome/Oasira_B2B)

Oasira Business connects a Home Assistant hub to an Oasira Care facility or
Oasira Property property and provides local entities, automations, services,
streaming and backups.

## Available functionality

- Enroll one Home Assistant hub per installation in an Oasira Care facility or Oasira Property property.
- Provide Home Assistant entities for security, presence, doors, windows,
  environmental monitoring, lights, covers, switches, and speech-to-text.
  Speech-to-text is available for account-based entries; enrolled hub entries
  omit that platform.
- Create motion and security sensor groups at startup and maintain the
  integration's standard labels.
- Use the included automation blueprints for security, presence, lighting,
  climate, calendars, appliances, pool management, offline-device reports,
  and other household workflows.
- Use optional Care API presence streaming when enrolled (or when a Care
  API URL and facility ingest key are configured). Updates are only sent when
  a state actually changes — motion, doors, person, safety alerts and
  `no_movement` alerts — plus a presence summary per area whenever the area's
  presence state changes (`last_movement_at`, `minutes_since_movement`, open
  doors, temp/humidity averages). Unchanged states are never re-sent. See the
  integration README for details.

The integration is cloud-connected (`cloud_polling`). Home Assistant
automations and entity management run in Home Assistant; API-backed functions
and streaming require network access to the enrolled Oasira API.

## Installation

### HACS

1. In HACS, add this repository as a custom repository.
2. Find and install **Oasira Business**.
3. Restart Home Assistant.
4. Add **Oasira Business** from **Settings > Devices & services**.

### Manual

1. Copy `custom_components/oasira_b2b` into your Home Assistant
   `custom_components` directory.
2. Restart Home Assistant.
3. Add **Oasira Business** from **Settings > Devices & services**.

## Enroll a hub

The integration supports one configured hub per Home Assistant instance. In
the integration setup form, provide:

- **API URL**: for Care, the API base URL using HTTP or HTTPS, with or without
  a trailing `/v1`; for Property, the API base URL ending in `/api`.
- **Enrollment code**: a one-time code issued from Care's facility hub
  provisioning workflow or Property's Settings → Property → Hub Provisioning.
- **Hub name**: optional; defaults to the Home Assistant location name.

Enrollment identifies Care or Property from the API response, shows the product
in the integration title, and provisions a hub API key for that facility or property.
If the key is revoked or lost, re-enroll the hub with a new code from the same
product and facility or property. Existing entries continue working; entries
created before product identification acquire it when re-enrolled.

Account-based legacy entries can also configure an optional Care API URL and
facility ingest key in the integration options. Configure both values or leave
both blank.

## Services

The `oasira_b2b` domain registers these services:

| Service | Purpose |
| --- | --- |
| `update_entity` | Assign an entity to an area. Administrator only. |
| `add_label_to_entity` | Add a label to an entity. Administrator only. |
| `set_in_bed_state` | Set the in-bed binary sensor state for an area. |
| `send_event` | Send a custom Care API event (alert for safety types, telemetry otherwise). |

For backward compatibility, `update_entity` and `add_label_to_entity` are also
registered under the legacy `oasira` domain.

Service field definitions are in
[`custom_components/oasira_b2b/services.yaml`](custom_components/oasira_b2b/services.yaml).

## Included resources

- Automation blueprints: `custom_components/oasira_b2b/blueprints/`
- Theme: `custom_components/oasira_b2b/themes/`

### Configuration Backups

Once the node is enrolled (or the Care API URL/key options are set), **Oasira Care** or **Oasira Property** appears as a backup location in Home Assistant's native backup feature (Settings → System → Backups). Select it as a location in the automatic backup settings, or when creating a manual backup. Home Assistant creates, encrypts, schedules and prunes the backups (retention is configured in HA), and restoring uses HA's normal restore flow. Backups are stored in the enrolled API, which limits uploads to 100 MB; larger backups fail with an error.

## Requirements

- Home Assistant **2025.1+**
- `recorder` integration enabled
- Internet connection for cloud features
- Optional Care API URL and facility ingest key for Care API streaming

Python requirements are declared in
[`custom_components/oasira_b2b/manifest.json`](custom_components/oasira_b2b/manifest.json)
and are installed by Home Assistant.

## Support

- [Oasira documentation](https://www.oasira.ai/)
- [Report an issue](https://github.com/EffortlessHome/Oasira_B2B/issues)
