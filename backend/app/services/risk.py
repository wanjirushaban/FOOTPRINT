from typing import List, Dict, Any


def calculate_risk(module_results: List[Dict[str, Any]], correlations: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    FR-15 / FR-16: simple weighted risk score (0-100) grouped into categories:
    identity_exposure and network_behaviour.
    """
    identity_score = 0
    network_score = 0
    key_findings = []

    for r in module_results:
        data = r.get("normalised_data") or {}
        name = r["module_name"]

        if name == "breach_lookup":
            count = data.get("breach_count", 0)
            contribution = min(count * 10, 40)
            identity_score += contribution
            if count > 0:
                key_findings.append({
                    "category": "identity_exposure",
                    "finding": f"Found in {count} known data breach(es)",
                    "severity": "high" if count >= 3 else "medium",
                })

        if name == "social_media":
            found = data.get("platforms_found", 0)
            contribution = min(found * 5, 20)
            identity_score += contribution
            if found > 0:
                key_findings.append({
                    "category": "identity_exposure",
                    "finding": f"Active profile found on {found} platform(s)",
                    "severity": "medium" if found >= 2 else "low",
                })

        if name == "ip_geolocation" and data.get("ip"):
            network_score += 10
            key_findings.append({
                "category": "network_behaviour",
                "finding": f"IP geolocated to {data.get('city', 'unknown')}, {data.get('country', 'unknown')}",
                "severity": "low",
            })

        if name == "github" and data.get("found"):
            network_score += 5
            key_findings.append({
                "category": "network_behaviour",
                "finding": "Public developer activity linked to identifier",
                "severity": "low",
            })

    correlation_bonus = min(len(correlations) * 10, 20)

    total = identity_score + network_score + correlation_bonus
    total = max(0, min(total, 100))

    if correlations:
        key_findings.append({
            "category": "identity_exposure",
            "finding": f"{len(correlations)} cross-source pattern match(es) identified",
            "severity": "high" if len(correlations) >= 2 else "medium",
        })

    return {
        "risk_score": total,
        "key_findings": {
            "identity_exposure_score": min(identity_score, 100),
            "network_behaviour_score": min(network_score, 100),
            "findings": key_findings,
        },
    }
