from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
import logging
from time import monotonic
from typing import Final

import httpx
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    ElekeeperApiError,
    ElekeeperAuthenticationError,
    ElekeeperInvalidResponseError,
    ElekeeperV2Client,
    async_authenticate_v2,
    async_create_client,
    async_post_v2,
)
from .const import (
    CONF_LEGACY_SCAN_INTERVAL,
    CONF_PLANT_UID,
    CONF_REGION,
    CONF_SCAN_INTERVAL_MINUTES,
    DEFAULT_REGION,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL_MINUTES,
    MIN_SCAN_INTERVAL_MINUTES,
)
from .models import SmartPlugInfo

_LOGGER = logging.getLogger(__name__)
_AUTH_STATUS_CODES: Final = {401, 403}
_LOGIN_REQUIRED_API_CODE: Final = 10002
_SMART_DEVICE_LIST_PATH: Final = "/api/v2/monitor/plantDevice/listSmartDeviceForWeb"
_SMART_PLUG_DETAIL_PATH: Final = "/api/v2/monitor/device/querySmartDeviceDetail"
_SMART_PLUG_SWITCH_PATH: Final = "/api/v2/remote/ems/setSwitch"
_PENDING_SWITCH_STATE_SECONDS: Final = 15
_DETAIL_TELEMETRY_FIELDS: Final = frozenset(
    {"todayEnergy", "monthEnergy", "voltage", "current"}
)


def _is_login_required_error(error: ElekeeperApiError) -> bool:
    error_code = getattr(error, "code", getattr(error, "error_code", None))
    return str(error_code) == str(_LOGIN_REQUIRED_API_CODE) or (
        f"Elekeeper API error {_LOGIN_REQUIRED_API_CODE}:" in str(error)
    )


