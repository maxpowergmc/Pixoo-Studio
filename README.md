# Pixoo Studio

An unofficial Home Assistant dashboard and Bluetooth rotation controller for the original 16 × 16 Divoom Pixoo. Runs on the Home Assistant host. The display is controlled through [hass-divoom](https://github.com/d03n3rfr1tz3/hass-divoom). This project is independent of Divoom.

## Installation

1. Use Home Assistant 2026.11 or later. Set up hass-divoom and verify that the Bluetooth display responds to the divoom.clock action. The component uses the raw, text, clock and brightness actions available in hass-divoom 1.5.6.
2. As an administrator open Settings → Marketplace → Add from link. Paste the URL of this GitHub repository. Select the integration, install it and restart Home Assistant.
3. Go to Settings → Devices & services → Add integration → Pixoo Studio. Skip this step if an existing YAML configuration has been imported.
4. Open Pixoo Studio in the sidebar. Under Device, weather & priority sensors, select the discovered display and a Home Assistant weather entity with daily forecasts. Start with one Clock slot, enable Automatic and save. Only one controller and one display are supported.

## Upgrading from a manual installation

Back up Home Assistant, pause Automatic and save. Keep the existing YAML during the first restart. Move the old custom_components/pixoo_studio directory outside custom_components before installing from Marketplace. If a restart is needed, do it after installation. Keep hass-divoom installed. The old pixoo_studio storage key is reused. Do not edit .storage. Check the slots and saved cities and reselect any priority sensors in the panel. Legacy alert identifiers were installation-specific and are no longer bundled. The previous Lovelace card remains available. The integration imports the legacy YAML entry, which can be removed after checking the new config entry. Avoid enabling old automations that send competing commands.

Get future releases under Settings → Updates. Restart when prompted. Restore the backup to roll back the initial migration.

## Display

- Browse 12 clock designs for local and world time. Seconds may skip on slow Bluetooth connections. Day counters show +99 above 99 days.
- Rotate weather, countdowns and selected entity states. Choose fixed pixels or scrolling text, per-slot timing, day and night brightness. A chosen alert sensor in the on state overrides the rotation.
- Administrators can display sensitive states. Choose only data suitable for a shared display. This is not a safety alarm.

## Data

Slots, images and preferences stay in Home Assistant storage. Home weather uses the host weather integration. Optional external lookups are off by default. When enabled, remote weather sends rounded coordinates and city search sends the query to [Open-Meteo](https://open-meteo.com/), using [GeoNames](https://www.geonames.org/) data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Optional IP location uses the server address via [GeoJS](https://www.geojs.io/). Review provider terms before commercial use. Bluetooth rotation runs while the dashboard is closed.
