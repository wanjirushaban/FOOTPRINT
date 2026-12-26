import httpx

from app.core.config import settings
from app.modules.base import BaseModule, ModuleResult

HIBP_URL = "https://haveibeenpwned.com/api/v3/breachedaccount/{}"


class BreachLookupModule(BaseModule):
    name = "breach_lookup"
    applicable_types = ("email",)

    async def run(self, identifier_value: str, identifier_type: str) -> ModuleResult:
        if not self.is_applicable(identifier_type):
            return ModuleResult(self.name, "error", normalised_data={"reason": "not applicable to this identifier type"})

        headers = {"hibp-api-key": settings.hibp_api_key, "user-agent": "Footprint-OSINT-Tool"}
        params = {"truncateResponse": "false"}

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    HIBP_URL.format(identifier_value), headers=headers, params=params
                )

            if resp.status_code == 200:
                data = resp.json()
                normalised = {
                    "breach_count": len(data),
                    "breaches": [
                        {
                            "name": b.get("Name"),
                            "domain": b.get("Domain"),
                            "breach_date": b.get("BreachDate"),
                            "data_classes": b.get("DataClasses", []),
                        }
                        for b in data
                    ],
                }
                return ModuleResult(self.name, "success", raw_data=data, normalised_data=normalised)

            if resp.status_code == 404:
                normalised = {"breach_count": 0, "breaches": []}
                return ModuleResult(self.name, "success", raw_data=[], normalised_data=normalised)

            if resp.status_code == 401:
                return ModuleResult(
                    self.name, "error",
                    normalised_data={"reason": "HIBP API key missing or invalid"},
                )

            return ModuleResult(
                self.name, "error",
                normalised_data={"reason": f"HIBP returned status {resp.status_code}"},
            )

        except httpx.TimeoutException:
            return ModuleResult(self.name, "timeout", normalised_data={"reason": "request timed out"})
        except Exception as exc:  # noqa: BLE001
            return ModuleResult(self.name, "error", normalised_data={"reason": str(exc)})
