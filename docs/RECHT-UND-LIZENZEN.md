# Recht und Lizenzen: konkrete Release-Entscheidung

Stand: 30. September 2026. Dies ist eine dokumentierte Risikoprüfung, keine anwaltliche Rechtsberatung.

## Ergebnis in einem Satz

**Code und Dokumentation können veröffentlicht werden; private Medien und sämtliche vorhandenen Fremd-Audios nicht. Das bestehende Design bleibt erhalten, darf aber erst öffentlich mitveröffentlicht werden, wenn seine Urheberschaft und verwendeten Drittbestandteile geklärt sind.**

## Audios: Datei für Datei

| Originaldatei | Befund | Auf GitHub republishen? |
|---|---|---|
| `Schlag den Raab/*.mp3` (5 Dateien) | Erkennbar Musik/Soundtrack der TV-Produktion; keine Weitergabelizenz vorhanden | **Nein** |
| `cute-level-up-1-189852.mp3` | Pixabay, floraphonic, veröffentlicht 2024 | **Nein, nicht als einzelne Datei** |
| `quiz-game-show-pack-190031.mp3` | Pixabay, Liecio, veröffentlicht 2024 | **Nein, nicht als einzelne Datei** |
| `tv-show-hiter-351567.mp3` | Pixabay, ALEXIS_GAMING_CAM, veröffentlicht 2025 | **Nein, nicht als einzelne Datei** |
| `Control beep 01.wav`, `Control beep 02.wav` | Metadaten nennen „Video & Fotoshow Nachvertonungsarchiv 8“ und © MAGIX Software GmbH | **Nein**, solange keine konkrete MAGIX-Lizenz die Weitergabe der Rohdateien erlaubt |
| `correct_sound.wav`, `countdown.wav`, `failure_sound.wav` | Keine verwertbaren Metadaten oder Herkunftsnachweise | **Nein**, bis Quelle und Lizenz belegt sind |
| `wrong-answer-sound-effect.mp3` | Eine wahrscheinlich passende Quelle bietet einen ähnlich benannten Ton unter CC BY 4.0 an; die lokale Datei ist jedoch konvertiert und nicht zweifelsfrei zugeordnet | **Noch nein**; nur nach eindeutiger Zuordnung und korrekter Attribution |
| zwei in der alten PowerPoint eingebettete MP3s | Keine ausreichende Herkunft; eine Datei entspricht technisch einem konvertierten Online-Medium | **Nein**; aus der öffentlichen PowerPoint entfernt |

Die drei Pixabay-Seiten erlauben die Nutzung der Sounds in einem größeren kreativen Werk. Die derzeitige Pixabay Content License verbietet aber die Verteilung des Inhalts „on a Standalone basis“, ausdrücklich auch als einzelne Audiodatei. Ein GitHub-Repository, aus dem Nutzer die nahezu unveränderte MP3 herunterladen können, ist genau das relevante Risiko. „Royalty-free“ bedeutet nicht „darf als Rohdatei erneut angeboten werden“.

Quellen der identifizierten Pixabay-Dateien:

