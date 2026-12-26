from app.modules.breach_lookup import BreachLookupModule
from app.modules.social_media import SocialMediaModule
from app.modules.whois_lookup import WhoisModule
from app.modules.ip_geolocation import IpGeolocationModule
from app.modules.github_lookup import GithubModule

MODULE_REGISTRY = {
    "breach_lookup": BreachLookupModule(),
    "social_media": SocialMediaModule(),
    "whois": WhoisModule(),
    "ip_geolocation": IpGeolocationModule(),
    "github": GithubModule(),
}
