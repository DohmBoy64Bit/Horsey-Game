# Horsey Game Reverse Engineering Progress
## Phase 1: Initial Reconnaissance
### 1.1 Game File Inventory
- Root directory files: [RE_Tools/analysis/file_inventory_root.txt](RE_Tools/analysis/file_inventory_root.txt)
  - Executable: Horsey.exe (3,433,984 bytes)
  - Steam integration: steam_api64.dll, steamclient*.dll, steam_appid.txt
  - Loader config: ColdClientLoader.ini
- Data directory files: [RE_Tools/analysis/file_inventory_data.txt](RE_Tools/analysis/file_inventory_data.txt)
  - Map: horsey.tmx (Tiled map format, 190KB)
  - Sprite sheets: sprites.png, terrain.png, furniture.png, locs.png, etc.
  - XML data: sprites.xml, furniture.xml, genes.xml, pop.xml, sound.xml, terrain.xml, locs.xml, veg.xml
  - Fonts: .crf (custom font format?) + .png preview: capy_bold.crf, habit_*.crf, quip.crf, snuggle.crf, virtue_narrow_bold.crf, n64.fnt
  - Other: genes.dat (binary?), names.txt (66KB list), bubbletime.txt, classified.txt, picory.txt, softsquare.txt

### 1.2 PE Analysis (pe_recon.py)
Run `python RE_Tools\tools\scripts\pe_recon.py "Horsey.exe"` from the game root directory
- Compiler: MSVC (linker version 14.44), Rich header present
- Compile timestamp: 1776449576 (UTC)
- Packing status: Not packed (entropy all sections <7.0)
- Image Base: 0x140000000
- Entry Point RVA: 0x21ee80 (verified in x64dbg 2026-04-30)
- Entry disassembly:
  ```
  0x140021ee80: SUB RSP,0x28
  0x140021ee84: CALL FUN_14021f260 (init function)
  0x140021ee89: ADD RSP,0x28
  0x140021ee8d: JMP FUN_14021ed0c (main)
  ```
- Init function `FUN_14021f260`: Compiler-generated (MSVC CRT) seeding global state `DAT_14030e240` using system time, thread/process IDs, performance counter. Sets `DAT_14030e280 = ~DAT_14030e240`. Not game logic.
- Sections: .text (code), .rdata (ro-data), .data (rw-data), .pdata (exception info), .fptable (function pointer table?), .rsrc (resources), .reloc
- Imports: KERNEL32, USER32, COMDLG32, steam_api64 (Steam integration), OPENGL32 (OpenGL rendering), WINMM (audio), GDI32, ADVAPI32, SHELL32, ole32, OLEAUT32, IMM32, SETUPAPI, VERSION
- Exports: Over 800 SDL2 functions (SDL_*). Game likely uses SDL2 for windowing/input, statically linked or exported for modding.

### 1.3 x64dbg Static Analysis Steps
1. Open x64dbg -> File -> Open -> Select `Horsey.exe` (do not run/attach yet)
2. Confirm Entry Point RVA matches PE analysis output (0x21ee80)
3. View -> Memory Map: Verify sections match PE sections (should see .text, .rdata, .data, .pdata, .fptable, .rsrc, .reloc)
4. View -> Strings: Dump to `RE_Tools/analysis/x64dbg_strings.txt`
   - Look for engine strings: "SDL", "OpenGL", "glGenTextures", "Steam", "Tiled", "Horsey", etc.
   - Look for error/debug strings that may reveal internal function names.
5. Search for references to data files: "horsey.tmx", "sprites.xml", "genes.xml", etc.

### 1.4 Notable Findings
- **Engine**: Custom engine using SDL2 (windowing/input/audio) + OpenGL for rendering. Evidence: 800+ SDL2 exports, OpenGL32 imports.
- **Map format**: Tiled TMX (horsey.tmx). Suggests map editor could leverage Tiled's spec. 
- **Data serialization**: XML for sprites, furniture, genes, population, sound, terrain, vegetation, locations. Binary .dat for genes? (genes.dat + genes.xml both exist). 
- **Font format**: Custom .crf files (likely bitmap font metrics) with PNG previews. 
- **Steam integration**: Uses steam_api64.dll, includes steamclient loaders. 
- **No packing**: Low entropy sections, straightforward static analysis. 

### 1.5 Data File Analysis (Parsed 2026-04-30)
See [DataFileFormats.md](RE_Tools/docs/DataFileFormats.md) for full details. 

**Key discoveries**:
1. **TextureAtlas XMLs** (terrain.xml, locs.xml, veg.xml, sprites.xml, furniture.xml): Define sprite coordinates on PNG sheets. Attributes: n (name), x, y, w, h, c (frame count), hx/hy (hotspot). Used by Tiled tilesets. 
2. **genes.xml**: Defines 240 genes with parameters: m (mutation rate 50-100), s (scale, usually 100), g0-g3 (expression values), n (4-letter nucleotide sequence). Gene categories: body, limbs, head, antlers, coloration, patterns, behavior, reproduction. 
3. **pop.xml**: Defines 23 population variants (default + 22 others: scratch, fest horse, crazy horse, impala, alligator, giraffe, rabbit, duck, dino, centipede, tiger, moose, dachshund, bear, cow, human, car, appletree, yeast, hay, fish, helix, freak). Each overrides a subset of gene parameters (p0-p3 values 0-20). 
4. **sound.xml**: Maps 400+ sound events to audio files (.ogg/.wav). Has location-specific music/sounds, object sounds, truck sounds, animal sounds (horse, human, other species). Supports volume/pitch variation. 
5. **horsey.tmx**: 400x225 orthogonal map, 32x32 tiles. Two tilesets: terrain (GID 1) and locations (GID 97). CSV tile data uses IDs: 9=Plain?, 69=GrassLand?, 67/68=transitions, 1=Water?, 5=Mountain?, etc. Needs mapping to terrain.xml sprite names. 

