"""Fixtures for the Clive integration tests."""

import pytest

from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.clive.const import CONF_TOKEN, CONF_URL, DOMAIN

URL = "http://clive.test:8080"
TOKEN = "clv_" + "a" * 64


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Let tests load custom_components/clive."""
    return


@pytest.fixture
async def base(hass: HomeAssistant) -> None:
    """The components the integration depends on."""
    assert await async_setup_component(hass, "homeassistant", {})
    assert await async_setup_component(hass, "conversation", {})


@pytest.fixture
async def entry(hass: HomeAssistant, base, aioclient_mock) -> MockConfigEntry:
    """A set-up Clive entry (HTTP mocked before its session exists)."""
    entry = MockConfigEntry(
        domain=DOMAIN, title="Clive", data={CONF_URL: URL, CONF_TOKEN: TOKEN}, unique_id=URL
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry
