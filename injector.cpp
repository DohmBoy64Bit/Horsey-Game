// Simple DLL Injector
// Usage: injector.exe <dll_path>
// Or: injector.exe (will use default hook.dll in same folder)

#include <windows.h>
#include <tlhelp32.h>
#include <stdio.h>
#include <string.h>

int main(int argc, char* argv[]) {
    const char* dllPath;
    
    if (argc > 1) {
        dllPath = argv[1];
    } else {
        dllPath = "hook.dll";
    }
    
    // Find Horsey.exe process
    HANDLE snapshot = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    if (snapshot == INVALID_HANDLE_VALUE) {
        printf("Failed to create process snapshot\n");
        return 1;
    }
    
    PROCESSENTRY32W pe;
    pe.dwSize = sizeof(PROCESSENTRY32W);
    
    DWORD pid = 0;
    if (Process32FirstW(snapshot, &pe)) {
        do {
            if (wcsicmp(pe.szExeFile, L"Horsey.exe") == 0) {
                pid = pe.th32ProcessID;
                printf("Found Horsey.exe (PID: %d)\n", pid);
                break;
            }
        } while (Process32NextW(snapshot, &pe));
    }
    
    CloseHandle(snapshot);
    
    if (pid == 0) {
        printf("Horsey.exe not found. Make sure the game is running.\n");
        return 1;
    }
    
    // Open the process
    HANDLE hProcess = OpenProcess(PROCESS_ALL_ACCESS, FALSE, pid);
    if (!hProcess) {
        printf("Failed to open process: %d\n", GetLastError());
        return 1;
    }
    
    // Allocate memory for DLL path
    size_t pathLen = strlen(dllPath) + 1;
    LPVOID remotePath = VirtualAllocEx(hProcess, NULL, pathLen, MEM_COMMIT, PAGE_READWRITE);
    if (!remotePath) {
        printf("Failed to allocate memory\n");
        CloseHandle(hProcess);
        return 1;
    }
    
    // Write DLL path
    WriteProcessMemory(hProcess, remotePath, dllPath, pathLen, NULL);
    
    // Get LoadLibraryA address
    LPVOID loadLib = (LPVOID)GetProcAddress(GetModuleHandle("kernel32.dll"), "LoadLibraryA");
    
    // Create remote thread
    HANDLE hThread = CreateRemoteThread(hProcess, NULL, 0, 
        (LPTHREAD_START_ROUTINE)loadLib, remotePath, 0, NULL);
    
    if (!hThread) {
        printf("Failed to create remote thread: %d\n", GetLastError());
        VirtualFreeEx(hProcess, remotePath, 0, MEM_RELEASE);
        CloseHandle(hProcess);
        return 1;
    }
    
    // Wait for thread to complete
    WaitForSingleObject(hThread, INFINITE);
    
    printf("DLL injected successfully!\n");
    printf("Check hook_log.txt for output\n");
    
    // Cleanup
    CloseHandle(hThread);
    VirtualFreeEx(hProcess, remotePath, 0, MEM_RELEASE);
    CloseHandle(hProcess);
    
    return 0;
}