# OBS-Bedienung, Shortcuts & Technik-Handbuch

Diese Anleitung richtet sich an die Person an der **Live-Technik** (Laptop mit OBS Studio + PowerPoint am Beamer).

---

## 1. Aufbau der Live-Ansicht

![OBS Studio Live-Ansicht mit nummerierten Markierungen 1 bis 5](media/obs-operator-annotated.png)

| Nr. | Bereich | Funktion & Steuerung |
|---|---|---|
| **①** | **PowerPoint-Bühne** (`Monitor/ PPP`) | Zeigt deine laufende PowerPoint-Präsentation. Alle Spielfolien lassen links und rechts Platz für die Team-Karten. |
| **②** | **Runden-Anzeige** *(nur in `4 Runden`)* | Zeigt die aktuelle Runde (`Runde 1` … `Runde 4`), steuerbar per `Strg + Alt + C` (weiter) / `Strg + Alt + Shift + C` (zurück). |
| **③** | **Team Publikum + Punktestand** *(links unten)* | Zeigt das Gäste-Icon und den aktuellen Punktestand für das Publikum. |
| **④** | **Team Brautpaar + Foto + Punktestand** *(rechts unten)* | Zeigt euer Foto (`Team A Bild`, wird automatisch randlos zugeschnitten) und den Punktestand des Brautpaars. |
| **⑤** | **4-Runden-Leiste (`R1`–`R4`)** *(nur in `4 Runden`)* | Vier Einzelrunden übersichtlich nebeneinander – die große Gesamtsumme darüber wird automatisch addiert. |

### Weitere OBS-Szenen im Überblick

| Szene `Quiz` (Standard-Spielansicht) | Szene `Spielstand` (Gesamtpunktestand nach jedem Spiel) |
|---|---|
| ![OBS Quiz-Szene](media/obs-safezone-overview.png) | ![OBS Spielstand-Szene](media/obs-spielstand-view.png) |

---

## 2. Einmalige Einrichtung in OBS: Brautpaar-Foto & `Monitor/ PPP`

Nach dem 1-Klick-Setup (`setup-obs`) bleiben in OBS genau **zwei persönliche Einstellungen**, bevor es losgeht:

### 2.1 Foto des Brautpaars einfügen (`Team A Bild`)

Standardmäßig zeigt die rechte Team-Karte einen grauen Platzhalter. So ersetzt du ihn durch ein Foto des Brautpaars (gilt automatisch für `Quiz`, `4 Runden` und `Spielstand`):

1. Klicke in OBS links unten auf die Szene **`Game Layout`**.
2. Doppelklicke in der Quellenliste auf **`Team A Bild`**.
3. Klicke auf **Durchsuchen**, wähle ein schönes Foto des Brautpaars aus und bestätige mit **OK**.
4. Das Foto wird automatisch randlos in den blauen Rahmen eingepasst *(am besten eignet sich ein Querformat- oder Quadrat-Foto, bei dem beide Gesichter gut in der Mitte sitzen)*.

### 2.2 PowerPoint-Bildschirm wählen (`Monitor/ PPP`)

Damit OBS deine PowerPoint-Folien live anzeigen kann, musst du **einmalig** den richtigen Bildschirm auswählen:

1. Klicke in OBS links unten auf die Szene **`Monitor/ PPP`**.
2. Doppelklicke in der Quellenliste auf **`Bildschirmaufnahme`**.
3. Wähle bei **Bildschirm** genau den Monitor aus, auf dem deine PowerPoint-Präsentation im Vollbild (`F5`) läuft.
4. **Tipp:** Entferne den Haken bei **„Mauszeiger aufnehmen“**, damit kein Cursor auf der Leinwand stört.

### Pro-Tipp: Virtueller Monitor (perfektes 3-Bildschirm-Setup am normalen Laptop!)

Am Laptop hast du normalerweise nur **2 Bildschirme** (Laptop + HDMI-Beamer). Wenn PowerPoint im Vollbild läuft, überdeckt es entweder den Laptop oder den Beamer. Mit einem **virtuellen Monitor** (3. Bildschirm im Hintergrund) löst du das elegant:

