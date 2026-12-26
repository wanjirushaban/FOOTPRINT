import httpx

from app.modules.base import BaseModule, ModuleResult

IP_API_URL = "http://ip-api.com/json/{}"


class IpGeolocationModule(BaseModule):
    name = "ip_geolocation"
    applicable_types = ("ip",)

    async def run(self, identifier_value: str, identifier_type: str) -> ModuleResult:
        if not self.is_applicable(identifier_type):
            return ModuleResult(self.name, "error", normalised_data={"reason": "not applicable to this identifier type"})

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    IP_API_URL.format(identifier_value),
                    params={"fields": "status,message,country,regionName,city,isp,org,as,lat,lon,query"},
                )

            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "fail":
                    return ModuleResult(
                        self.name, "error",
                        normalised_data={"reason": data.get("message", "lookup failed")},
                    )

                normalised = {
                    "ip": data.get("query"),
                    "country": data.get("country"),
                    "region": data.get("regionName"),
                    "city": data.get("city"),
                    "isp": data.get("isp"),
                    "organization": data.get("org"),
                    "asn": data.get("as"),
                    "latitude": data.get("lat"),
                    "longitude": data.get("lon"),
                }
                return ModuleResult(self.name, "success", raw_data=data, normalised_data=normalised)

            return ModuleResult(
                self.name, "error",
                normalised_data={"reason": f"IP geolocation returned status {resp.status_code}"},
            )

        except httpx.TimeoutException:
            return ModuleResult(self.name, "timeout", normalised_data={"reason": "request timed out"})
        except Exception as exc:  # noqa: BLE001
            return ModuleResult(self.name, "error", normalised_data={"reason": str(exc)})
