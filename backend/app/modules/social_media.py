import asyncio

import httpx

from app.modules.base import BaseModule, ModuleResult

# A representative subset of platforms checked via profile-URL probing.
# This mirrors the approach used by Sherlock / WhatsMyName: for each platform,
# request the profile URL for the username and infer existence from the
# response status / redirect behaviour.
PLATFORMS = {
    "GitHub": "https://github.com/{}",
    "Twitter/X": "https://x.com/{}",
    "Instagram": "https://www.instagram.com/{}/",
    "Reddit": "https://www.reddit.com/user/{}/about.json",
    "TikTok": "https://www.tiktok.com/@{}",
}


class SocialMediaModule(BaseModule):
    name = "social_media"
    applicable_types = ("username",)

    async def _check_platform(self, client: httpx.AsyncClient, platform: str, url_template: str, username: str):
        url = url_template.format(username)
        try:
            resp = await client.get(url, timeout=8.0, follow_redirects=True)
            found = resp.status_code == 200
            return {"platform": platform, "url": url, "found": found, "status_code": resp.status_code}
        except Exception:  # noqa: BLE001
            return {"platform": platform, "url": url, "found": False, "status_code": None}

    async def run(self, identifier_value: str, identifier_type: str) -> ModuleResult:
        if not self.is_applicable(identifier_type):
            return ModuleResult(self.name, "error", normalised_data={"reason": "not applicable to this identifier type"})

        try:
            async with httpx.AsyncClient(headers={"user-agent": "Footprint-OSINT-Tool"}) as client:
                tasks = [
                    self._check_platform(client, platform, template, identifier_value)
                    for platform, template in PLATFORMS.items()
                ]
                results = await asyncio.gather(*tasks)

            found_platforms = [r for r in results if r["found"]]
            normalised = {
                "username": identifier_value,
                "platforms_checked": len(PLATFORMS),
                "platforms_found": len(found_platforms),
                "profiles": found_platforms,
            }
            return ModuleResult(self.name, "success", raw_data=results, normalised_data=normalised)

        except Exception as exc:  # noqa: BLE001
            return ModuleResult(self.name, "error", normalised_data={"reason": str(exc)})
