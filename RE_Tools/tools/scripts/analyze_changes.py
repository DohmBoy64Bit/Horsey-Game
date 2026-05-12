import struct

data = open("save/save1.dat", "rb").read()
backup = open("save/save1_backup.dat", "rb").read()

print("=== SAVE FILE OFFSET MAPPING ===")
print(f"Current: {len(data)} bytes")
print(f"Backup:  {len(backup)} bytes")
print(f"Diff:    {len(data) - len(backup)} bytes")
print()

# Based on disassembly, writes happen in this order:
# 0x254, 0x314, 0x268, (separator), 0x318, 0x308, 0x440, 
# 0x414, 0x415, 0x37C, (null), 0x418, 0x41C, 0x39C, 0x410,
# gene array (6 ints), pop array (13 ints), horses, entities

# Try to map game state offsets to file offsets
# Assume small header then game state starts
print("=== MAPPING: Game State Offset -> File Offset ===")

# Read the values at known game state offsets
# We'll try to find them in the file
game_state_offsets = [0x254, 0x314, 0x268, 0x318, 0x308, 0x440, 0x37C, 0x418, 0x410]

print("Values at game state offsets from memory (if we had them):")
print("(We need to read from running game to get these)")
print()

# Instead, let's find what's different
print("=== CHANGED REGIONS IN FILE ===")
# Find first and last changed byte
first_change = None
last_change = None

for i in range(min(len(data), len(backup))):
    if data[i] != backup[i]:
        if first_change is None:
            first_change = i
        last_change = i

print(f"First change at: {first_change} (0x{first_change:X})")
print(f"Last change at:  {last_change} (0x{last_change:X})")

# Show what's at those offsets
print()
print(f"Value at 0x254 (file offset): {struct.unpack('<I', data[0x254:0x258])[0] if 0x258 < len(data) else 'N/A'}")
print(f"Value at 0x314 (file offset): {struct.unpack('<I', data[0x314:0x318])[0] if 0x318 < len(data) else 'N/A'}")
print()

# Check the end of the file - what's new?
print("=== NEW DATA AT END OF FILE ===")
new_data_start = len(backup)
new_data = data[new_data_start:]
print(f"New bytes at end: {len(new_data)}")
print(f"First 20 bytes: {new_data[:20].hex()}")
print(f"Last 20 bytes: {new_data[-20:].hex()}")

# Try to interpret as integers
if len(new_data) >= 4:
    val1 = struct.unpack('<I', new_data[0:4])[0]
    print(f"First int: {val1}")
if len(new_data) >= 8:
    val2 = struct.unpack('<I', new_data[4:8])[0]
    print(f"Second int: {val2}")