def _get_scan_interval(entry: ConfigEntry) -> timedelta:
    configured_minutes = entry.options.get(CONF_SCAN_INTERVAL_MINUTES)
    if configured_minutes is None:
        legacy_seconds = entry.options.get(CONF_LEGACY_SCAN_INTERVAL)
        try:
            configured_minutes = max(1, (int(legacy_seconds) + 59) // 60)
        except (TypeError, ValueError):
            return DEFAULT_SCAN_INTERVAL

    try:
        minutes = int(configured_minutes)
    except (TypeError, ValueError):
        return DEFAULT_SCAN_INTERVAL

    minutes = min(max(minutes, MIN_SCAN_INTERVAL_MINUTES), MAX_SCAN_INTERVAL_MINUTES)
    return timedelta(minutes=minutes)


class ElekeeperDataUpdateCoordinator(DataUpdateCoordinator[list[SmartPlugInfo]]):

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=entry,
            update_interval=_get_scan_interval(entry),
            always_update=False,
        )
        self.config_entry = entry
        self._client: ElekeeperV2Client | None = None
        self.smart_plug_api_error: str | None = None
        self.smart_plug_api_response_count: int | None = None
        self._org_code: str | None = None
        self._pending_switch_states: dict[str, tuple[bool, float]] = {}

    async def _async_setup(self) -> None:
        self._client = await async_create_client(
            self.hass,
            region=self.config_entry.data.get(CONF_REGION, DEFAULT_REGION),
        )
        await self._async_authenticate()

    async def _async_authenticate(self) -> None:
        if self._client is None:
            self._client = await async_create_client(
                self.hass,
                region=self.config_entry.data.get(CONF_REGION, DEFAULT_REGION),
            )
        try:
            await async_authenticate_v2(
                self._client,
                self.config_entry.data[CONF_USERNAME],
                self.config_entry.data[CONF_PASSWORD],
            )
            self._org_code = self._client.org_code
        except ElekeeperAuthenticationError as err:
            raise ConfigEntryAuthFailed("Elekeeper rejected the credentials") from err
        except (
            ElekeeperApiError,
            ElekeeperInvalidResponseError,
            httpx.HTTPError,
        ) as err:
            raise UpdateFailed(f"Unable to authenticate with Elekeeper: {err}") from err

    async def _async_update_data(self) -> list[SmartPlugInfo]:
        try:
            return await self._async_fetch_data()
        except ElekeeperAuthenticationError:
            pass
        except ElekeeperApiError as err:
            if not _is_login_required_error(err):
                message = f"Error communicating with Elekeeper: {err}"
                raise UpdateFailed(message) from err
        except ElekeeperInvalidResponseError as err:
            _LOGGER.debug("Elekeeper returned an invalid response; retrying once: %s", err)
        except httpx.HTTPStatusError as err:
            if err.response.status_code not in _AUTH_STATUS_CODES:
                message = f"Error communicating with Elekeeper: {err}"
                raise UpdateFailed(message) from err
        except httpx.HTTPError as err:
            raise UpdateFailed(f"Error communicating with Elekeeper: {err}") from err

        await self._async_authenticate()
        try:
            return await self._async_fetch_data()
        except (
            ElekeeperApiError,
            ElekeeperInvalidResponseError,
            httpx.HTTPError,
        ) as err:
            # The login was just accepted, so the credentials are valid and the
            # next poll may try again.
            raise UpdateFailed(f"Error communicating with Elekeeper: {err}") from err

    async def _async_fetch_data(self) -> list[SmartPlugInfo]:
        if self._client is None:
            raise RuntimeError("Elekeeper client was not initialized")
        plant_uid = self.config_entry.data[CONF_PLANT_UID]
        return await self._async_fetch_smart_plugs(
            plant_uid,
            org_code=self._org_code,
        )

    async def async_set_smart_plug_state(self, serial: str, is_on: bool) -> None:
        if self._client is None:
            raise HomeAssistantError("Elekeeper client was not initialized")

        try:
            try:
                await self._async_send_switch_command(serial, is_on)
            except ElekeeperAuthenticationError:
                await self._async_authenticate()
                await self._async_send_switch_command(serial, is_on)
        except ConfigEntryAuthFailed as err:
            self.config_entry.async_start_reauth(self.hass)
            raise HomeAssistantError(
                f"Unable to change Smart Plug {serial} state: {err}"
            ) from err
        except (
            UpdateFailed,
            ElekeeperApiError,
            ElekeeperInvalidResponseError,
            httpx.HTTPError,
        ) as err:
            raise HomeAssistantError(
                f"Unable to change Smart Plug {serial} state: {err}"
            ) from err

        self._pending_switch_states[serial] = (
            is_on,
            monotonic() + _PENDING_SWITCH_STATE_SECONDS,
        )
        self.async_set_updated_data(
            [
                replace(plug, is_on=is_on) if plug.serial == serial else plug
                for plug in self.data
            ]
        )
        await self.async_request_refresh()

    async def _async_send_switch_command(self, serial: str, is_on: bool) -> None:
        await async_post_v2(
            self._client,
            _SMART_PLUG_SWITCH_PATH,
            {"deviceSn": serial, "onOff": 1 if is_on else 0},
            org_code=self._org_code,
        )

    async def _async_fetch_smart_plugs(
        self, plant_uid: str, *, org_code: str | None
    ) -> list[SmartPlugInfo]:
        if self._client is None:
            raise RuntimeError("Elekeeper client was not initialized")
        try:
            response = await async_post_v2(
                self._client,
                _SMART_DEVICE_LIST_PATH,
                {"plantUid": plant_uid},
                org_code=org_code,
            )
        except (
            ElekeeperApiError,
            ElekeeperInvalidResponseError,
            httpx.HTTPError,
        ) as err:
            self.smart_plug_api_error = str(err)
            self.smart_plug_api_response_count = None
            if isinstance(
                err, (ElekeeperAuthenticationError, ElekeeperInvalidResponseError)
            ):
                # _async_update_data logs in again and retries once.
                raise
            raise UpdateFailed(
                f"Unable to refresh Elekeeper Smart Plug data: {err}"
            ) from err

        devices = response.get("smartDeviceList")
        if not isinstance(devices, list):
            self.smart_plug_api_error = "Response did not contain smartDeviceList"
            self.smart_plug_api_response_count = None
            raise UpdateFailed("Elekeeper returned no Smart Plug device list")

        self.smart_plug_api_error = None
        self.smart_plug_api_response_count = len(devices)

        smart_plugs: list[SmartPlugInfo] = []
        for device in devices:
            if not isinstance(device, dict):
                continue
            plug = SmartPlugInfo.from_dict(device)
            if plug is None:
                continue

            try:
                detail = await async_post_v2(
                    self._client,
                    _SMART_PLUG_DETAIL_PATH,
                    {"plantUid": plant_uid, "deviceSn": plug.serial},
                    org_code=org_code,
                )
            except (
                ElekeeperApiError,
                ElekeeperInvalidResponseError,
                httpx.HTTPError,
            ) as err:
                _LOGGER.debug(
                    "Unable to refresh Elekeeper Smart Plug detail for %s: %s",
                    plug.serial,
                    err,
                )
            else:
                if isinstance(detail, dict):
                    detail_fields = {
                        key: value
                        for key, value in detail.items()
                        if key in _DETAIL_TELEMETRY_FIELDS and value is not None
                    }
                    plug = SmartPlugInfo.from_dict({**device, **detail_fields}) or plug
            smart_plugs.append(self._apply_pending_switch_state(plug))

        return smart_plugs

    def _apply_pending_switch_state(self, plug: SmartPlugInfo) -> SmartPlugInfo:
        pending = self._pending_switch_states.get(plug.serial)
        if pending is None:
            return plug

        requested_state, expires_at = pending
        if plug.is_on == requested_state or monotonic() >= expires_at:
            self._pending_switch_states.pop(plug.serial, None)
            return plug
        return replace(plug, is_on=requested_state)

    async def async_close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
