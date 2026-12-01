# Anleitung & Schnelleinstieg

Diese Anleitung führt dich Schritt für Schritt durch die Vorbereitung deiner **„Schlag das Brautpaar“**-Show – egal ob du nur PowerPoint nutzt oder das volle OBS-Live-Setup aufbaust.

---

## Wichtig vorab: Die PowerPoint ist ein Starter-Template

Die mitgelieferte [`presentation/Schlag-das-Vorlage.pptx`](../presentation/Schlag-das-Vorlage.pptx) enthält **5 Beispielspiele mit jeweils nur wenigen Beispielrunden** als Inspiration. Für eine mitreißende 45–60-Minuten-Show solltest du:

- **mehr Runden ergänzen** (z. B. 6–10 Runden/Fragen pro Spiel – einfach eine Folie mit `Strg + D` duplizieren und die Nummer anpassen),
- **Spiele austauschen oder umbenennen**, sodass sie perfekt zu den **Hobbys, Reisen und Freunden des Brautpaars** passen (viele Ideen in [SPIELE-UND-ABLAUF.md](SPIELE-UND-ABLAUF.md)),
- **persönliche Fotos** ins *Bilder-Quiz* einfügen (nur freigegebene Bilder nutzen!).

---

## 1. PowerPoint anpassen (ca. 10–30 Minuten)

1. Öffne [`presentation/Schlag-das-Vorlage.pptx`](../presentation/Schlag-das-Vorlage.pptx) in Microsoft PowerPoint.
2. Über **Start → Neue Folie** stehen dir **7 fertige Master-Layouts** zur Verfügung:
   - `01 Show-Logo (Intro & Schluss)`
   - `02 Spiel-Intro`
   - `03 Spielregeln (OBS-safe)`
   - `04 Frage / Aussage (OBS-safe)`
   - `05 Quiz mit Auflösung (OBS-safe)` *(Klick-Auflösung eingebaut)*
   - `06 Bilder-Quiz (OBS-safe)` *(Klick-Auflösung eingebaut)*
   - `07 Pause`
3. **Fotos einfügen (*Bilder-Quiz*):** Wähle **Einfügen → Bilder**, platziere dein Foto oder deine Collage im freien Rahmen und lösche danach die gestrichelte Platzhalter-Box dahinter. Trage unten die Auflösung ein (sie erscheint live erst beim nächsten Klick!).
4. **Runden erweitern:** Markiere eine bestehende Rundenfolie, drücke `Strg + D`, ändere oben `RUNDE 4` zu `RUNDE 5` und schreibe deinen neuen Text hinein – fertig.
5. **Show testen:** Mit `F5` starten und einmal komplett durchklicken. Alle Animationen und eingebetteten Sounds laufen automatisch ab.

*(Tipp: Die Regel-Folien sind optional – wenn eure Moderation die Regeln lieber frei erklärt, kannst du sie in PowerPoint einfach per Rechtsklick → „Folie ausblenden“ überspringen.)*

---

## 2. Optional: OBS Studio in 1 Klick einrichten

Wenn du Team-Fotos, große Live-Punktezähler, 4-Runden-Anzeige, Soundeffekte und Hintergrundmusik über PowerPoint legen möchtest:

1. Installiere [OBS Studio](https://obsproject.com/) (ab Version 30).
2. Führe im Projektordner das 1-Klick-Setup aus:
   - **Windows (PowerShell):** `.\tools\setup-obs.ps1`
   - **macOS / Linux (Bash):** `./tools/setup-obs.sh`
   Dadurch werden Szenensammlung, Dateipfade, das Python-Punktezähler-Skript (`scripts/schlag_das_controller.py`) und alle deutschen QWERTZ-Hotkeys automatisch eingerichtet.
3. Öffne OBS und erledige die letzten 3 Handgriffe:
   - **Brautpaar-Foto setzen:** Quelle `Team A Bild` doppelklicken → euer Foto auswählen.
   - **PowerPoint-Bildschirm wählen:** In der Szene `Monitor/ PPP` auf `Bildschirmaufnahme` doppelklicken → den Bildschirm wählen, auf dem PowerPoint im Vollbild (`F5`) läuft.
   - **Beamer-Ausgabe:** Windows/macOS auf **Erweitern** stellen → Rechtsklick auf die OBS-Vorschau → **Vollbild-Projektor (Vorschau)** → Beamer wählen.

Die komplette Live-Bedienung (inklusive **Pro-Tipp für einen virtuellen Monitor am Laptop** und der **deutschen Tastatur-Grafik**) findest du in **[OBS-BEDIENUNG.md](OBS-BEDIENUNG.md)**.

---

## 3. Eigene Sounds & Musik (optional)

Die öffentliche Version enthält eigene Signaltöne und Stinger (MIT) sowie drei fertige Hintergrundmusik-Tracks (CC BY 4.0). Wenn du privat eigene Audiodateien nutzen möchtest:

```powershell
.\tools\apply-custom-audio.ps1 --init
# Eigene MP3/WAV-Dateien in custom-audio/ legen
.\tools\apply-custom-audio.ps1 custom-audio\
.\tools\setup-obs.ps1
```

Die erzeugten Dateien (`presentation/Schlag-das-Custom.pptx` und `obs/Schlag-das-Custom.json`) stehen in `.gitignore` und bleiben immer rein lokal.

---

## 4. Generalprobe vor der Hochzeit

- Teste Laptop, Beamer/HDMI-Kabel und Tonanlage einmal komplett durch (am besten schon am Vortag).
- Prüfe aus der letzten Reihe des Saals, ob alle Texte und Punktezahlen gut lesbar sind.
- Speichere die fertige Präsentation zusätzlich auf einem USB-Stick als Backup.
- Plane idealerweise **eine Person für die Moderation** und **eine Person für Technik/OBS** ein – so läuft die Show entspannt wie im Fernsehen.
