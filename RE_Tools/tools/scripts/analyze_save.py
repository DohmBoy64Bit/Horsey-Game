import struct
import os

save_path = "save/save1.dat"
if not os.path.exists(save_path):
    print("No save file")
    exit()

data = open(save_path, "rb").read()
print(f"Save file size: {len(data)} bytes\n")

print("=== HEADER ===")
print(f"  0x00: {struct.unpack('<I', data[0:4])[0]}")
print(f"  0x04: {struct.unpack('<I', data[4:8])[0]}")
print(f"  0x08: {struct.unpack('<I', data[8:12])[0]}")
print(f"  0x0C: {struct.unpack('<I', data[12:16])[0]}")
print(f"  0x10: {struct.unpack('<I', data[16:20])[0]}")
print()

# Horse names
print("=== HORSES ===")
for i in range(5):
    off = 0x18 + i * 0x24
    try:
        name = data[off:off+20].split(b'\x00')[0].decode('utf-8', errors='ignore')
        print(f"  Horse {i}: {name}")
    except:
        pass
print()

# Look for map tile data (90,000 tiles * 4 bytes = 360,000 bytes)
# Search for tile ID 9 (common tile in horsey.tmx)
print("=== SEARCHING FOR MAP DATA ===")
# Count occurrences of 9
count_9 = data.count(b'\x09')
print(f"Bytes with value 9: {count_9}")

# Look for 400x225 pattern
print("Looking for 400 consecutive 9s...")
# This won't work directly in python easily, let's just dump more
print()

# Show offsets around known game state areas
print("=== AT OFFSET 0x254 (should match game state) ===")
for i in range(0, 10):
    off = 0x254 + i*4
    if off < len(data):
        print(f"  {hex(off)}: {struct.unpack('<I', data[off:off+4])[0]}")

print()
print("=== AT OFFSET 0x280 (horse array start) ===")
for i in range(0, 10):
    off = 0x280 + i*4
    if off < len(data):
        print(f"  {hex(off)}: {struct.unpack('<I', data[off:off+4])[0]}")