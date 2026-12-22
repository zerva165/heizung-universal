from homeassistant import config_entries

from . import DOMAIN


class Funk(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return self.async_create_entry(title=DOMAIN, data={})
