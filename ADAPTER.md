# Dungeonmaster-Classroom-Adapter

Optionales Python-Paket für den Classroom. Es enthält die fachliche Validierung der
Dungeonmaster-Status- und Kartenübersicht sowie deren HTML-Darstellung. HTTP, HTTPS-/SSRF-Prüfung,
Token-Speicherung und Marketplace-Routen bleiben im `classroom-core` beziehungsweise Frontend.

## Installation

```sh
python -m pip install dungeonmaster-classroom
```

Der Entry Point `dungeonmaster` aus der Gruppe `classroom.plugin_adapters` wird erst geladen,
wenn eine installierte Remote-Instanz mit dieser Kennung Status oder Übersicht abruft.
Ohne das Paket funktioniert der generische Marketplace weiter; die fachspezifische
Kartenübersicht ist dann nicht verfügbar.

Das Paket installiert bewusst keine der flachen Dienstmodule (`app.py`, `plugin.py`,
`kampagne.py` usw.). Der eigenständig betriebene Dienst bleibt im Repository-Stamm und in
seinem eigenen Docker-Image.

## Tests

```sh
python -m pytest tests
python3 test_kampagne.py
python3 test_plugin.py
python3 test_rueckblick.py
```

Die Adaptertests werden aus dem gebauten Wheel heraus ausgeführt. Die drei Skripttests prüfen
den Dienst direkt aus dem Repository-Stamm.
