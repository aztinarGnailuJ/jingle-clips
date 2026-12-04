# Jingle Clips 🎄 – modular festive headbands

![Jingle Clips cover](images/cover.png)

One headband, 45 clip-on toppers and 10 ready-made looks, from the *Parcel Center Elf* to the *Reindeer*. Everything prints **flat**. Every multi-colour plate uses **at most 4 colours**, all switched **by layer height**, so a plate needs only 1–3 filament changes. Toppers clip onto pegs on the headband. You can swap them whenever you like and wear a different look every day of Advent.

**Configurator:** [`docs/index.html`](docs/index.html). Every look and every single topper has a preview (hover a topper thumbnail to enlarge it). Pick looks or single toppers and download one ready-to-slice Bambu Studio 3MF with all plates. It also has a headband generator where you place the pegs yourself, plus the fit calibration plate. Once GitHub Pages is enabled, it runs at `https://<user>.github.io/<repo>/`.

---

## How it works

```
 headband ──peg──▶ clip base ──glued──▶ topper
 (green)          (fit-tuned)          (2.5D, colour by height)
```

- **Headband (134 mm inner width):** printed flat in one colour. It has 7 pegs (6.3 × 3.72 mm): three on top, two at 45° and one above each ear.
- **Clip base:** a small socket that slides onto a peg. Its clearance is tunable from 0.10 to 0.30 mm; see [fit calibration](#fit-calibration). Each base is printed separately and glued into the slot on the back of the topper. That keeps the tolerance-critical part independent of the topper.
- **Toppers:** flat 2.5D parts. Their colours are stacked by height:

  | Layer height | Colour |
  |---|---|
  | 0–3.2 mm | base colour |
  | to 3.8 mm | colour 2 |
  | to 4.4 mm | colour 3 |
  | to 5.0 mm | colour 4 |
- **Hanging parts** (bell earrings, the magnet snowflake and the XMAS garland) hang on **string** or thread from small holes.

## The 10 looks

![All looks](images/all-looks.png)

| # | Look | Toppers |
|---|---|---|
| 01 | Parcel Center Elf | Scanner, Forklift, Delivery drone, Elf ears |
| 02 | Naughty Elf | Sign NAUGHTY, Candy cane, Fragile, Elf ears with hole |
| 03 | Nice Elf | Sign NICE, Holly, Elf hat, Elf ears |
| 04 | Reindeer | Reindeer head, Antler left + right |
| 05 | Gingerbread Bakery | Gingerbread house, Cocoa mug, Christmas stocking |
| 06 | Winter Forest | Christmas tree, Snowman, Star |
| 07 | Mistletoe | Mistletoe rod (string), Holly, Elf ears |
| 08 | Jingle Bell Elf | Elf ears with hole + bell earrings, Elf hat, Bell, Star |
| 09 | Holiday Garland | Garland arch posts left + right (on the 45° pegs), XMAS garland (string), Elf ears |
| 10 | North Pole Logistics | Banner (with pegs on top for more toppers), Elf ears |

> The NICE/NAUGHTY signs sit on the top centre peg only, with one clip base. The banner is glued to three pegs: the top centre one and the two at 45° (positions 2, 4 and 6, counted from the left ear). It needs the **5-peg headband** without pegs 3 and 5, which is already included in the North Pole Logistics file. The configurator switches to it automatically.
>
> The pegs on top of the banner float slightly above the bed, so the banner is set to print with tree supports (build plate only). Keep that setting when you re-slice.

## Print files

All files are Bambu Studio projects. They're set up for a **P1S / X1C with AMS, 0.4 mm nozzle, 0.2 mm layers and PLA**, with the colour changes already entered.

| Folder | What | When |
|---|---|---|
| `print-files/calibration/` | Fit calibration plate: 2 test pegs + 5 clip bases (10–30) | **Print first** |
| `print-files/headband/` | Standard headband with 7 pegs, plus a 5-peg version without pegs 3 and 5 (needed for the banner) | Always (1 per headband) |
| `print-files/looks/` | One file per look, with **all plates** of that look (headband, toppers, clip bases) | Easiest start |
| `print-files/topper-groups/` | Groups A–H: every topper of one colour palette on one plate | Print the whole collection |
| `print-files/clip-bases/` | Matching clip bases for each group, in the group's base colour | With the topper groups |

### Fixed filament numbers

Every file uses the same filament list. Each plate uses at most four of them, and the plate name tells you which ones and in what order (e.g. `F toppers: 4 Gold → 2 Red → 8 Yellow`).

| # | Colour | # | Colour |
|---|---|---|---|
| 1 | Green | 7 | Kraft (light brown) |
| 2 | Red | 8 | Yellow |
| 3 | White | 9 | Orange |
| 4 | Gold | 10 | Skin |
| 5 | Black | 11 | Pink |
| 6 | Brown | | |

In Bambu Studio, map those 2–4 filaments to your AMS slots before slicing a plate.

### Topper groups

| Group | Palette (base first) | Toppers |
|---|---|---|
| A | Green · Red · White · Gold | Christmas tree, Holly, Elf hat, Sign NICE, Advent door 24 |
| B | Red · White · Black · Gold | Candy cane, Christmas stocking, Cocoa mug, Sign NAUGHTY, Fragile, Boots in chimney, Candle, Gift box, Nutcracker |
| C | Brown · White · Red · Green | Gingerbread house, Reindeer head, Antler left/right, Checklist |
| D | Kraft · Red · Black · Yellow | Parcel stack, Conveyor belt, Pneumatic tube, Delivery drone, Forklift, Sleigh, Arrow UP (upside down), Scanner, Wish list, Banner, Delivery reindeer |
| E | White · Black · Red · Orange | Snowman, Magnet snowflake (hangs) |
| F | Gold · Red · White · Yellow | Star, Bell, Christmas bauble (clip-on and hanging) |
| G | Skin · Pink | Elf ears left/right, with or without hole |
| H | Green · Red · White · Gold | Mistletoe rod, Bell earrings (hang), Garland arch post left, Garland arch post right, XMAS garland (hangs) |

## Fit calibration

Printers differ, so print `00_Fit_Calibration_Plate.3mf` first (single colour, small).

1. Slide each clip base (labelled 10, 15, 20, 25, 30 = clearance in 1/100 mm per side) onto a test peg.
2. Pick the one that slides on with a bit of force and doesn't fall off when you shake it. Between two sizes, take the tighter one.
3. Choose that number under **Clip base fit** in the configurator. Every clip base it generates will then use that clearance.

The ready-made files use **20**. That value was tested on a Bambu P1S with PLA: 15 was too tight and 25 too loose.

## Assembly

1. Glue a clip base into the slot on the back of each topper (superglue or 2K epoxy). Make sure the socket opening points down, towards the headband.
2. Let it cure, then push the toppers onto the pegs.
3. Thread string or thin thread through the holes for the hanging parts.

**You'll also need:** superglue or epoxy, and thin string or thread for the hanging parts (about 30 cm).

## Topper size

The configurator can print toppers at **100 %, 125 % or 150 %**. Only the footprint grows. The layer heights stay the same, so you get no extra filament changes, and the clip-base slot keeps its exact size, so your calibrated fit still works. The banner spans several pegs and stays at 100 %.

Large toppers on neighbouring pegs can bump into each other. The configurator warns you when that happens in a selected look. The 5-peg headband leaves more room.

## Headband generator

The configurator can build a custom headband:

- Click on the band to add a peg.
- Set its position along the edge, its direction (perpendicular, straight up, sideways or a custom angle up to ±40°) and an optional pedestal. You can also mirror it to the other side.
- Each peg gets the same flat pad as on the standard band, so every single topper fits.
- The NICE/NAUGHTY signs need the top centre peg (0 mm). The banner needs the top centre peg and both 45° pegs, and no pegs at −20 / +20 mm.

## Repository layout

```
docs/index.html        configurator (self-contained, works offline; GitHub Pages root)
print-files/           Bambu Studio 3MF projects (see table above)
images/                renders for the README / MakerWorld listing
source/blender/        Blender working file + generator scripts (German identifiers)
```

## License

[CC BY-NC 4.0](LICENSE.md): print it, share it, remix it, just don't sell it.

Headbands are basically all the same, and so are simple pegs. If yours look like these, no hard feelings.
