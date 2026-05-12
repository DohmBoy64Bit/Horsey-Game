"""
Simple Frida test - just console output
"""

import frida

print("Attaching to Horsey...")
session = frida.attach("Horsey.exe")
print(f"Attached! Session: {session}")

# Simple message handler
def on_message(msg, data):
    print(f"MESSAGE: {msg}")

# Quick test - just evaluate some JS
script = session.create_script("""
    console.log("=== HORSEY TRACER ACTIVE ===");
    console.log("Modules: " + Process.enumerateModules().length);
    console.log("Test complete - Frida is working!");
""")
script.on('message', on_message)
script.load()

print("Script loaded. Check output above.")
print("Press Enter to exit...")
input()
session.detach()