### 1.6 Entry Point & Startup Analysis (x64dbg 2026-04-30)
- **Entry**: `0x140021ee80` → calls `FUN_14021f260` (CRT init seeding global `DAT_14030e240`), then jumps to `FUN_14021ed0c`. 
- **FUN_14021ed0c** (CRT startup → game main):
  - Calls `FUN_14021e5e4(1)` (maybe SDL init check?)
  - Initializes globals via `FUN_14023fed0`/`FUN_14023fe98` (likely sets up SDL or game subsystems). 
  - Retrieves function pointers via `FUN_14021f350()` and `FUN_14021f358()` (likely pointers to exported SDL functions or game main). 
  - Eventually calls `(*pcVar1)()` via `swi(3)` — this is probably the game's main loop. 
- **Dynamic analysis pending**: User running x64dbg breakpoints on SDL_Init, SDL_CreateWindow, SDL_GL_SwapWindow, glClear, glDrawElements. 

### 1.7 Data File Parsers (2026-04-30)
See [DataFileFormats.md](RE_Tools/docs/DataFileFormats.md) for full details. 

**Parsers written** (in `RE_Tools/tools/parsers/`):
- `texture_atlas.py`: Parses TextureAtlas XMLs (terrain.xml, locs.xml, veg.xml, sprites.xml, furniture.xml). Returns list of Sprite objects with name, x, y, w, h, frame_count, hotspot. 
- `genes.py`: Parses genes.xml → GeneDefinition objects (name, mutation_rate, scale, values g0-g3, nucleotide). Also parsers pop.xml → PopulationVariant objects (name, gene overrides p0-p3). Found 23 population variants. 
- `sound.py`: Parses sound.xml → SoundEvent objects (music/sound, name, file, volume, pitch). Found 23 music events, 476 sound events. 
- `tiled_map.py`: Parses horsey.tmx → TiledMap object. Map size 400x225 tiles, tile size 32x32. Two tilesets: terrain (GID 1, source terrain.tsx), locations (GID 97, source locs.tsx). One layer "Tiles" with CSV tile data. Unique tile IDs observed: 1,2,5,6,7,8,9,10,11,12,13,16,17,18,19,21,22,25,26,27... (needs mapping to terrain.xml sprite names). 

**Testing**: All parsers tested and working (except tilied_map CSV parsing may need validation). 

### 1.8 Map Tile ID Mapping & Visualization (2026-04-30)
- Tile IDs in horsey.tmx: map to terrain.xml sprite indices. 
- **Mapping validated**: Map dump script (`map_dump.py`) works. Output saved to `RE_Tools/analysis/map_full_dump.txt`.  
  - Tile ID 9 → sprite "Stump" (matches terrain.xml order: 9th sprite).  
  - Tile ID 68 → likely "Mountain" (terrain.xml sprite at index 14? Need exact mapping).  
  - Location tiles start at GID 97 (from locs.xml sprites, 34 sprites). Tile IDs 97-130 are location sprites (e.g., "LocStable", "LocTrack").  
- **Map dump output**: Shows first 20 rows x 30 cols with abbreviated sprite names (e.g., "Stu" for Stump, "T68" for unknown terrain tile ID 68). Confirms parsing works.  
- **Full map**: Script currently truncated. Could extend to dump full 400x225 grid to PNG or text file for editor foundation. 

### 1.9 Parser Scripts Status (2026-04-30)
- **Working parsers** (in `RE_Tools/tools/parsers/`):
  - `texture_atlas.py`: parses TextureAtlas XMLs → list of Sprite objects. 
  - `genes.py`: parses genes.xml → GeneDefinition; pop.xml → PopulationVariant (23 variants found). 
  - `sound.py`: parses sound.xml → SoundEvent (23 music, 476 sound events). 
  - `tiled_map.py`: parses horsey.tmx → TiledMap object (CSV layer data). 
