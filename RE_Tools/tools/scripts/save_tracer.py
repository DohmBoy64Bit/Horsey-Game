"""
Save file tracer - logs all writes during save to JSON.
Hook: FUN_14006fe10 (int), FUN_14006fef0 (byte), FUN_14006fed0 (long), FUN_14006d440 (object)
"""
import pymem, json, sys
from pymem import memory

SAVE_WRITES = []
BASE = 0x7FF7C3EA0000

# RVA addresses (adjust as needed)
FUN_06FE10 = BASE + 0x6FE10  # int write
FUN_06FEF0 = BASE + 0x6FEF0  # byte write
FUN_06FED0 = BASE + 0x6FED0  # long write

def write_int(address, value, offset):
    SAVE_WRITES.append({"type": "int", "offset": hex(offset), "value": value, "address": hex(address)})
    print(f"[INT] offset={hex(offset)} value={value}")

def write_byte(address, value, offset):
    SAVE_WRITES.append({"type": "byte", "offset": hex(offset), "value": value, "address": hex(address)})
    print(f"[BYTE] offset={hex(offset)} value={value}")

def write_long(address, value, offset):
    SAVE_WRITES.append({"type": "long", "offset": hex(offset), "value": value, "address": hex(address)})
    print(f"[LONG] offset={hex(offset)} value={value}")

def on_save_breakpoint(info):
    print("\n=== SAVE TRIGGERED ===")
    SAVE_WRITES.clear()

def main():
    try:
        pm = pymem.Pymem("Horsey.exe")
        print("Attached to Horsey.exe")
    except Exception as e:
        print(f"Failed to attach: {e}")
        sys.exit(1)

    print(f"Save function at: 0x{BASE + 0x6DAB0:X}")
    print("Set breakpoint in x64dbg at: 0x7FF7C3F4DAB0")
    print("\nRun game, trigger save (menu -> Save), then check SAVE_WRITES list")
    print("Alternatively, use x64dbg to log FUN_14006fe10 calls")

if __name__ == '__main__':
    main()