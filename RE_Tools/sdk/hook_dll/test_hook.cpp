// Hook DLL - hooks functions via inline hook (more reliable)
#include <windows.h>
#include <stdio.h>
#include <psapi.h>

FILE* g_logFile = NULL;
int g_frameCount = 0;

// Function pointer for original SDL_PollEvent
typedef int(*SDL_PollEvent_t)(void*);
SDL_PollEvent_t origSDL_PollEvent = NULL;

// Get SDL2.dll module
HMODULE GetSDL2() {
    HMODULE h = GetModuleHandleA("SDL2.dll");
    if (!h) {
        // Try SDL2-2.0.dll
        h = GetModuleHandleA("SDL2-2.0.dll");
    }
    return h;
}

// Hook by overwriting the import table entry - but that's complex
// Instead, let's just log our presence and try to find function

void Log(const char* msg) {
    g_logFile = fopen("E:\\games\\Horsey Game\\hook_log.txt", "a");
    if (g_logFile) {
        fprintf(g_logFile, "%s\n", msg);
        fclose(g_logFile);
    }
}

BOOL WINAPI DllMain(HINSTANCE hinstDLL, DWORD fdwReason, LPVOID lpvReserved) {
    char msg[512];
    
    if (fdwReason == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(hinstDLL);
        
        sprintf(msg, "=== Hook DLL Loaded ===\nBase: %p\nPID: %d", hinstDLL, GetCurrentProcessId());
        Log(msg);
        
        // Try to find SDL2
        HMODULE sdl = GetSDL2();
        if (sdl) {
            sprintf(msg, "SDL2.dll found at: %p", sdl);
            Log(msg);
            
            // Try to get SDL_PollEvent
            void* pollEvent = GetProcAddress(sdl, "SDL_PollEvent");
            if (pollEvent) {
                sprintf(msg, "SDL_PollEvent found at: %p", pollEvent);
                Log(msg);
            } else {
                Log("SDL_PollEvent not found in SDL2.dll");
            }
        } else {
            Log("SDL2.dll not loaded yet");
        }
        
        // List some modules
        Log("Modules loaded:");
        HMODULE mods[256];
        DWORD needed;
        if (EnumProcessModules(GetCurrentProcess(), mods, sizeof(mods), &needed)) {
            for (DWORD i = 0; i < needed / sizeof(HMODULE); i++) {
                char name[256];
                GetModuleBaseNameA(GetCurrentProcess(), mods[i], name, 256);
                sprintf(msg, "  %p: %s", mods[i], name);
                Log(msg);
            }
        }
        
    }
    else if (fdwReason == DLL_PROCESS_DETACH) {
        Log("=== Hook DLL Unloaded ===");
    }
    
    return TRUE;
}