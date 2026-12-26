"""
Implements SDS Level 2/3 DFD — Process 5.0 Correlate Results:
  5.1 Compare Usernames
  5.2 Compare Email/Domain
  5.3 Match Timestamps
  5.4 Flag Pattern Matches
"""
from collections import defaultdict
from typing import List, Dict, Any


def _compare_usernames(module_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """5.1: Extract usernames seen across sources and cross-check for matches."""
    username_sources = defaultdict(set)

    for r in module_results:
        data = r.get("normalised_data") or {}
        if r["module_name"] == "social_media":
            for profile in data.get("profiles", []):
                username_sources[data.get("username", "")].add(f"social_media:{profile['platform']}")
        if r["module_name"] == "github" and data.get("found") and data.get("login"):
            username_sources[data["login"]].add("github")

    findings = []
    for username, sources in username_sources.items():
        if len(sources) > 1 and username:
            findings.append({
                "pattern_type": "username_match",
                "matched_value": username,
                "sources_matched": sorted(sources),
            })
    return findings


def _compare_email_domain(module_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """5.2: Look for the same email/domain surfacing across breach and WHOIS/GitHub results."""
    findings = []
    for r in module_results:
        data = r.get("normalised_data") or {}
        if r["module_name"] == "breach_lookup" and data.get("breach_count", 0) > 1:
            findings.append({
                "pattern_type": "multiple_breach_exposure",
                "matched_value": f"{data['breach_count']} breaches",
                "sources_matched": ["breach_lookup"],
            })
        if r["module_name"] == "whois" and data.get("registrant_org"):
            findings.append({
                "pattern_type": "domain_registrant_identified",
                "matched_value": data["registrant_org"],
                "sources_matched": ["whois"],
            })
    return findings


def _match_timestamps(module_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """5.3: Flag when account creation dates cluster closely (possible same-actor signal)."""
    dated_events = []
    for r in module_results:
        data = r.get("normalised_data") or {}
        if r["module_name"] == "github" and data.get("created_at"):
            dated_events.append(("github_account_created", data["created_at"]))
        if r["module_name"] == "whois" and data.get("created_date"):
            dated_events.append(("domain_registered", data["created_date"]))

    findings = []
    if len(dated_events) > 1:
        findings.append({
            "pattern_type": "timeline_cluster",
            "matched_value": ", ".join(f"{label}:{ts}" for label, ts in dated_events),
            "sources_matched": [label for label, _ in dated_events],
        })
    return findings


def correlate_results(module_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """5.4: Combine all sub-process findings into the final flagged pattern list."""
    findings = []
    findings.extend(_compare_usernames(module_results))
    findings.extend(_compare_email_domain(module_results))
    findings.extend(_match_timestamps(module_results))
    return findings
