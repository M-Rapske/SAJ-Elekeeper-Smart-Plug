from __future__ import annotations

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_USERNAME
from homeassistant.core import HomeAssistant

from .const import CONF_REGION, DEFAULT_REGION

TO_REDACT = {"plant_uid", "plant_name"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict:
    coordinator = entry.runtime_data.coordinator
    return {
        "entry": async_redact_data({
            "username_configured": bool(entry.data.get(CONF_USERNAME)),
            "region": entry.data.get(CONF_REGION, DEFAULT_REGION),
            "plant_uid": entry.data.get("plant_uid"),
            "plant_name": entry.data.get("plant_name"),
        }, TO_REDACT),
        "smart_plugs": {
            "smart_plug_count": len(coordinator.data),
            "smart_plug_api_response_count": coordinator.smart_plug_api_response_count,
            "smart_plug_api_error": coordinator.smart_plug_api_error,
        },
    }
