# Universal Game Launcher (UGL)

Ein modularer Windows-Game-Launcher in Python. Diese erste Version ist ein lauffähiger MVP mit:
- gemeinsamer Spielebibliothek
- Erkennung installierter Steam- und Epic-Spiele
- Erkennung einiger bekannter Launcher-Installationen
- manuelles Hinzufügen eigener EXE-Spiele
- individuellen Startparametern
- Plugin-/Adapter-Grundstruktur
- JSON-Konfiguration ohne zusätzliche Python-Pakete

## Start

Voraussetzung: Python 3.10+ unter Windows.

```powershell
py main.py
```

Tkinter ist bei der normalen Windows-Python-Installation üblicherweise enthalten.

## Aktueller Umfang und Grenzen

- Steam-Spiele werden über `steam://rungameid/<appid>` gestartet. Steam kann dadurch selbst starten.
- Epic-Spiele werden erkannt. Der direkte Start über die EXE funktioniert nicht bei jedem Spiel; DRM-/Launcher-abhängige Titel müssen über Epic gestartet werden.
- GOG, EA, Ubisoft, Xbox und weitere Launcher werden aktuell als installierte Launcher erkannt, ihre Spielebibliotheken sind noch nicht vollständig integriert.
- Die Einstellung „möglichst im Hintergrund halten“ ist zunächst eine Ziel-/Präferenz-Einstellung. Ein Launcher kann nur dann zuverlässig verborgen bleiben, wenn er selbst einen unterstützten Silent-/Tray-Modus anbietet. UGL beendet oder manipuliert keine fremden Prozesse.

## Projektstruktur

- `core/`: Bibliothek, Konfiguration und Prozessstart
- `launchers/`: Launcher-Adapter
- `plugins/`: Platz für zusätzliche Integrationen
- `ui/`: Oberfläche
- `config/`: lokale JSON-Daten

## Nächste Ausbaustufen

1. Adapter-API und Plugin-Ladevorgang festlegen
2. GOG, EA, Ubisoft, Battle.net und Xbox-Integration
3. Spielprofile mit getrennten Argumenten, Umgebungsvariablen und Laufzeitoptionen
4. Prozessmonitor und Laufzeitstatistiken
5. Cover-/Metadaten-Ansicht und Bibliotheksfilter
6. sichere, launcher-spezifische Hintergrundsteuerung

## Lizenz

Dieses Projekt steht unter der MIT-Lizenz. Siehe [LICENSE](LICENSE).
