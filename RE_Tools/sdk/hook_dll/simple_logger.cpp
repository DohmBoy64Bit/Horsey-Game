// Simple logging DLL - just logs when functions are called
// Compile as DLL, inject with injector

#include <windows.h>
#include <stdio.h>
#include <time.h>

FILE* g_logFile = NULL;

void Log(const char* fmt, ...) {
    if (!g_logFile) {
        g_logFile = fopen("horsey_hook_log.txt", "w");
        if (g_logFile) {
            time_t now = time(NULL);
            fprintf(g_logFile, "=== Hook Log Started: %s", ctime(&now));
            fflush(g_logFile);
        }
    }
    
    if (g_logFile) {
        va_list args;
        va_start(args, fmt);
        vfprintf(g_logFile, fmt, args);
        va_end(args);
        fflush(g_logFile);
    }
}

// Export a function we can call to start logging
extern "C" __declspec(dllexport) void StartLogging() {
    Log("StartLogging called!\n");
}

// Simple test function
extern "C" __declspec(dllexport) int TestFunction(int x) {
    Log("TestFunction called with %d\n", x);
    return x * 2;
}

// DLL entry point
BOOL WINAPI DllMain(HINSTANCE hinstDLL, DWORD fdwReason, LPVOID lpvReserved) {
    switch (fdwReason) {
        case DLL_PROCESS_ATTACH:
            DisableThreadLibraryCalls(hinstDLL);
            Log("=== DLL ATTACHED ===\n");
            Log("Base: %p\n", hinstDLL);
            Log("PID: %d\n", GetCurrentProcessId());
            break;
            
        case DLL_PROCESS_DETACH:
            Log("=== DLL DETACHED ===\n");
            if (g_logFile) fclose(g_logFile);
            break;
    }
    return TRUE;
}