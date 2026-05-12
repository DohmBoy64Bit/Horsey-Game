import struct
import os

data = open("save/save1.dat", "rb").read()
print(f"Total: {len(data)} bytes\n")

# Search for map data - look for tile patterns like horsey.tmx
# Map is 400x225 = 90000 tiles
# If int16 = 180000 bytes, if int32 = 360000 bytes

# Find where large blocks of numbers are
# Look for consecutive zeros or patterns
print("=== Looking for map-like data ===")

# Check if there's a section with 400-wide rows
# Try to find sequence of 400 identical values
search = b'\x09' * 100
if search in data:
    pos = data.find(search)
    print(f"Found 100 consecutive 0x09 bytes at offset {pos} ({hex(pos)})")
    
# Check last section of file - map might be at end
print(f"\n=== Last 200 bytes ===")
print(" ".join(f"{b:02X}" for b in data[-200:]))

# Check where entities might be
print(f"\n=== Around offset 0x420 (entity section) ===")
for i in range(0, 8):
    off = 0x420 + i*4
    if off < len(data):
        print(f"  {hex(off)}: {struct.unpack('<I', data[off:off+4])[0]}")