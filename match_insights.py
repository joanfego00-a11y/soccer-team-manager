"""Generador de estadísticas y highlights de partidos."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional


HIGHLIGHT_TYPES = {
    "goal",
    "penalty_goal",
    "own_goal",
    "red_card",
    "penalty_saved",
    "var",
    "injury",
    "assist",
}


@dataclass(frozen=True)
class MatchEvent:
    minute: int
    team: str
    type: str
    player: Optional[str] = None
    detail: Optional[str] = None
    highlight: bool = False
    value: Optional[float] = None

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "MatchEvent":
        return cls(
            minute=int(payload.get("minute", 0)),
            team=str(payload.get("team", "")),
            type=str(payload.get("type", "")),
            player=payload.get("player"),
            detail=payload.get("detail"),
            highlight=bool(payload.get("highlight", False)),
            value=payload.get("value"),
        )


def _empty_stats() -> Dict[str, Any]:
    return {
        "goals": 0,
        "shots": 0,
        "shots_on_target": 0,
        "fouls": 0,
        "corners": 0,
        "yellow_cards": 0,
        "red_cards": 0,
        "offsides": 0,
        "saves": 0,
        "possession": None,
    }


def compute_match_stats(
    events: Iterable[MatchEvent],
    home_team: str,
    away_team: str,
) -> Dict[str, Dict[str, Any]]:
    stats = {
        home_team: _empty_stats(),
        away_team: _empty_stats(),
    }
    possession_values = {home_team: [], away_team: []}

    for event in events:
        if event.team not in stats:
            continue

        team_stats = stats[event.team]
        if event.type in {"goal", "penalty_goal", "own_goal"}:
            team_stats["goals"] += 1
        if event.type == "shot":
            team_stats["shots"] += 1
        if event.type == "shot_on_target":
            team_stats["shots_on_target"] += 1
        if event.type == "foul":
            team_stats["fouls"] += 1
        if event.type == "corner":
            team_stats["corners"] += 1
        if event.type == "yellow_card":
            team_stats["yellow_cards"] += 1
        if event.type == "red_card":
            team_stats["red_cards"] += 1
        if event.type == "offside":
            team_stats["offsides"] += 1
        if event.type == "save":
            team_stats["saves"] += 1
        if event.type == "possession" and event.value is not None:
            possession_values[event.team].append(float(event.value))

    for team, values in possession_values.items():
        if values:
            stats[team]["possession"] = round(sum(values) / len(values), 1)

    return stats


def build_highlights(events: Iterable[MatchEvent]) -> List[str]:
    highlights = []
    for event in sorted(events, key=lambda item: item.minute):
        if event.highlight or event.type in HIGHLIGHT_TYPES:
            description = event.type.replace("_", " ")
            player = f" - {event.player}" if event.player else ""
            detail = f" ({event.detail})" if event.detail else ""
            highlights.append(f"{event.minute}' {event.team}{player}: {description}{detail}")
    return highlights


def format_report(
    home_team: str,
    away_team: str,
    stats: Dict[str, Dict[str, Any]],
    highlights: List[str],
) -> str:
    lines = [
        f"Reporte del partido: {home_team} vs {away_team}",
        "",
        "Estadísticas:",
    ]

    for team in (home_team, away_team):
        team_stats = stats[team]
        possession = (
            f"{team_stats['possession']}%" if team_stats["possession"] is not None else "N/D"
        )
        lines.extend(
            [
                f"- {team}",
                f"  * Goles: {team_stats['goals']}",
                f"  * Tiros: {team_stats['shots']}",
                f"  * Tiros a puerta: {team_stats['shots_on_target']}",
                f"  * Faltas: {team_stats['fouls']}",
                f"  * Corners: {team_stats['corners']}",
                f"  * Amarillas: {team_stats['yellow_cards']}",
                f"  * Rojas: {team_stats['red_cards']}",
                f"  * Offsides: {team_stats['offsides']}",
                f"  * Atajadas: {team_stats['saves']}",
                f"  * Posesión: {possession}",
            ]
        )

    lines.append("")
    lines.append("Highlights:")
    if highlights:
        lines.extend([f"- {item}" for item in highlights])
    else:
        lines.append("- No se registraron highlights destacados.")

    return "\n".join(lines)


def generate_match_report(payload: Dict[str, Any]) -> str:
    home_team = payload.get("home_team", "Local")
    away_team = payload.get("away_team", "Visitante")
    events = [MatchEvent.from_dict(item) for item in payload.get("events", [])]
    stats = compute_match_stats(events, home_team, away_team)
    highlights = build_highlights(events)
    return format_report(home_team, away_team, stats, highlights)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Genera estadísticas y highlights a partir de un JSON del partido."
    )
    parser.add_argument("input", help="Ruta al archivo JSON con datos del partido.")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as handle:
        payload = json.load(handle)

    report = generate_match_report(payload)
    print(report)


if __name__ == "__main__":
    main()