- **Utility**: `paths.py` in `core\` locates game data directory. 
- **Scripts** (in `tools\scripts\`):
  - `map_dump.py`: dumps map as text using sprite names (output saved to analysis\map_full_dump.txt). 
  - `scan_tiles.py`: template for pymem scanning of map tile array. 
  - `memory_dump.py`: template for generic memory dumping. 

### 1.10 Dynamic Analysis Progress (x64dbg 2026-04-30)
- **Entry**: `0x140021ee80` -> `FUN_14021f260` (CRT init) -> `FUN_14021ed0c` (main). 
- **FUN_14021ed0c**:
  - Loads function pointers via `FUN_14021f350()` and `FUN_14021f358()`. 
  - Calls `(*pcVar1)()` via `swi(3)` — this is the main loop (likely calls SDL_GL_SwapWindow). 
- **Breakpoints set**: SDL_Init, SDL_CreateWindow, SDL_GL_SwapWindow, SDL_PollEvent. 
- **Next steps**:
  1. Run (F9) and capture SDL call sequence. Note arguments in registers. 
  2. When SDL_GL_SwapWindow hits, check call stack to identify main loop function. 
  3. Step through main loop to see pattern: poll input -> update -> render -> swap. 
  4. Dump strings: View -> Strings, save to `analysis\x64dbg_strings.txt`. 
  5. Note any notable strings: "horsey.tmx", "data/", "SDL", "OpenGL", etc. 

### 1.11 Map Tile Mapping Confirmed
- Map dump shows tile IDs map to terrain.xml sprite indices. 
- First row (y=0) is all tile ID 9 ("Stump" in terrain.xml, index 9). 
- Second row likely tile ID 9 as well (as observed). 
- Transition tiles around edges: IDs 68, 67, 66 appear (likely "GrassLand" borders?). 
- Location tiles start at GID 97 (loc,s.xml sprites). Map dump shows "Loc..." abbreviated names at appropriate positions. 

### 1.12 Memory Reading Infrastructure (2026-04-30)
- **Module created**: `RE_Tools\tools\core\memory.py` provides:
  - `HorseyMemory` class: attach by PID or process name. 
  - Methods: `read_bytes`, `read_int32`, `read_string`, `scan_pattern`, `scan_for_tile_array`, `dump_region`. 
- **Script templates**: `scan_tiles.py`, `memory_dump.py` in `tools\scripts\`. 
- **Plan**: After dynamic analysis identifies main loop, use pymem to:
  1. Locate map tile array in memory (pattern: first row all 9's, 400 ints = 1600 bytes). 
  2. Identify horse entity structure (using genes.xml/pop.xml: each gene override is an int parameter p0-p3). 
  3. Trace rendering: find OpenGL buffer objects (VBOs, textures) via `glGenBuffers`, `glTexImage2D` breakpoints. 

## Phase 2: Dynamic Analysis (In Progress)
### 2.1 SDL/OpenGL Call Tracing (2026-04-30)
- **Status**: Breakpoint hit: `SDL_Init` at `0x140021ee84` after call from `FUN_14021ed0c`. 
- **Registers**: 
  - RAX = 0x20AF0D60000 (pointer to structure?) 
  - RBX = 0x20AF0D60000 
  - RCX = 0x400020 (value 0x400020 = 4194336 decimal?) 
  - RDX = 0x2AF0D60000 
- **Analysis**: The argument to SDL_Init is a pointer (0x20AF0D60000). Possibly a structure with subsystem flags. Need to dump memory at that address to see flags. 
- **Next steps**: 
  1. Dump memory at RAX using `db RAX` or `dump RAX` in x64dbg. 
  2. Continue (F9) to see if `SDL_CreateWindow` hits next. Check its arguments (title, x,y,w,h,flags). 
  3. Continue until `SDL_GL_SwapWindow` hits - that's the main loop. 
  4. Dump strings: View → Strings, save to `analysis\x64dbg_strings.txt`. 
- **Main loop**: `FUN_14021ed0c` eventually calls `(*pcVar1)()` via `swi(3)`. This is likely the game's main loop function. 

**Update**: User reports breakpoint at `gl_swapwindow` (probably `SDL_GL_SwapWindow`). The function `FUN_14021ed0c` is the CRT startup that calls the real main loop. The `swi(3)` call retrieves a function pointer (likely game's main). The main loop likely polls events, updates game state, renders, and swaps buffers.

### 2.2 String Dump Analysis (2026-04-30)
- **File**: `RE_Tools/analysis/x64dbg_strings.csv` (dumped from x64dbg)
- **Key Discoveries**:
  - **Box2D Physics Engine**: Game uses Box2D 2.2 (source paths: `C:\dev\Box2d2\Box2D\`). Physics components: `b2World`, `b2Body`, `b2Fixture`, `b2Joint`, `b2DynamicTree`, `b2Island`, collision shapes (polygon, chain).
  - **Game Items**: Edible/placeable items: Hay, Apple, Beer, HotSauce, Plutonium, Fossil, Carcass, Dung, Meat. Trophies: standard, champion. Equipment: BallAndChain, Rocket, Jet engine, Balloon, Stilts, ClownNose, RamBar, RacingStripes, SuspensionLift.
  - **Clothing/Accessories**: Sneakers, Bow tie, Cravat, Top hat, Toque, Glasses, Sunglasses, Cowboy boots (normal, great), Ribbons (pink, yellow, orange, green), Vial, Card (V.I.P.), Briefcase, Treasure chest, Floppy disk, Cactus, Flowers, Vase.
  - **Nucleotide System**: GATC bases (Guanine, Adenine, Thymine, Cytosine) mapping to genes.xml 4-letter nucleotide sequences.
  - **Clothing System**: "Clothing" string references confirm an equipment/accessory system for horses.

### 2.3 Main Loop & Call Stack Analysis (2026-04-30)
- **Call stack from SDL_GL_SwapWindow breakpoint**:
  - Main thread call chain (most recent to oldest):
    1. `SDL_GL_SwapWindow` (in-memory: 0x7FF7C3FC38D0, RVA: 0x1238D0) → returns to RenderFrame + 0xA05
    2. RenderFrame (in-memory: 0x7FF7C3F5E0F0, RVA: 0x11E0F0) → returns to main loop (in-memory: 0x7FF7C40BEE12, RVA: 0x21EE12)
    3. Main loop → `kernel32.BaseThreadInitThunk` → `ntdll.RtlUserThreadStart`
- **Call stack from SDL_PollEvent breakpoint**:
  - `SDL_PollEvent` (in-memory: 0x7FF7C3FC53B0, RVA: 0x1253B0) → called from RenderFrame + 0x99F
  - Confirms RenderFrame handles input, rendering, and buffer swap per frame
- **Key addresses confirmed**:
  - Loaded image base: 0x7FF7C3EA0000 (ASLR shifted from PE preferred base 0x140000000)
  - Main loop RVA: 0x21EE12 (inside `FUN_14021ed0c` main function at RVA 0x21ED0C)
  - RenderFrame function RVA: 0x11E0F0 (handles per-frame input/render/swap)
  - Call to RenderFrame from main loop: in-memory 0x7FF7C40BEE0D (5-byte `call` instruction, 5 bytes before main loop address)
- **Breakpoint note**: Main loop address 0x7FF7C40BEE12 is the return address after RenderFrame finishes. To hit per frame, set breakpoint on RenderFrame entry (0x7FF7C3F5E0F0) or the `call RenderFrame` instruction (0x7FF7C40BEE0D).
- **Additional threads identified**:
  - SDL Audio (SDLAudioP2): Handles SDL audio events
  - CuteSoundThread: Custom audio thread (sleeps via `NtDelayExecution`)
  - 6+ worker threads: Waiting via `NtWaitForWorkViaWorkerFactory`
  - AMD driver threads: atio6axx-related threads

### 2.4 Box2D Physics Engine Discovery (2026-04-30)
- **Source paths in strings**: `C:\dev\Box2d2\Box2D\` indicates Box2D 2.2.x was used during development.
- **Key physics components referenced**:
  - World management: `b2World.cpp` (locking, body/joint counts)
  - Bodies: `b2Body.cpp` (position, velocity, damping validation)
  - Fixtures: `b2Fixture.cpp` (proxy management)
  - Shapes: `b2PolygonShape.cpp`, `b2ChainShape.cpp` (vertex validation, area calculations)
  - Joints: `b2PulleyJoint.cpp`
  - Collision: `b2DynamicTree.cpp` (proxy ID validation, leaf checks)
  - Island: `b2Island.h` (body/contact/joint capacity management)
  - Memory: `b2BlockAllocator.cpp`, `b2StackAllocator.cpp` (block size validation)
  - Math: `b2Math.h` (alpha validation)
- **Implications for RE**:
  - Horse entities likely use `b2Body` with dynamic body type (`b2_dynamicBody`).
  - Collision detection uses `b2Fixture` attached to bodies.
  - Map terrain likely uses static `b2Body` with chain or polygon shapes.
  - To find horse entities in memory: look for `b2Body` objects with dynamic type, followed by position (x,y), velocity (vx,vy), angular velocity.

### 2.2 String Dump Full Analysis (2026-04-30)
- **Source**: `RE_Tools/analysis/x64dbg_strings.csv` (3186+ lines, complete dump from x64dbg)
- **Engine Libraries**:
  - **Box2D 2.2**: Physics engine (`C:\dev\Box2d2\Box2D\`). Components: b2World, b2Body, b2Fixture, b2Joint (Gear/Revolute/Prismatic), b2DynamicTree, b2Island, b2PolygonShape, b2ChainShape, b2CircleContact, b2EdgeAndCircleContact, etc.
  - **TinyXML**: XML parser (`C:\dev\tinyxml\tinyxml.cpp`, tinyxmlparser.cpp, tinyxml.h). Used for all game XML files.
  - **CuteSound**: Custom audio engine (`CuteSoundThread`). Supports Ogg Vorbis (`vorbis`). Error codes: `CUTE_SOUND_ERROR_*`. Uses `sound.xml`.
  - **Steam API**: `STEAMUSERSTATS_INTERFACE_VERSION013`, achievement system ("Cheevo %s not found!", "got cheevo: %s").
  - **STB Image**: `stb_image_write.h` for saving screenshots (format: 32-bit RGBE).

- **Game World: De Horsey Island**:
  - Named after Admiral Sir Algernon Frederick Rous de Horsey (Royal Navy, aide-de-camp to Queen Victoria).
  - Locations: Old Abandoned Track, O'er Yonder Acres, HermitCave, Power Plant (Nuclear), CRISPR Lab (Dr. Crispin), Clide's Rides/CarLot, Saloon/Bar, Paddock, Track, Sumo Ring, Lasso-Mart, Junk Shop (debug), Gallery, Biohacker, The Circus, Bubber's Hutch, VIP Lounge, News Top, Zoologist.
  - Map: 400x225 tiles, terrain.xml sprites, horsey.tmx (Tiled format).

- **Characters**:
  - **Justin Smith**: Game creator (cameo: "Hi, I'm actually Justin Smith, the creator of this game.")
  - **Dr. Crispin**: Geneticist at CRISPR Lab ("I'm a geneticist", explains double helix, 99% gene similarity).
  - **Clarence**: Dead champion horse ("Clarence is dead now", "That was the tourament Clarence won").
  - **Sweetie**: Horse name (referenced in menus).
  - **Bubber**: Hutch owner ("Bubber's Hutch").
  - **Arlo**: Jockey ("The Jockey Club").
  - **Algernon De Horsey**: Namesake admiral.

- **Core Systems**:
  1. **Horse Population**: Wild + domestic horses. Goals: (1) Population to X, (2) Genetic diversity to Y%. "Genetic Tokyo Drift" (genetic drift). Gene pool diversity tracking.
  2. **Genetics**: 240 genes (genes.xml), 4-letter nucleotide sequences (GATC). Gene Drive, DNA sampling (SampleDNA), extraction (StartDNAExtract), copy/paste to clipboard. 23 population variants (pop.xml): crazy horse, human, giraffe, rabbit, impala, alligator, dino, centipede, tiger, moose, dachshund, bear, cow, car, appletree, yeast, hay, fish, freak.
  3. **Racing**: Champion/normal/sumo races. Positions: 1st/2nd/3rd. Entry fees, betting system (bet on horses), race UI ("OnYourMark", "RaceGetSet", "RaceGo", "Racing", "CrossFinishLine", "WonRace"). Simulated races ("SimStartRace", "SimHorseFinished").
  4. **Items**: 50+ items in categories:
     - **Edible**: Hay, Apple, Beer, HotSauce, Plutonium, Fossil, Carcass, Dung, Meat.
     - **Tools**: Lasso (catch horses), Shovel (dig), Treasure map, LetterG, GifLand, Cannon, Sack, Dung cart.
     - **Equipment**: BallAndChain, Rocket, Jet engine, Balloon, Stilts, ClownNose, RamBar, RacingStripe, SuspensionLift, Vial.
     - **Clothing**: Sneakers, Bow tie, Cravat, Top hat, Toque, Glasses, Sunglasses, Cowboy boots (3 variants), Ribbons (pink/yellow/orange/green).
     - **Containers**: Briefcase, Treasure chest, Floppy disk, Card (V.I.P.).
  5. **Economy**: Money system ($100 retirement, $10 freak show, betting, shop items). Shop: Lasso-Mart (debug), Clide's Rides (cars).
  6. **UI/Settings**: Continue, Reset Game, Game Info, Save & Exit, Betting Mode, Sound, Music, Screen size, fullscreen, vsync, winx/winy/winw (window sizes), hidpi, settings.xml, debug mode, demo mode, seed, autosave/autoload, log_world/log_stables/log_races.
  7. **Save System**: `save%d.dat`, `settings.xml`, `genes.dat`, `genes.xml`, `pop.xml`, `horsey.tmx`. Font files: `.crf` (habit_mono.crf, snuggle.crf, etc.). Images: `.png`/`.jpg` (sprites.png, terrain.png, etc.). Screenshots: `capture\%dx-%04d.png`.

- **Audio**:
  - Thread: `CuteSoundThread` (custom engine, not SDL_mixer).
  - Formats: `.wav` (Animal_HorseMike1.wav), `.ogg` (Vorbis).
  - Config: `sound.xml` (23 music + 476 sound events).
  - Errors: `CUTE_SOUND_ERROR_*` (file not found, invalid sound, HWND null, etc.).

### 2.5 Game Items & Systems (2026-04-30)
- **Item categories from strings**:
  1. **Edible**: Hay, Apple, Beer, HotSauce, Plutonium, Fossil, Meat, Carcass, Dung (possibly affects horse stats).
  2. **Equipment**: BallAndChain, Rocket, Jet engine, Balloon, Stilts, ClownNose, RamBar, RacingStripes, SuspensionLift.
  3. **Clothing/Accessories**: Sneakers, Bow tie, Cravat, Top hat, Toque, Glasses, Sunglasses, Cowboy boots (3 variants), Ribbons (4 colors), Vial, Card (V.I.P.), Briefcase, Treasure chest, Floppy disk, Cactus, Flowers, Vase.
  4. **Trophies**: Standard Trophy, Champion Trophy, Crown.
- **Genetics System**: GATC nucleotide bases confirm gene definition system from genes.xml (240 genes with 4-letter sequences).
- **Implications**:
  - Items likely have a common base structure (maybe `Item` class) with type, position, possibly physics body.
  - Clothing items may attach to horses (sprite overlay + stat modifiers).
  - Need to locate item array in memory (scan for item name strings or known item counts).

## Phase 3: Memory Mapping (Pending)
### 3.1 Map Tile Array Localization
- Use pymem to attach to running Horsey.exe process after map is loaded. 
- Scan for tile array pattern: first row all 9's (400 consecutive int32 values). 
- Validate by checking if region contains only small ints (0-200). 
- Dump region to file for analysis. 

### 3.2 Horse Entity Structure Discovery
- Based on genes.xml/pop.xml, each horse entity likely contains: 
  - Gene values (int arrays?) 
  - Position, velocity, state variables. 
- Use pymem to scan for patterns matching known gene parameter ranges. 
- Dynamic tracing: set breakpoint on gene-related functions (maybe `FUN_14021f350` returns pointer to gene table). 

## Phase 4: Mod Tool Development (Planning)
### 4.1 Map Editor Prototype
- Use parsers to build Flet GUI that displays map image using terrain.xml sprites. 
- Read-only viewer first: render map from horsey.tmx using parsed tile IDs. 
- Editable version: allow changing tile IDs, saving back to horsey.tmx. 

### 4.2 Horse/Entity Editor
- After entity structure discovered, create editor to modify horse genes, appearance, position. 
- Use pymem for live memory editing or file-based editing (save file format TBD). 

### 4.3 Save File Editor
- Reverse engineer save file format (maybe .dat files). 
- Bidirectional JSON export/import for easy modding. 

## Appendix
### A.1 Directory Structure
```
RE_Tools/
  docs/
    ReverseEngineeringProgress.md
    DataFileFormats.md
  tools/
    core/
      paths.py
      memory.py
    parsers/
      texture_atlas.py
      genes.py
      sound.py
      tiled_map.py
    scripts/
      pe_recon.py
      map_dump.py
      scan_tiles.py
      memory_dump.py
  analysis/
    file_inventory_root.txt
    file_inventory_data.txt
    x64dbg_strings.txt
    map_full_dump.txt
    map_dump.txt
