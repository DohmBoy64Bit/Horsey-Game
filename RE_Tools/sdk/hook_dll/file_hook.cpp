// Hook DLL - Trace all file opens via CreateFileA
#include <windows.h>
#include <stdio.h>
#include <psapi.h>

// Function pointer for original CreateFileA
typedef HANDLE(WINAPI* CreateFileA_t)(
    LPCSTR, DWORD, DWORD, LPSECURITY_ATTRIBUTES, 
    DWORD, DWORD, HANDLE);
CreateFileA_t origCreateFileA = NULL;

// Counter
int fileOpenCount = 0;
int gameFileCount = 0;

void Log(const char* msg) {
    OutputDebugStringA(msg);
    FILE* f = fopen("E:\\games\\Horsey Game\\hook_log.txt", "a");
    if (f) { fprintf(f, "%s\n", msg); fclose(f); }
}

// Hooked CreateFileA
HOLDER WINAPI HookedCreateFileA(
    LPCSTR lpFileName,
    DWORD dwDesiredAccess,
    DWORD dwShareMode,
    LPSECURITY_ATTRIBUTES lpSecurityAttributes,
    DWORD dwCreationDisposition,
    DWORD dwFlagsAndAttributes,
    HANDLE hTemplateFile
) {
    fileOpenCount++;
    
    // Check for game files
    const char* gameFiles[] = {".tmx", ".xml", "save", "data", "horsey", ".dat", ".png", ".ogg"};
    bool isGameFile = false;
    
    for (int i = 0; i < 8; i++) {
        if (strstr(lpFileName, gameFiles[i])) {
            isGameFile = true;
            gameFileCount++;
            break;
        }
    }
    
    // Log all game files, or every 100th file for others
    if (isGameFile || fileOpenCount % 100 == 0) {
        char msg[512];
        if (isGameFile) {
            sprintf(msg, ">>> [GAME FILE] CreateFileA: %s", lpFileName);
            Log(msg);
        } else if (fileOpenCount % 500 == 0) {
            sprintf(msg, "CreateFileA #%d: %s", fileOpenCount, lpFileName);
            Log(msg);
        }
    }
    
    // Call original
    return origCreateFileA(
        lpFileName, dwDesiredAccess, dwShareMode,
        lpSecurityAttributes, dwCreationDisposition,
        dwFlagsAndAttributes, hTemplateFile);
}

// Install IAT hook for kernel32.dll CreateFileA
bool InstallHook(HMODULE gameBase) {
    // Find kernel32.dll
    HMODULE kernel32 = GetModuleHandle("kernel32.dll");
    if (!kernel32) {
        Log("kernel32.dll not found!");
        return false;
    }
    
    // Get original function
    origCreateFileA = (CreateFileA_t)GetProcAddress(kernel32, "CreateFileA");
    if (!origCreateFileA) {
        Log("CreateFileA not found!");
        return false;
    }
    
    char msg[256];
    sprintf(msg, "CreateFileA original: %p", origCreateFileA);
    Log(msg);
    
    // Get the IAT entry in our process (this won't work for other processes)
    // Instead, let's use a simpler approach - SetWindowsHookEx or just direct
    // For cross-process hooking we'd need much more complex code
    
    // For now, we'll just log that we've found it - real hooking would require
    // patching the game's import table or using a different technique
    
    Log("=== CreateFileA hook prepared (IAT hook limited) ===");
    
    return true;
}

BOOL WINAPI DllMain(HINSTANCE h, DWORD reason, LPVOID) {
    char msg[256];
    
    if (reason == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(h);
        
        sprintf(msg, "=== FILE TRACE HOOK LOADED ===\nPID: %d", GetCurrentProcessId());
        Log(msg);
        
        // Try to hook CreateFileA
        InstallHook(NULL);
        
        Log("Note: IAT hooks don't cross process boundaries.");
        Log("For proper file tracing, use Frida or x64dbg breakpoints.");
    }
    
    return TRUE;
}