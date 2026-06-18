import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import aiohttp


DISCOVERY_SOURCES = [
    {
        "name": "DefiLlama",
        "url": "https://api.defillama.com/airdrops",
        "kind": "list",
    },
    {
        "name": "Airdrops.io",
        "url": "https://api.airdrops.io/v1/opportunities",
        "kind": "list",
    },
    {
        "name": "Cointelegraph",
        "url": "https://api.cointelegraph.com/airdrops",
        "kind": "list",
    },
]

PRIORITY_BONUSES = {
    "HOT Protocol": 0.30,
    "Rhea Finance": 0.30,
    "Near AI": 0.30,
    "Sender Wallet": 0.25,
    "Ref Finance": 0.25,
    "Burrow": 0.25,
    "Meta Pool": 0.25,
    "Veax": 0.20,
    "Bitte Protocol": 0.20,
    "Near Intents": 0.20,
    "Magic Eden": 0.25,
    "Abstract": 0.20,
    "Treasure": 0.20,
    "Ronin": 0.15,
    "Monad": 0.25,
    "MegaETH": 0.25,
    "Initia": 0.20,
    "Movement": 0.20,
    "Succinct": 0.15,
}

FALLBACK_OPPORTUNITIES = [
    {
        "name": "HOT Protocol",
        "category": "NEAR Ecosystem",
        "description": "NEAR-aligned liquidity protocol with active rewards activity.",
        "status": "active",
        "requirements": ["Bridge assets", "Provide liquidity", "Complete quests"],
        "estimated_value": "$500-$2000",
        "deadline": "Ongoing",
        "url": "https://hotprotocol.com",
        "legitimacy_score": 0.92,
        "reward_potential": 0.90,
        "accessibility_score": 0.85,
        "source": "Curated",
        "updated_at": "2024-01-01T00:00:00Z",
    },
    {
        "name": "Ref Finance",
        "category": "NEAR Ecosystem",
        "description": "NEAR DEX with ongoing liquidity and governance incentives.",
        "status": "active",
        "requirements": ["Trade on platform", "Provide liquidity", "Stake tokens"],
        "estimated_value": "$300-$1500",
        "deadline": "Ongoing",
        "url": "https://ref.finance",
        "legitimacy_score": 0.95,
        "reward_potential": 0.84,
        "accessibility_score": 0.90,
        "source": "Curated",
        "updated_at": "2024-01-01T00:00:00Z",
    },
    {
        "name": "Near AI",
        "category": "NEAR Ecosystem",
        "description": "NEAR ecosystem AI infrastructure with contributor incentives.",
        "status": "active",
        "requirements": ["Build on NEAR AI", "Contribute", "Join hackathons"],
        "estimated_value": "$500-$3000",
        "deadline": "Ongoing",
        "url": "https://near.ai",
        "legitimacy_score": 0.86,
        "reward_potential": 0.88,
        "accessibility_score": 0.70,
        "source": "Curated",
        "updated_at": "2024-01-01T00:00:00Z",
    },
]


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _parse_dt(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return None


def normalize_name(value: str) -> str:
    return "".join(ch.lower() for ch in value if ch.isalnum())


def is_recent(updated_at: Optional[str], days: int) -> bool:
    parsed = _parse_dt(updated_at)
    if not parsed:
        return False
    return _utcnow() - parsed <= timedelta(days=days)


def detect_new_campaign(item: Dict[str, Any]) -> bool:
    announcement = item.get("announcement_date") or item.get("created_at")
    social = item.get("first_social_mention_at")
    repo = item.get("repo_updated_at")
    return any(
        [
            is_recent(announcement, 30),
            is_recent(social, 14),
            is_recent(repo, 60),
            not item.get("prior_distribution_recorded", False),
        ]
    )


def is_active_campaign(item: Dict[str, Any]) -> bool:
    deadline = _parse_dt(item.get("deadline"))
    page_ok = item.get("page_accessible", True)
    status = str(item.get("status", "")).lower()
    return page_ok and status in {"active", "ongoing", "testnet"} and (
        deadline is None or deadline >= _utcnow()
    )


def validate_legitimacy(item: Dict[str, Any]) -> float:
    score = 0.5
    if item.get("team_public", False):
        score += 0.15
    if item.get("github_activity", False):
        score += 0.10
    if item.get("audited", False):
        score += 0.10
    if item.get("contract_verified", False):
        score += 0.10
    if item.get("social_activity", False):
        score += 0.10

    if item.get("requires_upfront_payment", False):
        score -= 0.50
    if item.get("anonymous_team", False):
        score -= 0.20
    if item.get("private_key_request", False):
        score -= 1.0

    return max(0.0, min(1.0, round(score, 2)))


def deduplicate_opportunities(opportunities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    best: Dict[str, Dict[str, Any]] = {}
    for item in opportunities:
        key = "|".join(
            [
                normalize_name(item.get("name", "")),
                normalize_name(item.get("category", "")),
                normalize_name(item.get("url", "")),
            ]
        )
        current = best.get(key)
        if not current or item.get("legitimacy_score", 0) > current.get("legitimacy_score", 0):
            best[key] = item
    return list(best.values())


def score_opportunity(item: Dict[str, Any]) -> float:
    legitimacy = float(item.get("legitimacy_score", 0.5))
    reward = float(item.get("reward_potential", 0.5))
    accessibility = float(item.get("accessibility_score", 0.5))
    bonus = PRIORITY_BONUSES.get(item.get("name", ""), 0.0)
    return round((legitimacy * reward * accessibility) + bonus, 3)


def format_report(items: List[Dict[str, Any]], category: Optional[str]) -> str:
    heading = f"## Top {category or 'Airdrop'} Opportunities"
    lines = [heading, ""]
    for idx, item in enumerate(items, 1):
        lines.extend(
            [
                f"### {idx}. {item['name']}",
                f"- **Category**: {item.get('category', 'Unknown')}",
                f"- **Description**: {item.get('description', '')}",
                f"- **Required Tasks**: {', '.join(item.get('requirements', [])[:3])}",
                f"- **Difficulty**: {item.get('difficulty', 'Medium')}",
                f"- **Potential Reward**: {item.get('estimated_value', 'Unknown')}",
                f"- **Source**: {item.get('source', 'Unknown')}",
                f"- **Final Score**: {item.get('final_score', 0):.3f}",
                "",
            ]
        )
    return "\n".join(lines).strip()


async def fetch_source(session: aiohttp.ClientSession, source: Dict[str, Any]) -> List[Dict[str, Any]]:
    try:
        async with session.get(source["url"], timeout=aiohttp.ClientTimeout(total=10)) as response:
            if response.status != 200:
                return []
            data = await response.json(content_type=None)
    except Exception:
        return []

    items: List[Dict[str, Any]] = []
    raw = data.get("opportunities") or data.get("airdrops") or data.get("campaigns") or []
    if isinstance(raw, dict):
        raw = list(raw.values())
    if not isinstance(raw, list):
        return []

    for entry in raw:
        if not isinstance(entry, dict):
            continue
        items.append(
            {
                "name": entry.get("name") or entry.get("title") or "Unknown",
                "category": entry.get("category") or "General",
                "description": entry.get("description") or entry.get("excerpt") or "",
                "requirements": entry.get("requirements") or entry.get("steps") or [],
                "status": entry.get("status", "active"),
                "deadline": entry.get("deadline") or entry.get("end_date") or entry.get("expires_at"),
                "url": entry.get("url") or entry.get("link") or "",
                "announcement_date": entry.get("announcement_date") or entry.get("created_at"),
                "first_social_mention_at": entry.get("first_social_mention_at"),
                "repo_updated_at": entry.get("repo_updated_at"),
                "prior_distribution_recorded": entry.get("prior_distribution_recorded", False),
                "page_accessible": entry.get("page_accessible", True),
                "team_public": entry.get("team_public", False),
                "github_activity": entry.get("github_activity", False),
                "audited": entry.get("audited", False),
                "contract_verified": entry.get("contract_verified", False),
                "social_activity": entry.get("social_activity", False),
                "requires_upfront_payment": entry.get("requires_upfront_payment", False),
                "anonymous_team": entry.get("anonymous_team", False),
                "private_key_request": entry.get("private_key_request", False),
                "accessibility_score": float(entry.get("accessibility_score", 0.7)),
                "reward_potential": float(entry.get("reward_potential", 0.5)),
                "source": source["name"],
                "difficulty": entry.get("difficulty", "Medium"),
                "estimated_value": entry.get("estimated_value", "Unknown"),
                "updated_at": entry.get("updated_at"),
            }
        )
    return items


async def weekly_airdrop_scout(category: Optional[str] = None, fresh: bool = False) -> Dict[str, Any]:
    async with aiohttp.ClientSession() as session:
        discovered: List[Dict[str, Any]] = []
        for source in DISCOVERY_SOURCES:
            discovered.extend(await fetch_source(session, source))

    if not discovered:
        discovered = FALLBACK_OPPORTUNITIES.copy()

    if category:
        query = category.lower()
        if "near" in query:
            discovered = [item for item in discovered if item.get("category") == "NEAR Ecosystem"]
        else:
            discovered = [item for item in discovered if query in item.get("category", "").lower()]

    enriched: List[Dict[str, Any]] = []
    for item in discovered:
        item = dict(item)
        if fresh and not detect_new_campaign(item):
            continue
        if not is_active_campaign(item):
            continue
        item["legitimacy_score"] = validate_legitimacy(item)
        if item["legitimacy_score"] < 0.5:
            continue
        item["final_score"] = score_opportunity(item)
        if item.get("name") in PRIORITY_BONUSES:
            item["priority_bonus"] = f"+{PRIORITY_BONUSES[item['name']]:.2f} NEAR Ecosystem Bonus"
        enriched.append(item)

    enriched = deduplicate_opportunities(enriched)
    enriched.sort(key=lambda x: (x.get("final_score", 0), x.get("legitimacy_score", 0)), reverse=True)
    top = enriched[:15]

    return {
        "total_opportunities": len(enriched),
        "category_filter": category,
        "timestamp": _utcnow().isoformat(),
        "opportunities": top,
        "metadata": {
            "scoring_factors": ["legitimacy", "reward_potential", "accessibility", "ecosystem_priority_bonus"],
            "near_ecosystem_projects": len([x for x in top if x.get("category") == "NEAR Ecosystem"]),
            "priority_bonus_applied": len([x for x in top if x.get("name") in PRIORITY_BONUSES]),
            "fallback_used": discovered == FALLBACK_OPPORTUNITIES,
        },
        "report": format_report(top, category),
    }


main = weekly_airdrop_scout