```

### A.2 Key Addresses (Verified)
- PE Preferred Image Base: 0x140000000
- Loaded Image Base (ASLR): 0x7FF7C3EA0000
- Entry Point: 0x140021ee80 (in-memory 0x7FF7C40BEE80)
- Main function: 0x140021ed0c (FUN_14021ed0c)
- Main loop (from call stack): in-memory 0x7FF7C40BEE12, RVA 0x21EE12
- RenderFrame function (from call stack): in-memory 0x7FF7C3F5E0F0, RVA 0x11E0F0
- SDL_GL_SwapWindow (from call stack): in-memory 0x7FF7C3FC38D0, RVA 0x1238D0
- SDL_PollEvent (from call stack): in-memory 0x7FF7C3FC53B0, RVA 0x1253B0
- CRT init: 0x14021f260 (FUN_14021f260)
- Data globals: DAT_14030e240, DAT_14030e280
- **Verified from x64dbg call stacks (2026-04-30)**:
  - SDL_GL_SwapWindow: `0x7FF7C3FC38D0` (from SDL_GL_SwapWindow breakpoint)
  - SDL_PollEvent: `0x7FF7C3FC53B0` (from SDL_PollEvent breakpoint)
  - RenderFrame calls SDL_PollEvent+0x99F: `0x7FF7C3F5E0F0 + 0x99F = 0x7FF7C3F5EA8F` (confirmend)
  - Main loop calls RenderFrame+0xA05: `0x7FF7C40BEE12` (confirmend)
  - Game strings region: `0x7FF7C40FB000`-`0x7FF7C4107FFF` (item names, UI text, etc.)
  - Engine strings region: `0x7FF7C415xxx`, `0x7FF7C418xxx` (Box2D, TinyXML, CuteSound)

### A.3 Data File Summary
| File | Type | Purpose |
|------|------|---------|
| horsey.tmx | Tiled XML | Main game map (400x225 tiles) |
| terrain.xml | TextureAtlas XML | Terrain sprite coordinates |
| locs.xml | TextureAtlas XML | Location sprite coordinates |
| veg.xml | TextureAtlas XML | Vegetation sprite coordinates |
| sprites.xml | TextureAtlas XML | UI, item, character sprites |
| furniture.xml | TextureAtlas XML | Location furniture sprites |
| genes.xml | Gene definitions | 240 genes with parameters |
| pop.xml | Population variants | 23 variants with gene overrides |
| sound.xml | Sound events | 23 music + 476 sound events |
| *.tsx | Tiled tileset | External tileset references (not present) |
| *.png | Sprite sheets | Actual sprite images |
| *.ogg/*.wav | Audio files | Sound effects and music |

### A.4 Key Functions Discovered (Capstone Disassembly)

#### Save Function (RVA 0x6DAB0)
In-memory: `0x7FF7C3F4DAB0`

Purpose: Saves game state to `save%d.dat` file.

Parameters:
- RCX: Game state pointer
- RDX: Save slot (1-10)

Key operations:
- Formats "save%d.dat" filename (RVA 0x6D73)
- Opens save file (call 0x6F3C0)
- Writes game state values at offsets: 0x254, 0x314, 0x268, 0x308, 0x440, 0x414, 0x415, 0x41C, 0x37C, 0x418, 0x410, 0x39C
- Writes gene data (6 iterations at offset 0x31C)
- Writes population data (13 iterations at offset 0x2CC)
- Writes horse array (stride 0x24 per horse)
- Writes grid dimensions
- Writes entity array

#### Load Function (RVA 0x6E2B0)
In-memory: `0x7FF7C3F4E2B0`

Purpose: Loads game state from `save%d.dat` file.

Parameters:
- RCX: Game state pointer
- RDX: Load slot (1-10)

#### Settings Loader (RVA 0x711B0)
In-memory: `0x7FF7C3FB11B0`

Purpose: Loads `settings.xml` and initializes game configuration.

Key operations:
- Sets defaults: volume=100, music=100, sound=1, fullscreen=0, vsync=1, hidpi=1, autosave=1, autoload=1
- Loads `horsey.tmx` map file
- Parses settings.xml:
  - volume (0-200), music (0-100), sound (0/1), fullscreen (0/1), hidpi (0/1), vsync (0/1)
  - savesettings, escquits, autosave, autoload
  - debug, log_world, log_stables, log_races
  - money, horses (starting values)
  - labpop, background_draw, background_sim, sound_threaded

#### Main Game Initialization (RVA 0xBE0F0)
In-memory: `0x7FF7C3FAE0F0`

Purpose: Main entry point - initializes all systems and runs main loop.

Key operations:
- Steam API check: `SteamAPI_RestartAppIfNecessary(0x36f88b)`
- SDL2 init: `SDL_Init(0x4020)` (video + audio)
- Gets executable path via `GetModuleFileNameExA`
- Creates directories: `save/`, `sound/`
- Calls settings loader (RVA 0x711B0) to load settings.xml and horsey.tmx
- Gets desktop resolution via `SDL_GetDesktopDisplayMode`
- Calculates window size (respects settings, defaults to 80% of screen)
- Creates window: `SDL_CreateWindow("Horsey Game", ...)`
- Creates OpenGL context: `SDL_GL_CreateContext`
- Loads game assets (*.selif files)
- Initializes audio
- Main game loop:
  - `SDL_PollEvent` - handle input
  - Game logic
  - `SDL_GL_SwapWindow` - render frame

### A.5 Save File Write Order Mapping (2026-04-30)

Based on disassembly of save function (RVA 0x6DAB0), the save file is written in this exact order:

| Order | Offset | Type | Function | Likely Meaning |
|-------|--------|------|----------|----------------|
| 1 | 0x254 | int | write_int | Save version/flags |
| 2 | 0x314 | int | write_int | World ID |
| 3 | 0x268 | int | write_int | Grid width (400) |
| 4 | (separator) | - | write_raw | Marker byte(s) |
| 5 | 0x318 | int | write_int | Unknown |
| 6 | 0x308 | int | write_int | Setting/flag |
| 7 | 0x440 | int | write_int | Unknown |
| 8 | 0x414 | byte | write_byte | Flag byte |
| 9 | 0x415 | byte | write_byte | Flag byte |
| 10 | 0x37C | int | write_int | Unknown |
| 11 | (separator) | byte | write_byte | 0 (null terminator?) |
| 12 | 0x418 | int | write_int | Unknown |
| 13 | 0x41C | byte | write_byte | Flag |
| 14 | 0x39C | double | write_double | Time/position (8 bytes) |
| 15 | 0x410 | int | write_int | Unknown |
| 16-21 | 0x31C+0..10 | gene[6] | write_int (6 iterations) | Gene data |
| 22-34 | 0x2CC-0xD..0x2CC+12 | pop[13] | write_int (13 iterations) | Population variants |
| 35+ | horses | horse array | write_short (4 per horse) | Horse array (0x24 bytes per horse, stride 0x24) |
| ... | map data | tile[400*225] | write_int | Map tiles (90,000 ints) - NOT saved (file too small) |
| ... | entities | entity array | write_int (2 per entity) | Entity array |

**Key findings**:
- Map data (90,000 tiles × 4 bytes = 360KB) is NOT in the save file (file is ~214KB)
- Save contains: header, genes, population, horses, entities
- Map stays in horsey.tmx and loads fresh each time
- Grid dimensions at 0x268 (width) and 0x27C (height)
- Horse count = (0x288 - 0x280) / 0x24

### A.6 Item/Accessory Initialization Function (RVA 0x1A40)

In-memory: `0x7FF7C3EA1A40` (called very early at startup)

Purpose: Populates the global item catalog with default items.

**Categories populated**:
| Category | Examples |
|----------|----------|
| **Food** | apple, grass, barn hay |
| **Clothing** | cravat, top hat, toque, cowboy boots (3 variants), ribbons (pink/yellow/orange/green) |
| **Accessories** | glasses, sunglasses, ball and chain, jet engine, balloon, stilts, clown nose, crown |
| **Special** | "obviously fake treasure map" |

**Function calls**:
- `FUN_140027e50`: adds items to catalog
- `FUN_1400279a0`: adds named items
- Final call: `atexit()` - registers cleanup on exit

**Global data location**: `_DAT_1402ed498` = pointer to item name strings

### A.7 String/Buffer Utility Function (RVA 0x22F7F0)

Purpose: String/buffer operations for file paths.

Key operations:
- **param_2**: buffer/string pointer
- **param_3**: length/size
- **param_4**: flag parameter
- **param_5**: optional 4-value array (config/position)

Behavior:
- Null-terminates strings: `param_2[param_3 - 1] = 0`
- Handles string length calculations via `FUN_14022c134`
- Checks flags in param_1 (`param_1 & 1`, `param_1 & 2`)

Used for constructing save file paths like "save%d.dat".

### A.8 Frida Dynamic Instrumentation (2026-04-30)

**Frida** is a pre-built tool for dynamically instrumenting applications without writing custom DLLs.

**Purpose**: Hook Windows APIs and game functions to trace what's being called.

**Install**:
```bash
pip install frida
```

**Example - Trace file operations**:
```python
import frida

