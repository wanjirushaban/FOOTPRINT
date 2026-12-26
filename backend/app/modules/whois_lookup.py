import httpx

from app.modules.base import BaseModule, ModuleResult

# Free WHOIS-JSON style endpoint. Swap for a licensed provider in production.
WHOIS_URL = "https://www.whoisjson.com/api/v1/whois"


class WhoisModule(BaseModule):
    name = "whois"
    applicable_types = ("domain",)

    async def run(self, identifier_value: str, identifier_type: str) -> ModuleResult:
        if not self.is_applicable(identifier_type):
            return ModuleResult(self.name, "error", normalised_data={"reason": "not applicable to this identifier type"})

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(WHOIS_URL, params={"domain": identifier_value})

            if resp.status_code == 200:
                data = resp.json()
                normalised = {
                    "domain": identifier_value,
                    "registrar": data.get("registrar"),
                    "created_date": data.get("created"),
                    "updated_date": data.get("updated"),
                    "expires_date": data.get("expires"),
                    "name_servers": data.get("nameServers", []),
                    "registrant_org": data.get("registrant", {}).get("organization")
                    if isinstance(data.get("registrant"), dict) else None,
                }
                return ModuleResult(self.name, "success", raw_data=data, normalised_data=normalised)

            return ModuleResult(
                self.name, "error",
                normalised_data={"reason": f"WHOIS lookup returned status {resp.status_code}"},
            )

        except httpx.TimeoutException:
            return ModuleResult(self.name, "timeout", normalised_data={"reason": "request timed out"})
        except Exception as exc:  # noqa: BLE001
            return ModuleResult(self.name, "error", normalised_data={"reason": str(exc)})
