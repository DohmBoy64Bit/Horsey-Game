# Horsey Game Data File Formats

## Overview
All data files are located in `data/` directory. Format: XML (except `horsey.tmx` which is Tiled TMX). Sprite sheets are PNG images referenced by TextureAtlas XMLs.

## 1. terrain.xml
- **Root**: `<TextureAtlas>`
- **Child elements**: `<sprite>` with attributes:
  - `n`: sprite name (e.g., Plain, GrassLand, BogLand, Water, Mountain, etc.)
  - `x`, `y`: position in `terrain.png` sprite sheet
  - `w`, `h`: width/height (most 32x32)
  - `c`: optional frame count (e.g., Plain c="4", Road c="8")
- **Purpose**: Defines terrain tile sprites for the map.
- **Tile mapping**: Maps sprite names to locations on `terrain.png`. Used by Tiled tileset `terrain.tsx` (referenced in `horsey.tmx`).

## 2. locs.xml
- **Root**: `<TextureAtlas>`
- **Child elements**: `<sprite>` with same attributes as terrain.xml.
- **Sprite names**: Location buildings (LocStable, LocTrack, LocSweetie, LocCrispr, LocGlue, LocCircus, etc.) plus markers (MarkStart, MarkHerd) and alternate versions (LocPaddockB, etc.).
- **Purpose**: Defines location structure sprites on `locs.png`.

## 3. veg.xml
- **Root**: `<TextureAtlas>`
- **Child elements**: `<sprite>` with same attributes.
- **Sprite names**: Vegetation types (Grass, Reeds, Acacia, Apple, Palm, Cactus, NGrass).
- **Purpose**: Defines vegetation sprites on `veg.png`.

## 4. sound.xml
- **Root**: `<Sounds>`
- **Child elements**: `<music>` and `<sound>` with attributes:
  - `n`: sound event name (e.g., World, Sweetie, Betting, Racing, etc.)
  - `f`: audio file path (`.ogg` or `.wav`)
  - `vol`: volume (optional, default 100)
  - `pitch`, `pitchlow`, `pitchhigh`: pitch control (optional)
- **Sections**: Location sounds (World, Race Track, Stables, Circus, CRISPR, Glue Factory, Lasso Mart, Car Lot, Biohacker, Sumo, Saloon, Tent, Power Plant, Abandoned Track), Object sounds, Truck sounds, Animal sounds (Horse, SmartHorse, Dumb Human, SmartHuman, Other Animals: Moose, Car, Tiger, Alligator, Dino, Cow, Giraffe, Rabbit, Insect, Leprechaun, Dog, Duck, Fish).
- **Purpose**: Maps in-game events to audio assets.

## 5. sprites.xml
- **Root**: `<TextureAtlas>`
- **Child elements**: `<sprite>` with attributes (n, x, y, w, h, hx, hy).
  - `hx`, `hy`: optional hot-spot/pivot points (e.g., for cursors, items).
- **Sprite categories**: Cursors (Pause, Pointer, GrabHand, etc.), Items (Hay, Bale, Apple, Beer, Hotsauce, Plutonium, Bones, Carcass, Dung, Trophy, Vial, Diskette, Briefcase, etc.), Clothing (BowTie, Toque, Glasses, etc.), Vehicle parts (JetEngine, Balloon, Rollerblades, Stilts, etc.), UI elements (InvTab, Chromo, Helix, etc.), Map icons (FinishPost, GrandStand, Furlong markers), Race elements (PrizeBox, WinningTicket, KO, Draw), etc.
- **Purpose**: Main sprite atlas for UI, items, characters, and effects. Uses `sprites.png`.

## 6. pop.xml
- **Root**: `<pops>`
- **Child elements**: `<pop>` with `name` attribute (default, scratch, fest horse, craz horse, impala, alligator, giraffe, rabbit, duck).
- **Structure**: Each `<pop>` contains multiple `<gene>` elements with attributes:
  - `name`: gene name (matches `genes.xml`)
  - `p0`, `p1`, `p2`, `p3`: gene parameter overrides (values 0-20 typical)
- **Purpose**: Defines population variants with default gene values. The "default" pop is the base; others are variants with modified gene parameters.

## 7. furniture.xml
- **Root**: `<TextureAtlas>`
- **Child elements**: `<sprite>` with attributes (n, x, y, w, h, hx, hy).
- **Sprite categories**: Location interiors (Bar, TV, BeergSign, BeergTap, SumoRing, Gong, Dealer, HorseMart, AcresStable, HutchHouse, Gallery, Crispr apparatus, GunRack, ToolRack, FenceRack, ChartTable, Tent, Circus structures, Garage, etc.
- **Purpose**: Sprite atlas for location-specific furniture and structures. Uses `furniture.png`.

## 8. genes.xml
- **Root**: `<exp>` (expression? experimental?)
- **Child elements**: `<gene>` with attributes:
  - `name`: gene identifier (matches pop.xml gene names)
  - `m`: mutation rate? (value 50-100)
  - `s`: scaling? (usually 100)
  - `g0`, `g1`, `g2`, `g3`: gene expression values (can be negative)
  - `n`: nucleotide sequence? (4-letter string like ATGC, GCAT, etc.)
- **Gene categories** (observed):
  - Body: SIZE, ASPECT, SKINNY, BONES, CHEST_BIG, etc.
  - Limbs: LEG_*, ARM_*, NECK_*, etc.
  - Head: HEAD_*, EYE_*, EAR_*, MOUTH_*, NOSE_*, etc.
  - Antlers: ANTLER_*, HAT_* (hat antlers?)
  - Coloration: BASE_*, ALT_*, SKIN_HUE, etc.
  - Patterns: PAT_*, AGOUTI, etc.
  - Behavior: BRAIN_SPASTIC, HIGH_INTELLECT, TAIL_WAG, LIMP, NARCOLEPSY, etc.
  - Reproduction: LITTER_SIZE, OLD_AGE, etc.
- **Purpose**: Defines gene parameters for horse generation.

## 9. horsey.tmx (Tiled Map)
- **Format**: Tiled TMX (XML)
- **Map properties**:
  - Orientation: orthogonal
  - Size: 400x225 tiles
  - Tile size: 32x32 pixels
  - Infinite: false (finite map)
- **Tilesets**:
  - `terrain.tsx` firstgid="1" (references terrain sprites)
  - `locs.tsx` firstgid="97" (references location sprites)
- **Layers**: One tile layer named "Tiles" with CSV-encoded tile IDs.
  - Tile ID 0 = empty? (but map uses 1-based? Actually tile IDs start at 1. The CSV contains values: 9, 69, 67, 68, 1, 5, etc.)
  - Observations: Large areas of 9 (likely Plain/Grass), 69 (likely GrassLand), with border tiles 67/68 (transitions). Location tiles appear as clusters of IDs ≥97.
- **Purpose**: Main game world map.

## Data Dependencies
- `terrain.xml` + `terrain.png` → `terrain.tsx` → `horsey.tmx`
- `locs.xml` + `locs.png` → `locs.tsx` → `horsey.tmx`
- `veg.xml` + `veg.png` → vegetation rendering
- `sprites.xml` + `sprites.png` → UI, items, characters
- `furniture.xml` + `furniture.png` → location interiors
- `genes.xml` + `pop.xml` → horse generation
- `sound.xml` + audio files → sound events

## Next Steps
1. Map tile IDs in `horsey.tmx` to sprite names in `terrain.xml` and `locs.xml`.
2. Parse `pop.xml` variants to understand gene override ranges.
3. Create Python parsers for each XML format to support mod tool.
