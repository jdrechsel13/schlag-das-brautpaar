# Schlag das Brautpaar

*🇬🇧 Looking for the English edition? Check out **[Beat the Newlyweds](https://github.com/jdrechsel13/beat-the-newlyweds)**.*

Ein kostenloses Open-Source-Baukasten-Set für eure eigene **„Schlag das Brautpaar“**-Hochzeitsshow: **Team Brautpaar** tritt gegen **Team Publikum** an (mit wechselnden Freiwilligen aus den Gästen in jedem Spiel) — wahlweise **nur mit PowerPoint** oder als volle **Live-TV-Show mit OBS Studio**, Punktezählern, Soundeffekten und Musik.

*(Privates DIY-Fanprojekt, inspiriert von klassischen TV-Spielshows — keine offizielle Veröffentlichung von Brainpool oder ProSieben.)*

## Vorschau

| Nur PowerPoint (animierte Vorlage) | PowerPoint + OBS Studio (Live-Ansicht) |
|---|---|
| ![PowerPoint Vorschau](docs/media/preview-pptx.gif) | ![OBS Studio Live-Ansicht](docs/media/preview-obs-live.gif) |

Die Team-Anzeigen und Punktezähler liegen links und rechts neben dem Folieninhalt, ohne Text zu verdecken:

![OBS Live-Ansicht im Spiel](docs/media/obs-safezone-overview.png)

> [!TIP]
> **Starter-Template & Inspiration:** Die mitgelieferte PowerPoint-Vorlage ([`presentation/Schlag-das-Vorlage.pptx`](presentation/Schlag-das-Vorlage.pptx)) ist bewusst nur ein **Baukasten mit 5 Beispielspielen und wenigen Beispielrunden**. Ergänze für eure Feier unbedingt **mehr Runden pro Spiel** (z. B. 6–10) und passe Spielauswahl sowie Fragen auf die **Hobbys, Reisen und Insider des Brautpaars** an. Viele fertige Ideen und Varianten findest du in **[docs/SPIELE-UND-ABLAUF.md](docs/SPIELE-UND-ABLAUF.md)**.

---

## Zwei Wege zum Start

### Variante A: Nur PowerPoint (ca. 10 Minuten)

Ideal, wenn du keinen zusätzlichen Technik-Aufbau brauchst und Punkte auf Flipchart oder Zettel mitschreibst:

1. Öffne [`presentation/Schlag-das-Vorlage.pptx`](presentation/Schlag-das-Vorlage.pptx) in Microsoft PowerPoint.
2. Ergänze deine eigenen Runden (`Strg + D` zum Duplizieren einer Folie) und füge im *Bilder-Quiz* eure Fotos ein (`Einfügen → Bilder`).
3. Über **Neue Folie** kannst du jederzeit zusätzliche Frage-, Quiz-, Regel- oder Spiel-Intro-Folien im passenden Design anlegen.
4. Mit `F5` starten — Animationen und eingebettete Show-Sounds laufen automatisch ab.

Ausführliche Schritt-für-Schritt-Hinweise stehen in **[docs/ANLEITUNG.md](docs/ANLEITUNG.md)**.

### Variante B: Volle TV-Show mit OBS Studio

Mit [OBS Studio](https://obsproject.com/) legst du live über die laufende PowerPoint-Präsentation Team-Bilder, große Punktezähler, 4-Runden-Übersichten, Soundeffekte und Hintergrundmusik.

Das Setup-Skript richtet OBS-Szenen, Punktezähler-Skript und deutsche Tastenkürzel automatisch ein:

```powershell
# Windows (PowerShell)
.\tools\setup-obs.ps1
```

```bash
# macOS / Linux (Bash)
./tools/setup-obs.sh
```

Danach bleiben in OBS nur noch drei Handgriffe:
1. **Brautpaar-Foto setzen:** Quelle `Team A Bild` (rechts unten) doppelklicken und ein Foto des Brautpaars auswählen.
2. **PowerPoint-Bildschirm wählen:** In der Szene `Monitor/ PPP` die `Bildschirmaufnahme` auf den Bildschirm legen, auf dem PowerPoint im Vollbild (`F5`) läuft. *(Pro-Tipp für Laptops: Mit einem **virtuellen Monitor** hast du links die PowerPoint-Referentenansicht, rechts OBS und über HDMI das fertige Show-Bild am Beamer — Anleitung siehe unten.)*
3. **Beamer-Ausgabe starten:** Bildschirm auf **Erweitern** stellen → in OBS Rechtsklick auf die Vorschau → **Vollbild-Projektor (Vorschau)** → Beamer wählen.

Alles zu **Monitor-Setup, virtuellem Monitor, deutschen Tastatur-Shortcuts (inkl. Tastatur-Grafik), Szenen und Live-Regie** steht in **[docs/OBS-BEDIENUNG.md](docs/OBS-BEDIENUNG.md)**.

---

## Beispielspiele in der Vorlage (zur Inspiration)

Die 5 Spiele in der Vorlage zeigen verschiedene Spieltypen — tausche sie frei aus oder erweitere sie um eigene Runden:

1. **Gruppen erkennen** *(1 Punkt · Publikum: 2–5 Gäste raten + alle Gäste stehen auf)*
2. **Bilder-Quiz** *(2 Punkte · Publikum: 2–5 Gäste · Foto-Collagen mit Klick-Auflösung)*
3. **Gummibärchen** *(3 Punkte · Publikum: 2 Gäste · Geschicklichkeits-Beispiel: Werfen & mit dem Mund fangen)*
4. **Menschenkenntnis** *(4 Punkte · Publikum: 10 Gäste vorn + Rateteam 3–5 Gäste)*
5. **Paarwissen** *(5 Punkte · Publikum: 1 Paar, möglichst schon lange verheiratet)*

Dutzende weitere Fragen, Hobby-Spielideen, Stechfragen und Organisations-Tipps findest du in **[docs/SPIELE-UND-ABLAUF.md](docs/SPIELE-UND-ABLAUF.md)**.

---

## Eigene Sounds & Musik einbinden (optional)

Die öffentliche Version funktioniert sofort mit den mitgelieferten Signaltönen, Show-Stingern und drei fertigen Hintergrundmusik-Tracks. Wenn du für deine private Feier **eigene lokal vorhandene Audiodateien** nutzen möchtest, baut [`tools/apply-custom-audio.ps1`](tools/apply-custom-audio.ps1) (bzw. [`.sh`](tools/apply-custom-audio.sh)) sie per `ffmpeg` in einem Schritt in lokale Kopien von PowerPoint und OBS ein (beide stehen in [`.gitignore`](.gitignore)):

```powershell
.\tools\apply-custom-audio.ps1 --init
# Eigene MP3/WAV-Dateien in custom-audio/ ablegen, dann:
.\tools\apply-custom-audio.ps1 custom-audio\
```

Details zu Dateinamen, Optionen und Medienquellen stehen in **[docs/OBS-BEDIENUNG.md](docs/OBS-BEDIENUNG.md)** und **[docs/MEDIENQUELLEN.md](docs/MEDIENQUELLEN.md)**.

---

## Dokumentation auf einen Blick

| Anleitung | Inhalt |
|---|---|
| **[docs/ANLEITUNG.md](docs/ANLEITUNG.md)** | Schnelleinstieg für PowerPoint-Anpassung und Show-Vorbereitung |
| **[docs/OBS-BEDIENUNG.md](docs/OBS-BEDIENUNG.md)** | OBS-Technik-Handbuch: `Monitor/ PPP`, virtueller Monitor, deutsche Tastatur-Shortcuts, Live-Regie & eigene Sounds |
| **[docs/SPIELE-UND-ABLAUF.md](docs/SPIELE-UND-ABLAUF.md)** | Große Spiel- & Fragensammlung für alle Kategorien, Hobby-Ideen, Orga-Regeln & Material-Checkliste |
| **[docs/DATENSCHUTZ-CHECKLISTE.md](docs/DATENSCHUTZ-CHECKLISTE.md)** | Checkliste für Fotos und private Inhalte vor einer Veröffentlichung |
| **[docs/RECHT-UND-LIZENZEN.md](docs/RECHT-UND-LIZENZEN.md)** & **[docs/MEDIENQUELLEN.md](docs/MEDIENQUELLEN.md)** | Lizenz- und Medienquellen-Übersicht *(keine Rechtsberatung)* |

---

## Lizenz & Credits

Eigener Code, Dokumentation, PowerPoint-Vorlage, Studio-Hintergründe, OBS-Grafiken sowie die synthetisierten Signaltöne und Stinger stehen unter der **[MIT-Lizenz](LICENSE)**. Die drei gebündelten Hintergrundmusik-Tracks (`assets/audio/music-*.mp3`) stammen von **Kevin MacLeod** ([incompetech.com](https://incompetech.com/)) unter **CC BY 4.0** (Details in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) und [ASSET_LICENSE.md](ASSET_LICENSE.md)).
