# Horsey SDK - Save Tracer

## Quick Start

### Option 1: Python (easiest, no compile)

```bash
# Make sure Horsey.exe is running first!
python RE_Tools\tools\scripts\save_logger.py
```

Then trigger a save in-game. The script monitors save files and logs changes.

### Option 2: C++ (requires compile)

#### Build DLL
```bash
# Using g++ (MinGW)
cd RE_Tools\sdk\hook_dll
g++ -shared -o hook_dll.dll -O2 -Wall hook_runtime.cpp -static

# Or using Visual Studio Developer Command Prompt
cl /LD /EHsc /O2 hook_runtime.cpp
```

#### Build Injector
```bash
cd RE_Tools\sdk\injector
g++ -o injector.exe injector.cpp -static
# Or with VS: cl /EHsc injector.cpp
```

#### Run
```
1. Start Horsey.exe
2. Run: injector.exe Horsey.exe hook_dll.dll
3. Save the game in-menu
4. Check save_trace.json for results
```

## How It Works

### Python Approach
- Uses `pymem` to attach to running game
- Monitors save directory for file changes
- Parses save file format when written
- Logs to JSON

### C++ Approach
- DLL injected into game process
- Hooks save function at runtime
- Intercepts write calls (WriteFile, etc.)
- Logs all data to JSON

## Key Addresses

| RVA | Function | Purpose |
|-----|----------|---------|
| 0x6DAB0 | Save | Main save function |
| 0x6E2B0 | Load | Main load function |
| 0x6FE10 | WriteInt | Writes int to save |
| 0x6FEF0 | WriteByte | Writes byte to save |
| 0x6FED0 | WriteLong | Writes long to save |

In-memory = Game base + RVA

## Troubleshooting

**Python: "Failed to attach"**
- Make sure Horsey.exe is running first

**C++: Injector fails**
- Run as Administrator
- Check process name is "Horsey.exe"
- Disable antivirus temporarily

**No output**
- Check the JSON file exists
- Try triggering a save in-game first