```
┌──────────────────────────────────────────────┐
│           LAPTOP-DISPLAY (Splitscreen)       │
│  ┌────────────────────┬───────────────────┐  │
│  │ PowerPoint         │ OBS Studio        │  │
│  │ Referentenansicht  │ Vorschau, Szenen, │  │
│  │ (Notizen & Klick)  │ Audio-Mixer       │  │
│  └────────────────────┴───────────────────┘  │
└──────────────────────────────────────────────┘
          │                          │
          ▼ (unsichtbar)             ▼ (HDMI-Kabel)
┌────────────────────┐     ┌────────────────────┐
│ VIRTUELLER MONITOR │     │       BEAMER       │
│ PowerPoint Vollbild│────▶│ OBS Vollbild-      │
│ (F5) -> abgegriffen│     │ Projektor (Vorschau│
│ in "Monitor/ PPP"  │     │ -> fertige TV-Show)│
└────────────────────┘     └────────────────────┘
```

**So richtest du den virtuellen Monitor in 2 Minuten ein:**
- **Windows:** Kostenloser [Virtual Display Driver (MTT / IddSampleDriver)](https://github.com/VirtualDrivers/Virtual-Display-Driver) auf `1920×1080` einstellen – **oder** ohne Software einfach einen günstigen **HDMI-Dummy-Plug** (~5 €) in einen freien Ausgang stecken.
- **macOS:** Kostenloses Tool [BetterDisplay](https://github.com/waydabber/BetterDisplay) (*Neues virtuelles Display → 16:9 / 1920×1080*).
- **PowerPoint konfigurieren:** Unter **Bildschirmpräsentation → Monitor** den **virtuellen Monitor** wählen und **„Referentenansicht verwenden“** aktivieren.
- **OBS konfigurieren:**
  1. In **`Monitor/ PPP` → `Bildschirmaufnahme`** den **virtuellen Monitor** auswählen.
  2. Rechtsklick auf die OBS-Vorschau → **Vollbild-Projektor (Vorschau)** → **Beamer (HDMI)** auswählen.
- **Ergebnis:** Links auf deinem Laptop siehst du deine PowerPoint-Notizen und nächste Folie, rechts bedienst du OBS – und das Publikum sieht am Beamer nur die makellose TV-Show!

**Alternative ohne virtuellen Monitor:** Stelle in PowerPoint unter **Bildschirmpräsentation → Bildschirmpräsentation einrichten** auf **„Ansicht durch eine Einzelperson (Fenster)“** und füge in `Monitor/ PPP` eine **Fensteraufnahme** auf dieses PowerPoint-Fenster hinzu *(Fenster während der Show nicht minimieren)*.

---

## 3. Deutsche QWERTZ-Shortcuts (Tastatur-Übersicht)

![OBS Live-Shortcuts auf deutscher QWERTZ-Tastatur](media/obs-shortcuts-qwertz.png)

> **Einfache Grundlogik:**
> - **Alle OBS-Kürzel** nutzen **`Strg + Alt + Taste`** (bewusst ohne AltGr-Sonderzeichen wie `Q/E/M/7–0` und ohne Kollision mit PowerPoint `F5`!).
> - **`+ Shift`** bedeutet überall konsistent **Minus / Zurück / Alles zurücksetzen**.
> - **Links auf der Tastatur = Punkte** (linke Spalte `A / D / Y` = **Publikum** links im Bild, rechte Spalte `S / F / X` = **Brautpaar** rechts im Bild).
> - **Rechts auf der Tastatur = Audio** (`U I O P` = Soundeffekte, `J K L` = Musik Ein/Aus).
> - **Oben (`F1–F6`) = OBS-Szenen** in Show-Reihenfolge.

Alle diese Kürzel werden durch `.\tools\setup-obs.ps1` bzw. `./tools/setup-obs.sh` **automatisch fertig eingetragen** (jederzeit änderbar unter **OBS → Einstellungen → Hotkeys**).

### A. Punkte, Runden & Reset (linke Hand)

| Aktion | Shortcut | Mit `+ Shift` |
|---|---|---|
| **Aktuelles Spiel:** Publikum `+1` *(links)* | `Strg + Alt + A` | `Strg + Alt + Shift + A` (`-1`) |
| **Aktuelles Spiel:** Brautpaar `+1` *(rechts)* | `Strg + Alt + S` | `Strg + Alt + Shift + S` (`-1`) |
| **Gesamtstand:** Publikum `+1` *(links)* | `Strg + Alt + D` | `Strg + Alt + Shift + D` (`-1`) |
| **Gesamtstand:** Brautpaar `+1` *(rechts)* | `Strg + Alt + F` | `Strg + Alt + Shift + F` (`-1`) |
| **`4 Runden`:** Publikum `+1` *(links)* | `Strg + Alt + Y` | `Strg + Alt + Shift + Y` (`-1`) |
| **`4 Runden`:** Brautpaar `+1` *(rechts)* | `Strg + Alt + X` | `Strg + Alt + Shift + X` (`-1`) |
| **`4 Runden`:** Nächste Runde | `Strg + Alt + C` | `Strg + Alt + Shift + C` *(vorherige Runde)* |
| **Reset:** Spiel- & Rundenpunkte auf `0` *(Gesamtstand bleibt!)* | `Strg + Alt + R` | `Strg + Alt + Shift + R` *(**Alles** inkl. Gesamt auf `0`)* |

### B. Soundeffekte & Musik (rechte Hand)

| Quelle in OBS | Shortcut | Wirkung |
|---|---|---|
| **Richtig** (`Sound success source`) | `Strg + Alt + U` | Spielt Erfolgs-Sound ab |
| **Falsch / Buzzer** (`Sound failure source`) | `Strg + Alt + I` | Spielt Fehler-Buzzer ab |
| **Countdown 3 Sek.** (`Buzzer`) | `Strg + Alt + O` | Spielt `3-2-1-Horn` ab |
| **Countdown 5 Sek.** (`Countdown 5s`) | `Strg + Alt + P` | Spielt 5-Sekunden-Countdown ab |
| **Musik Action** | `Strg + Alt + J` | Ein- / Ausblenden (Loop) |
| **Musik Konzentration** | `Strg + Alt + K` | Ein- / Ausblenden (Loop) |
| **Musik Show & Pause** | `Strg + Alt + L` | Ein- / Ausblenden (Loop) |

*(Tipp: Im OBS-Audiomixer unter Zahnrad → **Erweiterte Audioeigenschaften → Audio-Monitoring** bei Bedarf auf **„Monitor und Ausgabe“** stellen, damit du die Sounds auch direkt über Laptop/PA hörst.)*

### C. OBS-Szenen (F-Tastenreihe)

| OBS-Szene | Shortcut | Wann umschalten? |
|---|---|---|
| `Monitor/ PPP` | `Strg + Alt + F1` | Show-Intro, Spiel-Intros (`SPIEL 1–5`), Pause, Schlusslogo |
| `Quiz` | `Strg + Alt + F2` | Spielregeln, Fragen, Aussagen, Bilder-Quiz |
| `4 Runden` | `Strg + Alt + F3` | Mehrrunden- & Geschicklichkeitsspiele (z. B. *Gummibärchen*) |
| `Spielstand` | `Strg + Alt + F4` | Großer Gesamtpunktestand nach jedem Spiel (spielt automatisch Spielstand-Sound) |
| `Quiz Mini` | `Strg + Alt + F5` | Extra kompakte Punktezähler unten (ohne Team-Fotos) |
| `Black` | `Strg + Alt + F6` | Schwarzes Bild vor Beginn und nach Ende der Show |

### D. PowerPoint-Tasten während der Show

| Taste in PowerPoint | Wirkung |
|---|---|
| `F5` / `Umschalt + F5` | Präsentation von Folie 1 / ab aktueller Folie starten |
| `Leertaste` / `→` | Nächste Folie bzw. Klick-Auflösung im Bilder-Quiz einblenden |
| `←` | Eine Folie zurück |
| `Zahl` + `Enter` | Direkt zu einer Foliennummer springen (z. B. `15` + `Enter` = Pause) |
| `B` | Bildschirm kurz schwarz schalten |

---

## 4. 1-Klick-Setup, Python-Skript & eigene Sounds

### 4.1 Automatisches OBS-Setup (`setup-obs`)

```powershell
# Windows (PowerShell)
.\tools\setup-obs.ps1

# macOS / Linux (Bash)
./tools/setup-obs.sh
```

Das Skript kopiert die Szenensammlung in deinen OBS-Ordner, löst alle Dateipfade lokal auf, lädt `scripts/schlag_das_controller.py` automatisch vor, belegt alle QWERTZ-Hotkeys und lädt ein laufendes OBS per WebSocket neu. *(Mit `--default` erzwingst du die öffentliche Standard-Audio-Version, falls lokal auch `obs/Schlag-das-Custom.json` existiert.)*

**Hinweis zum Python-Pfad in OBS (einmalig):** Falls die Punkte-Hotkeys beim ersten Mal nicht reagieren, öffne in OBS **Werkzeuge → Skripte → Python-Einstellungen** und wähle dort deinen Python-3-Installationsordner aus (das Setup-Skript zeigt dir den exakten Pfad direkt im Terminal an). Eine manuelle Einrichtung ist danach nicht mehr nötig.

### 4.2 Eigene lokale Sounds & Musik einbinden (`apply-custom-audio`)

Wenn du eigene, lokal vorhandene Audiodateien (`MP3`, `WAV`, `M4A`, `OGG`, `FLAC`) nutzen möchtest:

```powershell
# 1. Ordner anlegen (steht in .gitignore -> bleibt immer lokal!)
.\tools\apply-custom-audio.ps1 --init

# 2. Gewünschte Dateien in custom-audio/ ablegen (alle Slots optional!)
# 3. In lokale Kopien von PowerPoint & OBS einbauen:
.\tools\apply-custom-audio.ps1 custom-audio\

# 4. OBS direkt mit den neuen Custom-Sounds aktualisieren:
.\tools\setup-obs.ps1
```

Mögliche Dateinamen in `custom-audio/`: `title-intro.mp3`, `game-bumper.mp3`, `finale-fanfare.mp3`, `success.wav`, `failure.wav`, `score.wav`, `countdown.wav`, `countdown-5s.wav`, `music-action.mp3`, `music-concentration.mp3`, `music-show.mp3` (für andere Namen optional `audio-map.json`; Optionen: `--trim-intro 8.0`, `--trim-bumper 6.5`, `--restore-default`).

---

## 5. Live-Regieplan & Pre-Show-Checkliste

### 10 Minuten vor Beginn (Checkliste)
- [ ] Windows/macOS **„Bitte nicht stören“** aktivieren & **Energiesparmodus / Bildschirmschoner** ausschalten.
- [ ] **Fensterfokus-Tipp:** Lass den Mausfokus im PowerPoint-Fenster (oder nutze einen Funk-Presenter), damit `Leertaste`/`→` immer zuverlässig weiterschalten – alle OBS-Hotkeys (`Strg+Alt+...`) funktionieren global im Hintergrund!
- [ ] **Ton-Check:** Kurz `Strg + Alt + U` (Richtig-Sound) und Folie 1 testen – darauf achten, dass PowerPoint-Ton und OBS-Ton über dasselbe Ausgabegerät (PA/Anlage) ohne Echo laufen.
- [ ] **Alle Zähler auf 0:** Einmal `Strg + Alt + Shift + R` drücken.
- [ ] **Startbild:** Szene `Black` (`Strg + Alt + F6`) aktivieren.

### Typischer Ablauf pro Spiel
1. **Show-Start:** Auf `Monitor/ PPP` (`Strg+Alt+F1`) wechseln, PowerPoint mit `F5` starten → Show-Intro läuft ab.
2. **Spiel-Intro:** Weiterklicken → `SPIEL X`-Intro läuft vollflächig mit Sound.
3. **Spiel starten:** Auf `Quiz` (`Strg+Alt+F2`) bzw. `4 Runden` (`Strg+Alt+F3`) umschalten, optional Musik starten (`Strg+Alt+J/K`).
4. **Punkte live vergeben:** `Strg+Alt+A` (Publikum) / `Strg+Alt+S` (Brautpaar) – bzw. `Y/X` + `C` in `4 Runden` – dazu `U` (Richtig) / `I` (Falsch).
5. **Spielende → Gesamtstand:** Musik aus, Spielpunkte dem Siegerteam im Gesamtstand gutschreiben (`Strg+Alt+D` oder `F` – bei Spiel 3 also 3× drücken), auf `Spielstand` (`Strg+Alt+F4`) umschalten.
6. **Nächstes Spiel vorbereiten:** `Strg+Alt+R` setzt Spiel- & Rundenpunkte auf `0` (Gesamtstand bleibt erhalten!) → zurück auf `Monitor/ PPP` (`Strg+Alt+F1`) → nächste Spiel-Intro-Folie!

---

*Hinweis für Entwickler:* Wenn du die Vorlage oder OBS-Grafiken aus dem Quellcode neu erzeugen möchtest, liegen die Generatoren unter `tools/` (`build-public-presentation.py`, `generate-obs-overlays.py`, `update-obs-layout.py`, `generate-keyboard-map.py`, `generate-audio.py`).
