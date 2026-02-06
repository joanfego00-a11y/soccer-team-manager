# Soccer Team Manager - IA de Estadísticas y Highlights

Este repositorio incluye un script que genera estadísticas e highlights a partir de eventos de un partido.

## Formato de entrada

Crea un archivo `partido.json` con esta estructura:

```json
{
  "home_team": "Equipo Local",
  "away_team": "Equipo Visitante",
  "events": [
    {"minute": 12, "team": "Equipo Local", "type": "goal", "player": "Ana", "detail": "remate de cabeza"},
    {"minute": 30, "team": "Equipo Visitante", "type": "shot_on_target", "player": "Luis"},
    {"minute": 58, "team": "Equipo Visitante", "type": "red_card", "player": "Diego", "detail": "doble amarilla"}
  ]
}
```

## Uso

```bash
python match_insights.py partido.json
```

El resultado incluye estadísticas por equipo y una lista de highlights.
