"""Tests for tide parsing and formatting — no network involved."""

from datetime import date

import pytest

from bbs.plugins.tide import (
    TideError,
    _extract_sites,
    _format_extrema,
    _parse_date,
    _resolve_site,
    plugin,
)

SITES = [
    {"site_id": "le-havre", "site_name": "Le Havre"},
    {"site_id": "le-havre-antifer", "site_name": "Le Havre-Antifer"},
    {"site_id": "fecamp", "site_name": "Fécamp"},
]



class TestSitesPayload:
    def test_wrapped_sites_response(self):
        assert _extract_sites({"sites": SITES}) == SITES

    def test_legacy_list_response(self):
        assert _extract_sites(SITES) == SITES

    def test_invalid_sites_response(self):
        with pytest.raises(TideError, match="liste des ports"):
            _extract_sites({"unexpected": []})


class TestSiteResolution:
    def test_exact_name_is_accent_insensitive(self):
        assert _resolve_site(SITES, "FECAMP")["site_id"] == "fecamp"

    def test_exact_site_id(self):
        assert _resolve_site(SITES, "le-havre")["site_name"] == "Le Havre"

    def test_partial_ambiguous_name_is_rejected(self):
        with pytest.raises(TideError, match="ambigu"):
            _resolve_site(SITES, "Le Hav")

    def test_unknown_port_lists_available_sites(self):
        with pytest.raises(TideError, match="Ports disponibles"):
            _resolve_site(SITES, "Brest")


class TestDateParsing:
    def test_iso_date(self):
        assert _parse_date("2026-12-11") == date(2026, 12, 11)

    def test_french_date(self):
        assert _parse_date("11/12/2026") == date(2026, 12, 11)

    def test_tomorrow(self):
        from datetime import datetime, timedelta
        from zoneinfo import ZoneInfo

        today = datetime.now(ZoneInfo("Europe/Paris")).date()
        assert _parse_date("demain") == today + timedelta(days=1)

    def test_invalid_date(self):
        with pytest.raises(TideError, match="Date invalide"):
            _parse_date("31/02/2026")


class TestFormatting:
    def test_compact_extrema_output(self):
        lines = _format_extrema(
            "Le Havre",
            date(2026, 12, 11),
            [
                {"type": "BM", "time": "06:28", "height": 2.261},
                {"type": "PM", "time": "11:48", "height": 7.691, "coef": 72},
                {"type": "BM", "time": "18:46", "height": 1.992},
            ],
        )
        assert lines == [
            "Marées - Le Havre",
            "vendredi 11/12/2026",
            "BM 06:28 - 2.26 m",
            "PM 11:48 - 7.69 m - coef 72",
            "BM 18:46 - 1.99 m",
            "Source : api-maree.fr",
        ]
        assert all(len(line.encode()) <= 150 for line in lines)

    def test_empty_extrema_raises(self):
        with pytest.raises(TideError, match="Aucune marée"):
            _format_extrema("Le Havre", date(2026, 12, 11), [])


class TestPlugin:
    async def test_missing_api_key_returns_clear_error(self):
        class _Provider:
            async def fetch(self, location, day):
                raise TideError("Service marées indisponible : clé API non configurée.")

        command = plugin(_Provider())
        result = await command.handler("aa", "Alice", "Le Havre")
        assert "clé API non configurée" in result[0]

    async def test_plugin_identity(self):
        class _Provider:
            async def fetch(self, location, day):
                return ["Marées - Le Havre"]

        command = plugin(_Provider())
        assert command.name == "tide"
        assert "!tide" in command.help
