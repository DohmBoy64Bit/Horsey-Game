"""
Save file debugger - uses pymem to debug the save function
"""
import pymem
import struct
import json
import sys
import time

class SaveDebugger:
    def __init__(self):
        self.pm = None
        self.base = 0
        
        # RVAs from RE
        self.RVA_SAVE = 0x6DAB0
        self.RVA_WRITE_INT = 0x6FE10
        self.RVA_WRITE_BYTE = 0x6FEF0
        self.RVA_WRITE_LONG = 0x6FED0
        
    def attach(self):
        try:
            self.pm = pymem.Pymem("Horsey.exe")
            self.base = self.pm.base_address
            print(f"Attached! Base: 0x{self.base:X}")
            return True
        except Exception as e:
            print(f"Attach failed: {e}")
            return False
    
    def read_int32(self, addr):
        try:
            return struct.unpack('<I', self.pm.read_bytes(addr, 4))[0]
        except:
            return 0
            
    def read_int64(self, addr):
        try:
            return struct.unpack('<Q', self.pm.read_bytes(addr, 8))[0]
        except:
            return 0
            
    def dump_game_state(self, state_ptr):
        """Dump known offsets from game state"""
        print(f"\n=== Game State at 0x{state_ptr:X} ===")
        
        # Known offsets from decompilation
        offsets = {
            0x254: "world settings",
            0x314: "more settings", 
            0x268: "grid width",
            0x278: "entity count",
            0x27c: "grid height",
            0x280: "horse array start",
            0x288: "horse array end",
            0x420: "entity array start",
            0x428: "entity array end",
            0x430: "object count",
            0x438: "objects ptr",
        }
        
        for off, name in offsets.items():
            try:
                val = self.read_int32(state_ptr + off)
                print(f"  0x{off:03X} ({name}): {val}")
            except:
                pass
                
        # Grid dimensions
        grid_w = self.read_int32(state_ptr + 0x278)
        grid_h = self.read_int32(state_ptr + 0x27c)
        print(f"  Grid: {grid_w} x {grid_h} = {grid_w * grid_h} tiles")
        
        # Horse array
        horse_start = self.read_int64(state_ptr + 0x280)
        horse_end = self.read_int64(state_ptr + 0x288)
        horse_count = (horse_end - horse_start) // 0x24
        print(f"  Horses: 0x{horse_start:X} - 0x{horse_end:X} ({horse_count} horses)")
        
        # Entity array
        ent_start = self.read_int64(state_ptr + 0x420)
        ent_end = self.read_int64(state_ptr + 0x428)
        ent_count = (ent_end - ent_start) // 8
        print(f"  Entities: 0x{ent_start:X} - 0x{ent_end:X} ({ent_count} entities)")
        
        return {
            "grid_w": grid_w,
            "grid_h": grid_h,
            "horse_count": horse_count,
            "entity_count": ent_count,
            "horse_start": hex(horse_start),
            "horse_end": hex(horse_end),
            "ent_start": hex(ent_start),
            "ent_end": hex(ent_end)
        }
    
    def read_save_file(self):
        """Read and parse save file"""
        import os
        save_path = "save/save1.dat"
        
        if not os.path.exists(save_path):
            print("No save file found")
            return None
            
        size = os.path.getsize(save_path)
        print(f"\n=== Save File: {size} bytes ===")
        
        with open(save_path, "rb") as f:
            data = f.read(256)  # First 256 bytes
            
        print("First 64 bytes:")
        print(" ".join(f"{b:02X}" for b in data[:64]))
        
        # Try to parse some values
        print("\nParsed values (first 10 ints):")
        for i in range(10):
            if i * 4 + 4 <= len(data):
                val = struct.unpack('<I', data[i*4:i*4+4])[0]
                print(f"  [{i*4:03X}] {val}")
                
        return {"size": size}

def main():
    dbg = SaveDebugger()
    
    if not dbg.attach():
        sys.exit(1)
    
    # First, let's just explore the memory
    print(f"Save function at: 0x{dbg.base + dbg.RVA_SAVE:X}")
    print(f"Write int at: 0x{dbg.base + dbg.RVA_WRITE_INT:X}")
    
    # Wait for user to trigger save
    print("\n>>> Trigger a save in the game now...")
    print(">>> Then press Enter here")
    input()
    
    # Read save file
    save_info = dbg.read_save_file()
    
    # Try to find game state
    # The save function takes param_1 as game state pointer
    # We can look at known global variables
    
    # Global that might point to game state: need to find from RE
    # For now, let's just dump save file
    
    print("\n=== Summary ===")
    if save_info:
        print(f"Save file: {save_info['size']} bytes")

if __name__ == "__main__":
    main()