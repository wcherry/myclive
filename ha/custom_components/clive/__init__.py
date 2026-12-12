"""Clive: a self-hosted personal assistant as an Assist conversation agent.

Pair it with "Prefer handling commands locally" in the Assist pipeline: Home
Assistant keeps its fast local intents, and everything else goes to Clive.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import CliveClient
from .const import CONF_TOKEN, CONF_URL

PLATFORMS = [Platform.CONVERSATION]

type CliveConfigEntry = ConfigEntry[CliveClient]


async def async_setup_entry(hass: HomeAssistant, entry: CliveConfigEntry) -> bool:
    """Set up Clive from a config entry."""
    entry.runtime_data = CliveClient(
        async_get_clientsession(hass), entry.data[CONF_URL], entry.data[CONF_TOKEN]
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: CliveConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