session = frida.attach("Horsey.exe")

script = session.create_script("""
    // Hook CreateFileA - logs every file the game opens
    Interceptor.attach(Module.findExportByName("kernel32.dll", "CreateFileA"), {
        onEnter: function(args) {
            var filename = args[0].readUtf8String();
            console.log("CreateFileA: " + filename);
            
            // Highlight game files
            if (filename.indexOf('.tmx') !== -1 || 
                filename.indexOf('.xml') !== -1 ||
                filename.indexOf('save') !== -1) {
                console.log("  ==> GAME FILE!");
            }
        }
    });
    
    // Hook fopen - trace file opens
    var fopenPtr = Module.findExportByName("ucrtbase.dll", "fopen");
    if (fopenPtr) {
        Interceptor.attach(fopenPtr, {
            onEnter: function(args) {
                console.log("fopen: " + args[0].readUtf8String());
            }
        });
    }
""")

script.load()
print("Press Enter to exit...")
input()
```

**Key uses for Horsey**:
1. Find where map file is loaded (trace CreateFileA for "horsey.tmx")
2. Trace save/load operations
3. Find where textures are loaded
4. Trace Box2D physics calls

**Advantages**:
- No C++ compilation needed
- Works immediately after pip install
- Can hook any exported function

**Alternative**: Use `frida-trace` CLI for quick function tracing:
```bash
frida-trace -p <pid> -i "CreateFileA*"
```

### A.9 C++ DLL Injection (2026-04-30)

Successfully built and tested DLL injection for Horsey:

**Compiled files**:
- `RE_Tools/sdk/hook_dll/hook.dll` - Main hook DLL (11KB)
- `RE_Tools/sdk/hook_dll/trace.dll` - Diagnostic DLL (12KB)  
- `RE_Tools/sdk/injector/injector.exe` - DLL injector (13KB)

**Build commands** (VS2022):
```batch
call "C:\Program Files\Microsoft Visual Studio\2022\Community\Common7\Tools\VsDevCmd.bat" -arch=x64
cl /LD /EHsc hook.cpp /Fe:hook.dll /MD /link /DLL
```

**Injection**:
```bash
injector.exe                    # Uses default hook.dll
injector.exe "path\to\dll.dll"  # Specify DLL
```

**Key finding - SDL2 is statically linked**:
- Module enumeration shows NO SDL2.dll loaded
- SDL2 functions are embedded in Horsey.exe
- IAT hooking SDL2 won't work - need to hook internal functions instead

**Hook target options**:
1. Main function: RVA 0x21ED0C (in-memory: base + 0x21ED0C)
2. RenderFrame: RVA 0x11E0F0 (in-memory: base + 0x11E0F0)
3. Save function: RVA 0x6DAB0 (in-memory: base + 0x6DAB0)

**Next**: Hook the main game loop via direct function address patching.

### A.10 Function Hooking Results (2026-04-30)

**Successfully hooked internal game functions via direct memory patching!**

**Hook targets verified**:
| Function | RVA | In-Memory Address | Prologue |
|----------|-----|-------------------|----------|
| Main | 0x21ED0C | 0x7FF642D2ED0C | `48 89 5C 24 08` (mov [rsp+8], rbx) |
| RenderFrame | 0x11E0F0 | 0x7FF642C2E0F0 | `E8 CB 67 00 00` (call) |
| Save | 0x6DAB0 | 0x7FF642D4DAB0 | - |

**Hooking approach**:
- Find Horsey.exe base via `EnumProcessModules`
- Calculate function address: `base + RVA`
- Make memory writable with `VirtualProtect`
- Patch with RET instruction (0xC3)
- Flush instruction cache

**Code used**:
```cpp
#define RENDER_FUNC_RVA 0x11E0F0

