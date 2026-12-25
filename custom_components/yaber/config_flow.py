from ipaddress import IPv4Address, IPv4Network
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig
from . import DOMAIN

SCRIPT = EntitySelector(EntitySelectorConfig(domain="script"))


class YaberFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input:
            try:
                ip = IPv4Address(user_input["host"])
                if not any(ip in IPv4Network(net) for net in
                           ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")):
                    raise ValueError
            except ValueError:
                errors["host"] = "invalid_host"
            else:
                await self.async_set_unique_id(str(ip))
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=f"Yaber {ip}", data=user_input)
        return self.async_show_form(step_id="user", errors=errors, data_schema=vol.Schema({
            vol.Required("host"): str, vol.Optional("start"): SCRIPT, vol.Optional("stop"): SCRIPT}))

    async def async_step_reconfigure(self, user_input=None):
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            return self.async_update_reload_and_abort(
                entry, data={"host": entry.data["host"], **user_input})
        schema = vol.Schema({vol.Optional("start"): SCRIPT, vol.Optional("stop"): SCRIPT})
        return self.async_show_form(step_id="reconfigure",
                                    data_schema=self.add_suggested_values_to_schema(schema, entry.data))