- [Cute Level Up 1 – floraphonic](https://pixabay.com/sound-effects/film-special-effects-cute-level-up-1-189852/)
- [Quiz Game Show Pack – Liecio](https://pixabay.com/sound-effects/film-special-effects-quiz-game-show-pack-190031/)
- [TV SHOW HITER – ALEXIS_GAMING_CAM](https://pixabay.com/sound-effects/tv-show-hiter-351567/)
- [Pixabay Content License](https://pixabay.com/service/license-summary/)
- [Pixabay Terms of Service](https://pixabay.com/service/terms/)

Die bestätigten Herkunftsseiten weiterer Medien, einschließlich des Countdown-Videos und dreier TV-Soundtrack-Dateien, stehen in [MEDIENQUELLEN.md](MEDIENQUELLEN.md). Die YouTube-Links dienen ausschließlich dem Herkunftsnachweis: Ein öffentlich abspielbares Video ist nicht automatisch zum Download, Einbetten in das Paket oder Weiterveröffentlichen freigegeben.

### Umgesetzte Lösung

Das öffentliche Paket enthält vier neu synthetisierte Signaltöne in `assets/audio/`. Sie wurden lokal aus Sinustönen erzeugt, übernehmen keine Aufnahme aus `original/` und können zusammen mit dem eigenen Code unter MIT angeboten werden. Die Original-Soundtracks werden weder kopiert noch automatisch heruntergeladen.

## Bestehendes Design

Die grau-gelbe **„Schlag das …“**-Gestaltung bleibt auf ausdrücklichen Wunsch erhalten. Das niedrig aufgelöste Emblem der Ausgangsvorlage wird jedoch nicht mehr unverändert verteilt: Lorbeerzweige, gelbe Plakette, Strahlenhintergrund und Lautsprechersymbol wurden als eigenständige SVGs neu gezeichnet. Private Fotos, Namen, lokale Pfade, Dokument-Metadaten und Fremd-Audios wurden entfernt.

Die Ausgangsvorlage ist nun eindeutig identifiziert: Der YouTube-Kanal `appannee` veröffentlichte das Video [„Schlag den Raab Intro zum Selbermachen“](https://www.youtube.com/watch?v=Are7CeXwhj0); die Beschreibung verlinkt [Schlag den XYZ.pptx](https://www.dropbox.com/s/f0yy4ac93sn4b6l/Schlag%20den%20XYZ.pptx?dl=0). Die Datei nennt Ralf Högerle als Autor. Metadaten und identische eingebettete Dateien bestätigen die Herkunft.

Die Beschreibung erlaubt erkennbar Download und Bearbeitung („Viel Spaß beim Basteln“), enthält aber keine ausdrückliche Open-Source- oder Weitergabelizenz. Deshalb wird die Original-PPTX verlinkt, nicht gespiegelt, und ihr niedrig aufgelöstes Emblem wird nicht weiterverteilt.

Credits ersetzen weiterhin keine Erlaubnis. Die neue Reinzeichnung reduziert dieses konkrete Problem, beseitigt aber nicht automatisch mögliche Marken- oder Formatrisiken der insgesamt erkennbaren TV-Anlehnung.

## Titel und TV-Anlehnung

Der Titel **„Schlag das Brautpaar“** und das allgemeine **„Schlag das …“**-Thema bleiben erhalten. Das Format wird international durch Banijay/Brainpool als „Beat Your Host“ bzw. „Beat the Star“ vermarktet. Das Repository muss daher gut sichtbar erklären, dass es ein unabhängiges Fanprojekt und keine offizielle Produktion ist.

Markenrecht ist besonders relevant, wenn das Zeichen „im geschäftlichen Verkehr“ für ähnliche Waren oder Dienstleistungen verwendet wird und Verwechslungsgefahr besteht; bekannte Marken genießen weitergehenden Schutz. Ein kostenloses privates Open-Source-Projekt ist risikoärmer als Verkauf, Sponsoring oder ein kommerzieller Eventservice, aber nicht automatisch freigestellt. Eine belastbare Freigabe des Namens/Look-and-feel kann nur eine Markenrecherche mit Prüfung der konkreten Nutzung oder die Zustimmung des Rechteinhabers liefern.

Amtliche und primäre Quellen:

- [§ 14 MarkenG – Ausschließliches Recht des Markeninhabers](https://www.gesetze-im-internet.de/markeng/__14.html)
- [DPMAregister – amtliche Markenrecherche](https://www.dpma.de/recherche/dpmaregister/)
- [§ 15 UrhG – ausschließliche Verwertungsrechte](https://www.gesetze-im-internet.de/urhg/__15.html)
- [§ 17 UrhG – Verbreitungsrecht](https://www.gesetze-im-internet.de/urhg/__17.html)
- [Banijay: Beat Your Host / Beat the Star](https://www.banijay.com/blog/2020/03/16/demand-for-banijay-rights-formats-grows-in-middle-east/)

## Freigabeampel

- **Grün:** Python-Code, Anleitungen, Datenschutzwerkzeuge, selbst erzeugte Ersatz-Signaltöne, neutraler Foto-Platzhalter.
- **Grün:** neu gezeichnetes SVG-Emblem, neues Gesamtlogo, neuer Hintergrund und neues Lautsprechersymbol.
- **Gelb:** der Titel, die erkennbare TV-Anlehnung sowie alle übrigen Assets, deren eigene Erstellung noch nicht dokumentiert ist.
- **Rot:** alle privaten Fotos/Videos, TV-Soundtracks, Pixabay-Rohdateien, MAGIX-Töne und Audios unbekannter Herkunft.