BYTE* target = (BYTE*)gameBase + rva;
VirtualProtect(target, 16, PAGE_EXECUTE_READWRITE, &oldProtect);
BYTE patch[16] = { 0xC3 };  // RET instruction
WriteProcessMemory(GetCurrentProcess(), target, patch, 16, NULL);
```

**Test results**:
- Game starts normally
- Inject DLL → hook installed
- Game remains **responding** (no crash!)
- Hooked function returns immediately, game continues running

**Call chain discovered**:
```
Main (0x21ED0C) → RenderFrame (0x11E0F0) → SDL_PollEvent → render → SDL_GL_SwapWindow
```

**What hooking both would do**:
- Main called once at startup
- RenderFrame called ~60 times/second (game loop)
- If both return immediately → game freezes/crashes
- Current: RenderFrame hooked → game runs but render bypassed

**Files in SDK**:
| File | Purpose |
|------|---------|
| `hook_dll/mainhook.dll` | Main/RenderFrame hook DLL |
| `hook_dll/trace.dll` | Diagnostic DLL (module enumeration) |
| `injector/injector.exe` | DLL injector |
| `injector/injector.cpp` | Injector source |

**Next steps**:
1. Add frame counter to hook (log FPS)
2. Hook save function to trace file writes
3. Try Frida for non-intrusive tracing

(End of file - total 630 lines)
