# Stone Simulator Extreme

Download APK here:
https://drive.google.com/drive/folders/1Q7ZAXXN0aMUUNOqq6VLWfvKpZ64e3akt?usp=drive_link

A mobile stone-skipping simulator built with Python, Kivy, and KivyMD for Android.

## About

Skip stones across 34 hand-crafted water maps using your phone's accelerometer and gyroscope. Choose from 5 stone types ranging from **Expensive** to **Impossible**, get judged by a panel of randomized judges, and chase high scores across every stone-and-map combination.

## Features

- **Sensor-based throwing** — physically throw your phone (or use the on-screen button) to launch your stone
- **5 stone types** with unique difficulty modifiers
- **34 unique maps** — Pond, River, and Ocean environments
- **Judge scoring** — 3 randomly selected judges rate each throw for skips, distance, and style
- **Per-combination leaderboards** — scores saved locally per stone type and map
- **Background music & sound effects**
- **Dark theme** with red accent, Courier New font throughout

## Tech Stack

| Layer | Library |
|---|---|
| UI Framework | [Kivy](https://kivy.org) 2.3.1 |
| Material Design | [KivyMD](https://kivymd.readthedocs.io) |
| Sensors | [Plyer](https://plyer.readthedocs.io) |
| Packaging | [Buildozer](https://buildozer.readthedocs.io) |

## Requirements

```
python3
kivy==2.3.1
kivymd (latest from master)
plyer==2.1.0
markupsafe==3.0.2
materialyoucolor==2.0.10
pillow==11.1.0
asyncgui==0.6.3
asynckivy==0.6.4
```

## Running on Desktop

```bash
pip install kivy kivymd plyer markupsafe
python main.py
```

## Building for Android

```bash
pip install buildozer
buildozer android debug
```

## Project Structure

```
main.py          # App entry point, all screens and game logic
utils.py         # Score persistence helpers
Stoner.kv        # KV layout file
buildozer.spec   # Android build config
assets/
  fonts/         # Courier New, Segoe UI Emoji 3D
  images/
    stones/      # 5 stone type images
    hands/       # Hand-throw images per stone
    maps/        # 34 map backgrounds
  judges/        # Judge character images
  sounds/        # Background music & sfx
```

## Version

`0.3`
