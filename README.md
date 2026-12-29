# Jingle Clips 🎄 – modular festive headbands

![Jingle Clips cover](images/cover.png)

One headband, 157 toppers and accessories and 39 ready-made looks: 10 for Christmas, from the *Parcel Center Elf* to the *Reindeer*, and 29 for New Year's Eve, from the *2027 garland* to the *Print Shop Elf*. Everything prints **flat**. Every multi-colour plate uses **at most 4 colours**, all switched **by layer height**, so a plate needs only 1–3 filament changes. Toppers clip onto pegs on the headband. You can swap them whenever you like and wear a different look every day of Advent, then keep going until New Year's.

**Configurator:** [`docs/index.html`](docs/index.html). Every look and every single topper has a preview (hover a topper thumbnail to enlarge it). Filter by festivity (all, Christmas or New Year's Eve), pick looks or single toppers and download one ready-to-slice Bambu Studio 3MF with all plates. It also has a headband generator where you place the pegs yourself, plus the fit calibration plate. Once GitHub Pages is enabled, it runs at `https://<user>.github.io/<repo>/`.

---

## How it works

```
 headband ──peg──▶ clip base ──glued──▶ topper
 (green)          (fit-tuned)          (2.5D, colour by height)
```

- **Headband (134 mm inner width):** printed flat in one colour (green for the Christmas looks, black for the New Year's looks). It has 7 pegs (6.3 × 3.72 mm): three on top, two at 45° and one above each ear.
- **Clip base:** a small socket that slides onto a peg. Its clearance is tunable from 0.10 to 0.30 mm; see [fit calibration](#fit-calibration). Each base is printed separately and glued into the slot on the back of the topper. That keeps the tolerance-critical part independent of the topper.
- **Toppers:** flat 2.5D parts. Their colours are stacked by height:

  | Layer height | Colour |
  |---|---|
  | 0–3.2 mm | base colour |
  | to 3.8 mm | colour 2 |
  | to 4.4 mm | colour 3 |
  | to 5.0 mm | colour 4 |
- **Hanging parts** (bell earrings, the magnet snowflake and the XMAS and 2027 garlands) hang on **string** or thread from small holes.

## The 39 looks

### Christmas (01–10)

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

### New Year's Eve (11–39)

![New Year's looks 11–24](images/new-years-looks.png)

![New Year's looks 25–39](images/new-years-looks-2.png)

All of these use a black base, so headband and clip bases print in black. The lettering on the toppers is German.

| # | Look | Toppers |
|---|---|---|
| 11 | New Year's Eve 2027 | Garland arch posts with stars left + right (45° pegs), 2027 garland (string), Champagne bottle and Rocket (ear pegs) |
| 12 | Lead Pouring | Lead spoon sign "EINDEUTIG EIN SCHWAN" (clearly a swan), 2 lead blobs |
| 13 | Chimney Sweep | Top hat, Ladder, Chimney brush |
| 14 | Firecracker Gang | Firecrackers: grin, sleepy, panic |
| 15 | Berliner Roulette | 2 jam Berliners, 1 with mustard |
| 16 | Resolution Bingo | 9 resolution signs, wear any three |
| 17 | Who Am I? | Note holder, 2 question marks |
| 18 | Kiss-O-Meter | Dial with movable needle, 2 hearts |
| 19 | Ring Toss | Pole (on the three top pegs), 3 rings (1, 2 and 3 points) |
| 20 | Loading 2027 | Loading bar "2027 WIRD GELADEN … 99 %" |
| 21 | Low Battery | Battery 2026 (1 %), Lightning bolt, Battery 2027 (100 %) |
| 22 | Print Shop Elf | 3D printer, Filament spool, Spaghetti fail, Elf ears |
| 23 | Party Penguin | Party penguin, Streamers left + right (ear pegs) |
| 24 | New Year's Cat | Tired cat with ice bag, Cat ears left + right |
| 25 | Champagne Shower | Upside-down bottle, 2 arms (ear pegs) with hanging drops (string) |
| 26 | Cheers Duo | For two people: 2 Champagne glasses, 2 heart halves that meet when you stand side by side |
| 27 | Midnight Lights | Traffic light "NOCH NICHT / GLEICH / PROST" with an arrow you move |
| 28 | New Year's Baby | Baby 2027, Old man 2026, Rattle |
| 29 | Fondue Accident | Fondue pot "WER WAR DAS?", Fork with meat, Empty fork |
| 30 | Tipsy Carp | Tipsy carp, Speech bubble HICKS, Coupe glass |
| 31 | Snap Pops | Bag of snap pops, Bursts PENG and PUFF |
| 32 | New Year's Pretzel | Pretzel with bow, 2 clovers |
| 33 | Forecast 2027 | Dial with a spinner and four predictions |
| 34 | Two Truths, One Lie | Number signs 1–3, Sign LÜGE |
| 35 | Party Roles | FOTOGRAF, DJ, SEKTWART, BÖLLERBEAUFTRAGTER, FAHRER, BUFFETWÄCHTER |
| 36 | In Bed by Ten | Nightcap sign "WECKT MICH 2028", Sleepy moon, Zzz |
| 37 | Social Battery | Dial from "PARTY" to "BIN DANN WEG" with movable needle |
| 38 | Countdown | Numbers 10 to 0 |
| 39 | Lucky Pig | Lucky pig with clover, Pig ears, Horseshoe and Toadstool (ear pegs) |

> **Not test-printed yet:** the New Year's parts were checked in the slicer only. They use the same clip-base slot as the Christmas toppers.
>
> **2027 garland:** the string needs about 9 cm between the posts; cut about 20 cm.
>
> **Who Am I?:** the holder takes 51 × 38 mm sticky notes, pushed in from the top. It prints without supports.
>
> **Kiss-O-Meter:** push the needle onto the pin, then glue the cap to the top of the pin only, so the needle can still turn.
>
> **Forecast 2027 and Social Battery:** glue the cap to the top of the pin only, as on the Kiss-O-Meter. The Forecast spinner has a looser hole so that it spins freely.
>
> **Midnight Lights:** push the arrow onto one of the three square pins. Don't glue it.
>
> **Cheers Duo:** needs two headbands. The left half goes on the ear peg on the right (seen from the front), the right half on the partner's opposite ear peg.
>
> **Champagne Shower:** hang each drop on a short piece of string.
>
> **Ring Toss:** the pole sits on the three top pegs (positions 3, 4 and 5) with three clip bases, so it needs the standard 7-peg headband. Push the bases onto the pegs first, then glue the pole on, so everything lines up. Throw gently, and have the wearer close their eyes or wear glasses.

## Print files

All files are Bambu Studio projects. They're set up for a **P1S / X1C with AMS, 0.4 mm nozzle, 0.2 mm layers and PLA**, with the colour changes already entered.

| Folder | What | When |
|---|---|---|
| `print-files/calibration/` | Fit calibration plate: 2 test pegs + 5 clip bases (10–30) | **Print first** |
| `print-files/headband/` | Standard headband with 7 pegs, plus a 5-peg version without pegs 3 and 5 (needed for the banner) | Always (1 per headband) |
| `print-files/looks/` | One file per look, with **all plates** of that look (headband, toppers, clip bases) | Easiest start |
| `print-files/topper-groups/` | Groups A–S: every topper of one colour palette together (group I needs two plates) | Print the whole collection |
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
| I | Black · Gold · White · Red | Champagne bottle, Rocket, Garland arch posts with stars, 2027 garland (hangs), Top hat, Ladder, Chimney brush, 9 resolution signs, Note holder, 2 question marks, Ring toss pole + 3 rings |
| J | Black · Orange · Yellow · White | Lead spoon sign, 2 lead blobs |
| K | Black · Red · White · Gold | 3 firecrackers |
| L | Black · Kraft · White · Yellow | 3 Berliners |
| M | Black · White · Pink · Red | Kiss-O-Meter dial, 2 hearts |
| N | Black · Green · White | Loading bar 2027 |
| O | Black · White · Green · Red | Battery 2026, Battery 2027, Lightning bolt |
| P | Black · White · Gold · Red | 3D printer, Filament spool, Spaghetti fail |
| Q | Black · White · Orange · Red | Party penguin, Streamers left/right |
| R | Black · Orange · White · Pink | Tired cat, Cat ears left/right |
| S | Red | Kiss-O-Meter needle + cap (no clip base) |

The toppers of looks 25–39 are in the look files and in the configurator, but not in the group files yet. The configurator sorts them into the groups above and five new ones: T (Black · Red · Yellow · Green), U (Black · Skin · White · Red), V (Black · Red · White · Yellow), W (Black · Kraft · White · Red) and X (Black · Pink · Skin · Green).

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

The configurator can print toppers at **100 %, 125 % or 150 %**. Only the footprint grows. The layer heights stay the same, so you get no extra filament changes, and the clip-base slot keeps its exact size, so your calibrated fit still works. The banner spans several pegs and stays at 100 %. So do the 2027 garland and its posts, the note holder, all dials and their moving parts, the traffic light, the heart halves, the drops and their arms, and the ring toss parts.

Large toppers on neighbouring pegs can bump into each other. The configurator warns you when that happens in a selected look. The 5-peg headband leaves more room.

## Headband colour

By default the configurator prints the headband in black if you only pick black-based looks or toppers, and in green otherwise. You can also set green or black yourself under **Headband colour**. Clip bases in the same colour go on the headband plate.

## Headband generator

The configurator can build a custom headband:

- Click on the band to add a peg.
- Set its position along the edge, its direction (perpendicular, straight up, sideways or a custom angle up to ±40°) and an optional pedestal. You can also mirror it to the other side.
- Each peg gets the same flat pad as on the standard band, so every single topper fits.
- The NICE/NAUGHTY signs need the top centre peg (0 mm). The banner needs the top centre peg and both 45° pegs, and no pegs at −20 / +20 mm. The ring toss pole needs all three top pegs (−20, 0 and +20 mm).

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
