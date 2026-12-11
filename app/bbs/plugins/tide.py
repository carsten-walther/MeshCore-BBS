"""Tide predictions from api-maree.fr."""

import logging
import os
import time
import unicodedata
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import aiohttp

from bbs.messages import Messages
from bbs.plugin import CommandPlugin

_LOGGER = logging.getLogger(__name__)
_TIMEOUT = aiohttp.ClientTimeout(total=12)
_BASE_URL = "https://api-maree.fr"
_TIMEZONE = ZoneInfo("Europe/Paris")
_SITES_CACHE_TTL = 86400.0
_WEEKDAYS_FR = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")


class TideError(Exception):
    """The tide API could not provide usable data."""


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in value if not unicodedata.combining(char)).strip()


def _parse_date(value: str) -> date:
    """Accept today, tomorrow, YYYY-MM-DD or DD/MM/YYYY."""
    today = datetime.now(_TIMEZONE).date()
    normalized = _normalize(value)
    if not normalized or normalized in {"aujourd'hui", "aujourdhui", "today"}:
        return today
    if normalized in {"demain", "tomorrow"}:
        return today + timedelta(days=1)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise TideError("Date invalide. Utilisez demain, JJ/MM/AAAA ou AAAA-MM-JJ.")


def _resolve_site(sites: list[dict[str, Any]], location: str) -> dict[str, Any]:
    query = _normalize(location)
    if not query:
        raise TideError("Indiquez un port. Exemple : !tide Le Havre")
    matches = [
        site for site in sites
        if query in {_normalize(str(site.get("site_name", ""))), _normalize(str(site.get("site_id", "")))}
    ]
    if not matches:
        matches = [
            site for site in sites
            if query in _normalize(str(site.get("site_name", "")))
        ]
    if len(matches) != 1:
        available = ", ".join(str(site.get("site_name", "")) for site in sites)
        if matches:
            raise TideError(f"Port ambigu : {location}. Précisez le nom. Ports : {available}")
        raise TideError(f"Port inconnu : {location}. Ports disponibles : {available}")
    return matches[0]


def _format_extrema(site_name: str, day: date, extrema: list[dict[str, Any]]) -> list[str]:
    if not extrema:
        raise TideError("Aucune marée prévue pour cette date.")
    lines = [f"Marées - {site_name}", f"{_WEEKDAYS_FR[day.weekday()]} {day:%d/%m/%Y}"]
    for item in extrema:
        kind = str(item.get("type", "")).upper()
        if kind not in {"PM", "BM"}:
            continue
        try:
            height = float(item["height"])
            clock = str(item["time"])
        except (KeyError, TypeError, ValueError) as exc:
            raise TideError("Réponse de marée incomplète.") from exc
        line = f"{kind} {clock} - {height:.2f} m"
        if kind == "PM" and item.get("coef") is not None:
            line += f" - coef {item['coef']}"
        lines.append(line)
    if len(lines) == 2:
        raise TideError("Aucune pleine ou basse mer exploitable dans la réponse.")
    lines.append("Source : api-maree.fr")
    return lines


def _extract_sites(payload: Any) -> list[dict[str, Any]]:
    """Accept both the legacy list response and the current {sites: [...]} response."""
    sites = payload.get("sites") if isinstance(payload, dict) else payload
    if not isinstance(sites, list) or not sites:
        raise TideError("La liste des ports est indisponible.")
    return sites


class ApiMareeProvider:
    """Free French tide API; API key is read from TIDE_API_KEY."""

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key
        self._sites: list[dict[str, Any]] | None = None
        self._sites_cached_at = 0.0

    async def _get_json(
        self, session: aiohttp.ClientSession, endpoint: str, params: dict[str, str] | None = None
    ) -> Any:
        async with session.get(
            f"{_BASE_URL}{endpoint}",
            params=params,
            headers={"Authorization": f"Bearer {self._api_key}"},
        ) as response:
            response.raise_for_status()
            return await response.json()

    async def _get_sites(self, session: aiohttp.ClientSession) -> list[dict[str, Any]]:
        if self._sites is not None and time.monotonic() - self._sites_cached_at < _SITES_CACHE_TTL:
            return self._sites
        payload = await self._get_json(session, "/sites")
        sites = _extract_sites(payload)
        self._sites = sites
        self._sites_cached_at = time.monotonic()
        return sites

    async def fetch(self, location: str, day: date) -> list[str]:
        if not self._api_key:
            raise TideError("Service marées indisponible : clé API non configurée.")
        try:
            async with aiohttp.ClientSession(timeout=_TIMEOUT) as session:
                sites = await self._get_sites(session)
                site = _resolve_site(sites, location)
                day_text = day.isoformat()
                payload = await self._get_json(
                    session,
                    "/tide-extrema",
                    {"site": str(site["site_id"]), "from": day_text, "to": day_text, "tz": "Europe/Paris"},
                )
        except (aiohttp.ClientError, TimeoutError) as exc:
            _LOGGER.warning("api-maree.fr request failed: %s", exc)
            raise TideError("Service marées momentanément indisponible.") from exc
        except (KeyError, TypeError, ValueError) as exc:
            raise TideError("Réponse invalide du service de marées.") from exc

        data = payload.get("data") if isinstance(payload, dict) else None
        if not isinstance(data, list) or not data:
            raise TideError("Aucune donnée de marée pour ce port et cette date.")
        extrema = data[0].get("extrema", [])
        return _format_extrema(str(payload.get("site") or site["site_name"]), day, extrema)


def plugin(provider: ApiMareeProvider, messages: Messages | None = None) -> CommandPlugin:
    t = (messages or Messages()).t

    async def handle(pubkey: str, name: str, arg: str) -> list[str]:
        parts = arg.strip().rsplit(maxsplit=1)
        location = arg.strip()
        day = datetime.now(_TIMEZONE).date()
        if len(parts) == 2:
            try:
                day = _parse_date(parts[1])
                location = parts[0]
            except TideError:
                pass
        try:
            return await provider.fetch(location, day)
        except TideError as exc:
            return [t(str(exc))]

    return CommandPlugin("tide", "!tide <port> [date] — horaires et hauteurs des marées", handle)


TRANSLATIONS: dict[str, dict[str, str]] = {
    "de": {
        "!tide <port> [date] — horaires et hauteurs des marées":
            "!tide <Hafen> [Datum] — Gezeitenzeiten und -höhen",
    }
}


def create(options: dict, messages: Messages) -> CommandPlugin:
    """Auto-loader entry point."""
    return plugin(ApiMareeProvider(os.environ.get("TIDE_API_KEY", "").strip()), messages)
