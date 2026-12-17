"""One Pixoo Studio controller per Home Assistant instance."""
import voluptuous as vol
from homeassistant import config_entries
from . import DOMAIN


class PixooFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is None:
            return self.async_show_form(step_id="user", data_schema=vol.Schema({}))
        return self.async_create_entry(title="Pixoo Studio", data={})

    async def async_step_import(self, user_input):
        return await self.async_step_user({})
