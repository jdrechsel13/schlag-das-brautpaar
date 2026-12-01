# Datenschutz-Checkliste vor GitHub

Diese Liste verhindert die häufigsten versehentlichen Veröffentlichungen. Sie ersetzt keine individuelle Rechtsberatung.

## Niemals hochladen

- den Ordner `original/`
- private Fotos oder Videos ohne dokumentierte Einwilligung
- vollständige Namen, Adressen, E-Mail-Adressen oder Telefonnummern
- Informationen zu Gesundheit, Religion, Vereins- oder Gemeindezugehörigkeit
- lokale Benutzer- und Cloud-Pfade
- Gerätekennungen, Zugangsdaten, Stream-Keys oder Cloud-Links mit Freigabetoken
- Präsentationen, deren Dokumenteigenschaften noch Autorennamen enthalten

## Vor jedem Push prüfen

1. Führe `git status --short` aus.
2. Prüfe, dass keine Zeile mit `original/` beginnt.
3. Führe `bash tools/privacy-check.sh` aus.
4. Öffne neue Bilder, Videos und Präsentationen einmal selbst.
5. Prüfe die Dokumenteigenschaften von Office-Dateien.
6. Prüfe die Lizenz jeder fremden Audio-, Bild-, Video- und Schriftdatei.

## Einwilligung für eigene Medien

Eine brauchbare Einwilligung sollte festhalten:

- welche konkrete Datei veröffentlicht wird
- dass GitHub weltweit öffentlich zugänglich ist
- unter welcher Lizenz die Datei veröffentlicht wird
- ob Bearbeitung und Weitergabe erlaubt sind
- wie und mit welcher Wirkung die Einwilligung widerrufen werden kann

Für dieses Repository ist die einfachste und sicherste Lösung: private Medien gar nicht veröffentlichen. Nutzer ersetzen die Platzhalter lokal durch eigene Dateien.

## Falls doch etwas veröffentlicht wurde

Nur das Löschen in einem neuen Commit reicht nicht: Die Datei bleibt in der Git-Historie. Mache das Repository vorübergehend privat, ändere eventuell enthaltene Zugangsdaten sofort und bereinige anschließend die gesamte Historie. Bei personenbezogenen Daten solltest du die betroffenen Personen informieren und bei Unsicherheit fachlichen Rat einholen.

