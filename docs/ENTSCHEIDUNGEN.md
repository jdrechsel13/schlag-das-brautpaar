# Entscheidungen für die Veröffentlichung

Stand: 30. September 2026.

## Deutsch oder Englisch?

**Entscheidung: Deutsch als Hauptsprache, zusätzlich ein englischer Einstieg.**

Das konkrete Hochzeitsspiel und der Suchbegriff „Schlag das Brautpaar“ sind vor allem deutschsprachig. Das zugrunde liegende Fernsehformat ist jedoch international bekannt: ProSiebenSat.1 vermarktete es als „Beat Your Host“, und Banijay nennt Adaptionen in mehr als zehn Ländern. Eine englische Startseite verbessert deshalb Auffindbarkeit und Beiträge aus dem Ausland, ohne die Pflege sofort zu verdoppeln.

Für die erste Version genügt `README.en.md`. Wenn englischsprachige Issues oder Beiträge tatsächlich entstehen, können anschließend auch Anleitung und Präsentation übersetzt werden.

Quellen:

- [ProSiebenSat.1: Verkauf des Formats als „Beat your Host!“](https://www.prosiebensat1.com/presse/sevenone-international-verkauft-prosieben-show-schlag-den-raab-an-warner-bros-de-336387)
- [Banijay: Adaptionen in mehr als zehn Ländern](https://www.banijay.com/blog/2020/03/16/demand-for-banijay-rights-formats-grows-in-middle-east/)

## „SchlagDasBrautpaar“ oder allgemeiner?

**Entscheidung: „Schlag das …“ als Dachname, „Schlag das Brautpaar“ als fertige Standardvariante.**

Die OBS-Technik und fast alle Spielideen funktionieren unverändert bei Geburtstagen, Vereinsfesten, Schulen oder Firmenfeiern. Die wiedererkennbare Klammer **„Schlag das …“** ist deshalb stärker als ein beliebiger allgemeiner Gameshow-Name: Sie beschreibt sofort das Konzept und lässt den letzten Teil offen. Die mitgelieferte Vorlage startet als **„Schlag das Brautpaar“** und kann umbenannt werden.

Für GitHub eignet sich daher `SchlagDasBrautpaar` als Repository-Name und folgende Beschreibung:

> „Schlag das …“ zum Selbermachen: DIY-Spielshow mit OBS, Punktestand und Vorlagen für Hochzeiten und andere Feiern.

Vor einer kommerziellen Nutzung oder einer Produktmarke sollte zusätzlich eine professionelle Markenrecherche erfolgen. Die amtliche Ausgangsstelle in Deutschland ist [DPMAregister](https://www.dpma.de/recherche/dpmaregister/).

## Audios erneut veröffentlichen?

**Entscheidung: Nein – keine der Audiodateien aus `original/` übernehmen.**

Die TV-Soundtracks sind klar fremdes Material. Mehrere andere Dateien stammen offenbar von Pixabay; deren Lizenz erlaubt zwar die Einbindung in ein größeres kreatives Werk, untersagt aber die unveränderte Weiterverteilung als einzelne Datei. Bei weiteren Dateien fehlt ein belastbarer Herkunftsnachweis. Deshalb enthält die öffentliche Version nur neu synthetisierte Signaltöne.

Das ist absichtlich strenger als eine Einzelfallprüfung. Wer später ein bestimmtes Stück ergänzen möchte, sollte Quelle, Urheber, Lizenzversion, Downloadzeitpunkt und gegebenenfalls Lizenzbeleg dokumentieren. Für Inhalte, die nicht separat weitergegeben werden dürfen, gehört nur ein Download-Link und eine Einbauanleitung ins Repository – nicht die Mediendatei selbst.

Quellen:

- [Pixabay Content License](https://pixabay.com/service/license-summary/)
- [Pixabay Terms of Service](https://pixabay.com/service/terms/)
- [Dateiweise Quellen- und Fundstellenliste](MEDIENQUELLEN.md)

