import httpx

from app.core.config import settings
from app.modules.base import BaseModule, ModuleResult

GITHUB_USER_URL = "https://api.github.com/users/{}"
GITHUB_EMAIL_SEARCH_URL = "https://api.github.com/search/users"


class GithubModule(BaseModule):
    name = "github"
    applicable_types = ("username", "email")

    def _headers(self):
        headers = {"accept": "application/vnd.github+json", "user-agent": "Footprint-OSINT-Tool"}
        if settings.github_token:
            headers["authorization"] = f"Bearer {settings.github_token}"
        return headers

    async def run(self, identifier_value: str, identifier_type: str) -> ModuleResult:
        if not self.is_applicable(identifier_type):
            return ModuleResult(self.name, "error", normalised_data={"reason": "not applicable to this identifier type"})

        try:
            async with httpx.AsyncClient(timeout=10.0, headers=self._headers()) as client:
                if identifier_type == "username":
                    resp = await client.get(GITHUB_USER_URL.format(identifier_value))
                    if resp.status_code == 404:
                        normalised = {"found": False}
                        return ModuleResult(self.name, "success", raw_data=None, normalised_data=normalised)
                    if resp.status_code == 200:
                        data = resp.json()
                        normalised = {
                            "found": True,
                            "login": data.get("login"),
                            "name": data.get("name"),
                            "company": data.get("company"),
                            "location": data.get("location"),
                            "public_repos": data.get("public_repos"),
                            "followers": data.get("followers"),
                            "created_at": data.get("created_at"),
                            "profile_url": data.get("html_url"),
                        }
                        return ModuleResult(self.name, "success", raw_data=data, normalised_data=normalised)

                else:  # email search
                    resp = await client.get(
                        GITHUB_EMAIL_SEARCH_URL, params={"q": f"{identifier_value} in:email"}
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        items = data.get("items", [])
                        normalised = {
                            "found": len(items) > 0,
                            "matches": [
                                {"login": i.get("login"), "profile_url": i.get("html_url")}
                                for i in items
                            ],
                        }
                        return ModuleResult(self.name, "success", raw_data=data, normalised_data=normalised)

                return ModuleResult(
                    self.name, "error",
                    normalised_data={"reason": f"GitHub API returned status {resp.status_code}"},
                )

        except httpx.TimeoutException:
            return ModuleResult(self.name, "timeout", normalised_data={"reason": "request timed out"})
        except Exception as exc:  # noqa: BLE001
            return ModuleResult(self.name, "error", normalised_data={"reason": str(exc)})
