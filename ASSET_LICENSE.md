# Rechte an den Design- und Audioassets

## Eigenständig erstellt und unter MIT freigegeben

Die folgenden Dateien wurden für dieses Repository vollständig neu erstellt bzw.
programmatisch erzeugt und stehen zusammen mit dem Code unter der [MIT-Lizenz](LICENSE):

- `presentation/Schlag-das-Vorlage.pptx` (vollständig neu aufgebaut durch `tools/build-public-presentation.py` inklusive eigenem Folienmaster, 8 benannten Layouts, rotierendem Fächerhintergrund, Animationen und Sprechernotizen – keine XML-, Bild- oder Audiodaten aus fremden Vorlagen)
- `assets/images/bg-sunburst.png`, `assets/images/bg-stage.png`, `assets/images/bg-finale.png`, `assets/images/sunburst-wheel.png`, `assets/images/sunburst-wheel-finale.png` (erzeugt durch `tools/generate-slide-backgrounds.py`)
- `assets/images/SchlagDasBrautpaarLogo.svg` und `.png` (unbeschriftet)
- `assets/images/Layout.PNG` (unbeschrifteter Hintergrund)
- `assets/images/emblem.svg` und `.png`
- `assets/images/speaker.svg` und `.png`
- `assets/images/portrait-placeholder.svg` und `.png`
- `assets/images/QuizTeamA.png`, `QuizTeamB.png`, `4roundsTeamA.png`, `4roundsTeamB.png`, `Gäste Icon.png`, `BrautpaarRahmenEckig.png` (neu erzeugt durch `tools/generate-obs-overlays.py`)
- `assets/audio/success.wav`, `failure.wav`, `score.wav`, `countdown.wav`, `countdown-5s.wav` (synthetisiert durch `tools/generate-audio.py`)
- `assets/audio/title-intro.mp3`, `game-bumper.mp3`, `finale-fanfare.mp3` (synthetisiert durch `tools/generate-audio.py`)

Der Credit an Ralf Högerle / `appannee` in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) bleibt als Anerkennung der ursprünglichen DIY-Inspiration erhalten.

## Gebündelte Musik unter CC BY 4.0

Die drei Hintergrundmusik-Tracks in `assets/audio/` stammen von **Kevin MacLeod** ([incompetech.com](https://incompetech.com/)) und stehen unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (Weitergabe und Nutzung mit Namensnennung ausdrücklich erlaubt):

- `assets/audio/music-action.mp3` (*Industrial Cinematic*, ISRC `USUAN1600047`)
- `assets/audio/music-concentration.mp3` (*I Can Feel it Coming*, ISRC `USUAN1700085`)
- `assets/audio/music-show.mp3` (*Happy Happy Game Show*, ISRC `USUAN1600006`)

Die vollständigen Lizenz- und Urheberangaben stehen in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Noch gesondert zu bestätigen (optionale Legacy-Rahmendateien)

- `assets/images/BrautpaarRahmen.png` (wird von `obs/Schlag-das.json` nicht verwendet)
- `assets/images/BrautpaarRahmenAlpha.png` (wird von `obs/Schlag-das.json` nicht verwendet)

Alle aktiv in `obs/Schlag-das.json` und `presentation/Schlag-das-Vorlage.pptx` verwendeten Bild- und SFX-Dateien wurden neu erstellt und stehen unter MIT (Musiktracks unter CC BY 4.0).
