# WindCraft

CustomTkinter Minecraft toolkit. The app keeps its tools embedded in one responsive window.

## Install

```bash
python -m pip install -r requirements.txt
python windcraft.py
```

## Assets

Place the original `assets` folder beside `windcraft.py`. The source archive provided for this revision did not include the binary asset folder, so it is intentionally not replaced with generated placeholders.

Expected artwork and fonts include:

- `assets/background.jpg`, `assets/eye_bg.jpg`, `assets/enchant_order.jpg`, `assets/guide_frame.jpg`
- `assets/logo.png`, `assets/icon.ico`
- `assets/mctitle.ttf`, `assets/mctext.ttf`
- `assets/guide/potions.jpg`, `assets/guide/trades.jpg`, `assets/guide/speedrun.jpg`
- `assets/enchant/book.gif` and item GIFs under `assets/enchant/`
- Optional merge decoration: `assets/enchant/gear.gif` (also checks `gears.gif` and root-level gear/anvil GIFs)

The app loads PNG/GIF alpha as RGBA so transparent pixels remain transparent over the dark UI.

## Notes

- Stronghold capture uses F9 and the `keyboard` package. On some systems it may need elevated permissions.
- The guide viewer starts fitted to the viewport width. Scroll to zoom and drag to pan; the canvas clips the image and constrains panning so blank edges do not appear.
