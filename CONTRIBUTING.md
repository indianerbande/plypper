# Entwicklung und Veröffentlichung

Dieses Repository ist der gemeinsame Entwicklungsstand von Plypper. Änderungen an Code, Tests und Dokumentation werden hier entwickelt, geprüft und als Git-Commits festgehalten.

Das bisherige private Repository dient als Archiv für die frühere Git-Historie, die Originalmedien und die internen Analysen. Die portablen Referenztests gehören zum Entwicklungsrepo. Frische DOS-Vergleiche verwenden separat bereitgestellte lokale Werkzeuge aus dem Archiv oder einer eigenen Installation. [DOS-Referenzumgebung und lokale Pfade](referenz/dos/README.md#lokale-dos-werkzeuge-einrichten)

## Änderungen prüfen

Vom Projektstamm aus die portablen Referenzfälle und die Zusatztests starten.

```sh
python referenz/plattform.py
python -m unittest discover -s tests -v
```

## Veröffentlichen

Sobald das öffentliche GitHub-Repo eingerichtet ist, werden die geprüften Commits direkt aus diesem Entwicklungsrepo veröffentlicht. Ein Wheel oder ein IDE-Setup kann bei Bedarf aus dem jeweiligen geprüften Stand gebaut werden. [Installation und Paketierung](README.md)
