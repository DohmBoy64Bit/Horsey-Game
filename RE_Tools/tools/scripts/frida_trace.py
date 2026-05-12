"""
Horsey File Tracer - Fixed for newer Frida
"""

import frida

print("=== Horsey File Tracer ===")
session = frida.attach("Horsey.exe")
print("Attached!")

script = session.create_script("""
    console.log("=== File Tracer Active ===");
    
    try {
        // Hook CreateFileA - try both variations
        var kernel = Process.enumerateModules()[0]; // Should be ntdll or kernelbase
        console.log("First module: " + kernel.name);
        
        var createFileA = Module.findExportByName("kernel32.dll", "CreateFileA");
        console.log("CreateFileA at: " + createFileA);
        
        if (createFileA) {
            console.log("Attaching to CreateFileA...");
            Interceptor.attach(createFileA, {
                onEnter: function(args) {
                    var f = args[0].readCString();
                    if (f && (f.indexOf('.tmx') !== -1 || f.indexOf('.xml') !== -1 || 
                        f.indexOf('save') !== -1 || f.indexOf('data') !== -1 ||
                        f.indexOf('.dat') !== -1)) {
                        console.log("[FILE] " + f);
                    }
                }
            });
            console.log("CreateFileA hooked OK!");
        }
    } catch(e) {
        console.log("Error: " + e);
    }
    
    console.log("Ready!");
""")

def on_message(msg, data):
    if msg['type'] == 'send':
        print(msg['payload'])
    elif msg['type'] == 'error':
        print(f"ERROR: {msg}")

script.on('message', on_message)
script.load()

print("\nTracing... wait 5 seconds...")
import time
time.sleep(5)

print("\nDone.")
session.detach()