// AI settle diagnostics for Anno1800.exe (build 2024-12-05). TEST ONLY, never ship.
//
// Built as a version.dll proxy: copy out\version.dll next to Anno1800.exe (Bin\Win64). Every real version.dll
// export is forwarded to C:\Windows\System32\version.dll. 20 s after start it hooks the AI settle check and
// writes ai_settle_diag.log next to the DLL: one block per settle attempt (TrySettle) with the result of every
// planner step, so the step that rejects the Kontor spot is visible. Remove the DLL to uninstall.
//
// Self-test without starting the game: rundll32 out\version.dll,SelfTest <path to Anno1800.exe>
// (checks every hook signature on a read-only mapping of the exe, writes ai_settle_diag_selftest.log).

#include <windows.h>
#include <cstdio>
#include <cstdint>
#include <cstdarg>
#include <cstring>
#include <share.h>

#pragma comment(linker, "/export:GetFileVersionInfoA=C:\\Windows\\System32\\version.GetFileVersionInfoA")
#pragma comment(linker, "/export:GetFileVersionInfoByHandle=C:\\Windows\\System32\\version.GetFileVersionInfoByHandle")
#pragma comment(linker, "/export:GetFileVersionInfoExA=C:\\Windows\\System32\\version.GetFileVersionInfoExA")
#pragma comment(linker, "/export:GetFileVersionInfoExW=C:\\Windows\\System32\\version.GetFileVersionInfoExW")
#pragma comment(linker, "/export:GetFileVersionInfoSizeA=C:\\Windows\\System32\\version.GetFileVersionInfoSizeA")
#pragma comment(linker, "/export:GetFileVersionInfoSizeExA=C:\\Windows\\System32\\version.GetFileVersionInfoSizeExA")
#pragma comment(linker, "/export:GetFileVersionInfoSizeExW=C:\\Windows\\System32\\version.GetFileVersionInfoSizeExW")
#pragma comment(linker, "/export:GetFileVersionInfoSizeW=C:\\Windows\\System32\\version.GetFileVersionInfoSizeW")
#pragma comment(linker, "/export:GetFileVersionInfoW=C:\\Windows\\System32\\version.GetFileVersionInfoW")
#pragma comment(linker, "/export:VerFindFileA=C:\\Windows\\System32\\version.VerFindFileA")
#pragma comment(linker, "/export:VerFindFileW=C:\\Windows\\System32\\version.VerFindFileW")
#pragma comment(linker, "/export:VerInstallFileA=C:\\Windows\\System32\\version.VerInstallFileA")
#pragma comment(linker, "/export:VerInstallFileW=C:\\Windows\\System32\\version.VerInstallFileW")
#pragma comment(linker, "/export:VerLanguageNameA=C:\\Windows\\System32\\version.VerLanguageNameA")
#pragma comment(linker, "/export:VerLanguageNameW=C:\\Windows\\System32\\version.VerLanguageNameW")
#pragma comment(linker, "/export:VerQueryValueA=C:\\Windows\\System32\\version.VerQueryValueA")
#pragma comment(linker, "/export:VerQueryValueW=C:\\Windows\\System32\\version.VerQueryValueW")

using Fn = uint64_t(__fastcall*)(void*, void*, void*, void*);

static HMODULE g_self;
static BYTE* g_base;
static FILE* g_log;
static CRITICAL_SECTION g_cs;
static DWORD g_tls = TLS_OUT_OF_INDEXES;

static void LogV(const char* fmt, va_list ap)
{
    if (!g_log)
        return;
    EnterCriticalSection(&g_cs);
    SYSTEMTIME t;
    GetLocalTime(&t);
    fprintf(g_log, "%02d:%02d:%02d.%03d [%5lu:%5lu] ", t.wHour, t.wMinute, t.wSecond, t.wMilliseconds, GetCurrentProcessId(), GetCurrentThreadId());
    vfprintf(g_log, fmt, ap);
    fputc('\n', g_log);
    fflush(g_log);
    LeaveCriticalSection(&g_cs);
}

static void Log(const char* fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    LogV(fmt, ap);
    va_end(ap);
}

static bool ReadMem(const void* p, void* out, size_t n)
{
    __try {
        memcpy(out, p, n);
        return true;
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        return false;
    }
}

template <typename T>
static T Rd(const void* p, T fallback = T())
{
    T v;
    return ReadMem(p, &v, sizeof(v)) ? v : fallback;
}

static DWORD Rva(const void* p)
{
    return (DWORD)((const BYTE*)p - g_base);
}

// Depth > 0 while this thread is inside TrySettle; only then are the planner steps logged.
static int Depth() { return (int)(intptr_t)TlsGetValue(g_tls); }
static void SetDepth(int d) { TlsSetValue(g_tls, (void*)(intptr_t)d); }

// ---------------------------------------------------------------------------------------------------------
// Hook table

enum HookId {
    kTrySettle, kPlan, kPlannerInit, kConstruct, kKontorGuid, kGridInit, kKontorRect, kRingFlood, kIrrigInit,
    kIslandGrid, kBlockGrid, kObjReg, kSub48DC0, kCityBlock, kSub48740, kSubA5A0, kIrrigPlan, kIrrigPath, kCount
};

struct HookSite {
    const char* name;
    DWORD rva;
    BYTE sig[24];
    int sigLen;
    int stolen; // 0 = protected stub "jmp rel32": the rel32 is redirected instead
    void* hook;
};

static Fn g_orig[kCount];

#define BOOL_HOOK(id, label)                                                                      \
    static uint64_t __fastcall H_##id(void* a, void* b, void* c, void* d)                         \
    {                                                                                               \
        uint64_t r = g_orig[id](a, b, c, d);                                                        \
        if (Depth() > 0)                                                                            \
            Log("      %-44s -> %d", label, (int)(r & 0xFF));                                       \
        return r;                                                                                   \
    }

BOOL_HOOK(kConstruct, "construct 0x1A2C7F0 (register island)")
BOOL_HOOK(kGridInit, "fine grid 0x1B926F0")
BOOL_HOOK(kKontorRect, "Kontor rect 0x1B94BD0")
BOOL_HOOK(kIrrigInit, "irrigation init 0x1A4C510")
BOOL_HOOK(kIslandGrid, "island grid 0x1B98C80 (protected)")
BOOL_HOOK(kBlockGrid, "block grid 0x1B979B0 (protected)")
BOOL_HOOK(kObjReg, "object registration 0x1A499D0")
BOOL_HOOK(kSub48DC0, "planner step 0x1A48DC0")
BOOL_HOOK(kCityBlock, "city block 0x1A49400 (needs type-2 cells)")
BOOL_HOOK(kSub48740, "planner step 0x1A48740")
BOOL_HOOK(kSubA5A0, "island grid step 0x1B9A5A0")

// Irrigation plan: before it runs, dump the island's registered objects (0x60-byte records built by 0x1A499D0,
// vector at [[irrigationPlanner+8]+0xB8]+0x10..0x18). The plan only keeps records whose word +0x5C == 4 and fails
// at once if there are none. Record: +0 qword id, +0x10 dword, +0x14/+0x18 float x/z, +0x1C byte rotation,
// +0x30 and +0x3C two connector points {int x, int z, byte valid}.
static void DumpRegisteredObjects(void* irrPlanner)
{
    BYTE* planner = Rd<BYTE*>((BYTE*)irrPlanner + 8);
    BYTE* list = planner ? Rd<BYTE*>(planner + 0xB8) : nullptr;
    BYTE* b = list ? Rd<BYTE*>(list + 0x10) : nullptr;
    BYTE* e = list ? Rd<BYTE*>(list + 0x18) : nullptr;
    if (!b || !e || e < b) {
        Log("      registered objects: list not readable");
        return;
    }
    size_t n = (size_t)(e - b) / 0x60;
    int hist[16] = {}, other = 0;
    for (size_t i = 0; i < n; ++i) {
        WORD t = Rd<WORD>(b + i * 0x60 + 0x5C);
        if (t < 16) hist[t]++; else other++;
    }
    Log("      registered objects: %zu   by kind (+0x5C): 0:%d 1:%d 2:%d 3:%d 4:%d 5:%d 6:%d 7:%d 8:%d 9:%d 10:%d 11:%d 12:%d >=13:%d",
        n, hist[0], hist[1], hist[2], hist[3], hist[4], hist[5], hist[6], hist[7], hist[8], hist[9], hist[10], hist[11], hist[12],
        hist[13] + hist[14] + hist[15] + other);
    for (size_t i = 0; i < n && i < 400; ++i) {
        BYTE* r = b + i * 0x60;
        Log("        obj %3zu kind %2u id %016llX d10 %08X pos (%.1f, %.1f) rot %u conn (%d,%d,%u) (%d,%d,%u)", i, Rd<WORD>(r + 0x5C),
            (unsigned long long)Rd<uint64_t>(r), Rd<DWORD>(r + 0x10), Rd<float>(r + 0x14), Rd<float>(r + 0x18), Rd<BYTE>(r + 0x1C),
            Rd<int>(r + 0x30), Rd<int>(r + 0x34), Rd<BYTE>(r + 0x38), Rd<int>(r + 0x3C), Rd<int>(r + 0x40), Rd<BYTE>(r + 0x44));
    }
}

static void* g_curIrrPlanner; // set by the irrigation plan hook, read by the route search hook (same thread)

// Planner fine grid ([islandPlanner+0x98]): origin +0x14/+0x18, size +0x24/+0x28, bytes +0x30, low 6 bits = type
// (0 free, 1 free but not reachable from the Kontor, 0xD/0xE blocked/water, 0x19 flood mark).
static void DrawFineGrid(const char* label, int cx, int cz)
{
    BYTE* planner = g_curIrrPlanner ? Rd<BYTE*>((BYTE*)g_curIrrPlanner + 8) : nullptr;
    BYTE* grid = planner ? Rd<BYTE*>(planner + 0x98) : nullptr;
    if (!grid)
        return;
    int ox = Rd<int>(grid + 0x14), oz = Rd<int>(grid + 0x18), w = Rd<int>(grid + 0x24), h = Rd<int>(grid + 0x28);
    BYTE* data = Rd<BYTE*>(grid + 0x30);
    Log("          %s grid around (%d,%d): rows z+7..z-7, cols x-7..x+7; . free  1 free-unreachable  d/e blocked  * centre", label, cx, cz);
    for (int dz = 7; dz >= -7; --dz) {
        char row[64];
        int n = 0;
        for (int dx = -7; dx <= 7; ++dx) {
            int gx = cx + dx - ox, gz = cz + dz - oz;
            char ch = ' ';
            if (gx >= 0 && gz >= 0 && gx < w && gz < h && data) {
                BYTE v = Rd<BYTE>(data + (size_t)gz * w + gx) & 0x3F;
                ch = v == 0 ? '.' : v == 1 ? '1' : v == 0xD ? 'd' : v == 0xE ? 'e' : v == 0x19 ? 'f' : "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!?"[v];
            }
            if (dx == 0 && dz == 0)
                ch = '*';
            row[n++] = ch;
        }
        row[n] = 0;
        Log("            %s", row);
    }
}

// The irrigation plan reads: obj = [[islandPlanner+0x90]]; table = [obj+0xD0] (or static default); entry =
// 0x1418C6F50(table, word [obj+0xC0]) = table[idx] for idx <= 7, else the static default at [0x146420078];
// then GUID [entry+0x38] -> asset -> property 0x308 (fails without it) -> value +0x18 (route limit = value - 25?).
static void DumpRegionTable(void* irrPlanner)
{
    BYTE* planner = Rd<BYTE*>((BYTE*)irrPlanner + 8);
    BYTE* ctx = planner ? Rd<BYTE*>(planner + 0x90) : nullptr;
    BYTE* obj = ctx ? Rd<BYTE*>(ctx) : nullptr;
    if (!obj) {
        Log("      region table: owner not readable");
        return;
    }
    WORD idx = Rd<WORD>(obj + 0xC0);
    BYTE* table = Rd<BYTE*>(obj + 0xD0);
    if (!table)
        table = g_base + 0x62D7238;
    BYTE* def = Rd<BYTE*>(g_base + 0x6420078);
    BYTE* entry = (idx <= 7 && Rd<BYTE*>(table + 8 + idx * 8)) ? Rd<BYTE*>(table + 8 + idx * 8) : def;
    Log("      region table: owner word +0xB8 %u, index word +0xC0 = %u -> entry %p%s, GUID +0x38 = %u", Rd<WORD>(obj + 0xB8), idx, entry,
        entry == def ? " (DEFAULT)" : "", entry ? Rd<DWORD>(entry + 0x38) : 0);
    for (int i = 0; i < 8; ++i) {
        BYTE* e = Rd<BYTE*>(table + 8 + i * 8);
        Log("        table[%d] = %p  GUID +0x38 = %u%s", i, e, e ? Rd<DWORD>(e + 0x38) : 0, e == entry ? "   <- used" : "");
    }
    Log("        default = %p  GUID +0x38 = %u", def, def ? Rd<DWORD>(def + 0x38) : 0);
}

// Resolve GUID -> asset ([0x1462DA330]->vtable[3]) -> property 0x308 (0x14202AA90) -> dword +0x18, like the plan does.
static void LogProperty308(const char* label, DWORD guid)
{
    if (!guid)
        return;
    using GetAsset = void*(__fastcall*)(void*, DWORD);
    using GetProp = BYTE*(__fastcall*)(void*);
    void* mgr = Rd<void*>(g_base + 0x62DA330);
    void** vt = mgr ? Rd<void**>(mgr) : nullptr;
    GetAsset get = vt ? Rd<GetAsset>(vt + 3) : nullptr;
    if (!get)
        return;
    void* asset = get(mgr, guid);
    BYTE* prop = asset ? reinterpret_cast<GetProp>(g_base + 0x202AA90)(asset) : nullptr;
    Log("        %s: GUID %u -> asset %p -> property 0x308 %p -> +0x18 = %u (+0x1C = %u, +0x20 = %u)", label, guid, asset, prop,
        prop ? Rd<DWORD>(prop + 0x18) : 0, prop ? Rd<DWORD>(prop + 0x1C) : 0, prop ? Rd<DWORD>(prop + 0x20) : 0);
}

static void DumpRegionValues(void* irrPlanner)
{
    BYTE* planner = Rd<BYTE*>((BYTE*)irrPlanner + 8);
    BYTE* ctx = planner ? Rd<BYTE*>(planner + 0x90) : nullptr;
    BYTE* obj = ctx ? Rd<BYTE*>(ctx) : nullptr;
    if (!obj)
        return;
    WORD idx = Rd<WORD>(obj + 0xC0);
    BYTE* table = Rd<BYTE*>(obj + 0xD0);
    if (!table)
        table = g_base + 0x62D7238;
    BYTE* def = Rd<BYTE*>(g_base + 0x6420078);
    BYTE* entry = (idx <= 7 && Rd<BYTE*>(table + 8 + idx * 8)) ? Rd<BYTE*>(table + 8 + idx * 8) : def;
    LogProperty308("used entry", entry ? Rd<DWORD>(entry + 0x38) : 0);
    BYTE* africa = Rd<BYTE*>(table + 8 + 4 * 8);
    LogProperty308("table[4] (Africa?)", africa ? Rd<DWORD>(africa + 0x38) : 0);
}

static uint64_t __fastcall H_kIrrigPlan(void* a, void* b, void* c, void* d)
{
    if (Depth() > 0) {
        g_curIrrPlanner = a;
        DumpRegionTable(a);
        DumpRegionValues(a);
        Log("      irrigation planner flags +0x154 = 0x%02X", Rd<BYTE>((BYTE*)a + 0x154));
        DumpRegisteredObjects(a);
    }
    uint64_t r = g_orig[kIrrigPlan](a, b, c, d);
    if (Depth() > 0)
        Log("      %-44s -> %d", "irrigation plan 0x1A4DD90", (int)(r & 0xFF));
    return r;
}

// Second exit of the irrigation plan: 0x1A648D0 is called per candidate source (5 arguments).
using Fn5 = uint64_t(__fastcall*)(void*, void*, void*, void*, void*);
static uint64_t __fastcall H_kIrrigPath(void* a, void* b, void* c, void* d, void* e)
{
    uint64_t r = reinterpret_cast<Fn5>(g_orig[kIrrigPath])(a, b, c, d, e);
    if (Depth() > 0) {
        // b = start array (qwords: low x, high z; count at +0xF0), c -> pointer to the goal (qword x,z)
        int nStart = Rd<int>((BYTE*)b + 0xF0);
        int sx = Rd<int>(b), sz = Rd<int>((BYTE*)b + 4);
        BYTE* goal = Rd<BYTE*>(c);
        int gx = goal ? Rd<int>(goal) : 0, gz = goal ? Rd<int>(goal + 4) : 0;
        static int s_drawn;
        Log("        irrigation candidate 0x1A648D0 -> %d   start (%d,%d) [%d starts]  goal (%d,%d)", (int)(r & 0xFF), sx, sz, nStart, gx, gz);
        if (!(r & 0xFF) && s_drawn < 40) {
            ++s_drawn;
            DrawFineGrid("start", sx, sz);
            DrawFineGrid("goal", gx, gz);
        }
    }
    return r;
}

// Ring flood: needs a free tile next to the Kontor rect with >= 20 connected free tiles.
static uint64_t __fastcall H_kRingFlood(void* grid, void* rect, void* c, void* d)
{
    uint64_t r = g_orig[kRingFlood](grid, rect, c, d);
    if (Depth() > 0) {
        int q[4] = {};
        ReadMem(rect, q, sizeof(q));
        Log("      %-44s -> %d   Kontor rect (%d,%d)-(%d,%d)", "ring flood >=20 free 0x1B955B0", (int)(r & 0xFF), q[0], q[1], q[2], q[3]);
    }
    return r;
}

// Returns the Kontor GUID for (island, participant); 0 = TrySettle fails at once.
static uint64_t __fastcall H_kKontorGuid(void* island, void* participant, void* c, void* d)
{
    uint64_t r = g_orig[kKontorGuid](island, participant, c, d);
    if (Depth() > 0)
        Log("      %-44s -> GUID %u (participant %u)", "Kontor GUID 0x0B0CD70 (protected)", (unsigned)(r & 0xFFFFFFFF), (unsigned)((uintptr_t)participant & 0xFFFF));
    return r;
}

static uint64_t __fastcall H_kPlan(void* self, void* out, void* params, void* d)
{
    uint64_t r = g_orig[kPlan](self, out, params, d);
    if (Depth() > 0)
        Log("    %-46s -> %d", "plan 0x1A28240", (int)Rd<BYTE>((BYTE*)out + 0x20));
    return r;
}

// The six sub-planners of the island planner, called through vtable slot 1 in the planner init.
struct SubPatch { void* vtable; Fn orig; };
static SubPatch g_sub[32];
static int g_subCount;

static uint64_t __fastcall H_SubPlanner(void* obj, void* b, void* c, void* d)
{
    void* vt = Rd<void*>(obj);
    Fn orig = nullptr;
    for (int i = 0; i < g_subCount; ++i)
        if (g_sub[i].vtable == vt)
            orig = g_sub[i].orig;
    if (!orig)
        return 0; // cannot happen: only patched vtables point here
    uint64_t r = orig(obj, b, c, d);
    if (Depth() > 0)
        Log("      sub-planner vtable rva 0x%07X init (rva 0x%07X)        -> %d", Rva(vt), Rva((void*)orig), (int)(r & 0xFF));
    return r;
}

static void PatchSubPlanners(void* planner)
{
    BYTE* subs = Rd<BYTE*>((BYTE*)planner + 0xC0);
    if (!subs)
        return;
    EnterCriticalSection(&g_cs);
    for (int i = 0; i < 6; ++i) {
        void* obj = Rd<void*>(subs + 0xA8 + 8 * i);
        void** vt = Rd<void**>(obj);
        if (!vt)
            continue;
        bool known = false;
        for (int k = 0; k < g_subCount; ++k)
            known |= g_sub[k].vtable == vt;
        if (known || g_subCount >= 32)
            continue;
        Fn orig = Rd<Fn>(vt + 1);
        if (!orig || (void*)orig == (void*)&H_SubPlanner)
            continue;
        DWORD old, tmp;
        if (!VirtualProtect(vt + 1, 8, PAGE_READWRITE, &old))
            continue;
        g_sub[g_subCount++] = {vt, orig};
        vt[1] = (void*)&H_SubPlanner;
        VirtualProtect(vt + 1, 8, old, &tmp);
        if (g_log)
            fprintf(g_log, "                    (sub-planner %d: vtable rva 0x%07X, init rva 0x%07X hooked)\n", i, Rva(vt), Rva((void*)orig));
    }
    LeaveCriticalSection(&g_cs);
}

static uint64_t __fastcall H_kPlannerInit(void* planner, void* params, void* c, void* d)
{
    if (Depth() > 0)
        PatchSubPlanners(planner);
    uint64_t r = g_orig[kPlannerInit](planner, params, c, d);
    if (Depth() > 0)
        Log("    %-46s -> %d   (area %u, Kontor GUID %u, approach %u)", "island planner init 0x1A43FA0", (int)(r & 0xFF),
            Rd<WORD>(params), Rd<DWORD>((BYTE*)params + 4), Rd<BYTE>((BYTE*)params + 8));
    return r;
}

static volatile LONG g_attempts;

static uint64_t __fastcall H_kTrySettle(void* m, void* b, void* c, void* d)
{
    LONG n = InterlockedIncrement(&g_attempts);
    BYTE* ai = Rd<BYTE*>(Rd<BYTE*>(Rd<BYTE*>((BYTE*)m + 0x60) + 8));
    Log("TrySettle #%ld  participant %u  area %u  approach %u  Kontor (%.1f, %.1f) rot %u  recommended (%.1f, %.1f)  coastline %llX",
        n, ai ? Rd<WORD>(ai + 0xB8) : 0xFFFF, Rd<WORD>((BYTE*)m + 0x18), Rd<BYTE>((BYTE*)m + 0x1A), Rd<float>((BYTE*)m + 0x38),
        Rd<float>((BYTE*)m + 0x3C), Rd<BYTE>((BYTE*)m + 0x40), Rd<float>((BYTE*)m + 0x44), Rd<float>((BYTE*)m + 0x48),
        (unsigned long long)Rd<uint64_t>((BYTE*)m + 0x28));
    SetDepth(Depth() + 1);
    uint64_t r = g_orig[kTrySettle](m, b, c, d);
    SetDepth(Depth() - 1);
    Log("TrySettle #%ld result %d%s", n, (int)(r & 0xFF), (r & 0xFF) ? "  SETTLED" : "  -> coast error");
    return r;
}

static HookSite g_sites[kCount] = {
    {"TrySettle", 0x1A379B0, {0x48, 0x89, 0x5C, 0x24, 0x18, 0x48, 0x89, 0x74, 0x24, 0x20, 0x55, 0x57, 0x41, 0x54, 0x41, 0x56}, 16, 16, (void*)&H_kTrySettle},
    {"plan", 0x1A28240, {0x48, 0x89, 0x5C, 0x24, 0x18, 0x48, 0x89, 0x54, 0x24, 0x10, 0x55, 0x56, 0x57, 0x48, 0x83, 0xEC, 0x40}, 17, 17, (void*)&H_kPlan},
    {"planner init", 0x1A43FA0, {0x48, 0x89, 0x5C, 0x24, 0x18, 0x48, 0x89, 0x54, 0x24, 0x10, 0x55, 0x56, 0x57, 0x41, 0x54}, 15, 15, (void*)&H_kPlannerInit},
    {"construct", 0x1A2C7F0, {0x48, 0x8B, 0xC4, 0x48, 0x89, 0x58, 0x08, 0x55, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55}, 14, 14, (void*)&H_kConstruct},
    {"Kontor GUID (stub)", 0x0B0CD70, {0xE9}, 1, 0, (void*)&H_kKontorGuid},
    {"fine grid", 0x1B926F0, {0x40, 0x55, 0x53, 0x56, 0x57, 0x41, 0x56, 0x48, 0x8D, 0x6C, 0x24, 0xC9, 0x48, 0x81, 0xEC, 0xB0, 0x00, 0x00, 0x00}, 19, 19, (void*)&H_kGridInit},
    {"Kontor rect", 0x1B94BD0, {0x48, 0x8B, 0xC4, 0x4C, 0x89, 0x48, 0x20, 0x4C, 0x89, 0x40, 0x18, 0x55, 0x53, 0x56, 0x57}, 15, 15, (void*)&H_kKontorRect},
    {"ring flood", 0x1B955B0, {0x40, 0x55, 0x53, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56, 0x41, 0x57, 0x48, 0x8D, 0xAC, 0x24, 0x68, 0xFF, 0xFF, 0xFF}, 21, 21, (void*)&H_kRingFlood},
    {"irrigation init", 0x1A4C510, {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x6C, 0x24, 0x18, 0x56, 0x57, 0x41, 0x56}, 14, 14, (void*)&H_kIrrigInit},
    {"island grid (stub)", 0x1B98C80, {0xE9}, 1, 0, (void*)&H_kIslandGrid},
    {"block grid (stub)", 0x1B979B0, {0xE9}, 1, 0, (void*)&H_kBlockGrid},
    {"object registration", 0x1A499D0, {0x48, 0x8B, 0xC4, 0x48, 0x89, 0x48, 0x08, 0x55, 0x53, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55}, 15, 15, (void*)&H_kObjReg},
    {"step 1A48DC0", 0x1A48DC0, {0x48, 0x8B, 0xC4, 0x48, 0x89, 0x48, 0x08, 0x53, 0x55, 0x57, 0x41, 0x55, 0x41, 0x57}, 14, 14, (void*)&H_kSub48DC0},
    {"city block", 0x1A49400, {0x48, 0x89, 0x4C, 0x24, 0x08, 0x53, 0x55, 0x56, 0x57, 0x48, 0x83, 0xEC, 0x48, 0x48, 0x8B, 0x41, 0x08}, 17, 17, (void*)&H_kCityBlock},
    {"step 1A48740", 0x1A48740, {0x48, 0x8B, 0xC4, 0x48, 0x89, 0x48, 0x08, 0x55, 0x53, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55}, 15, 15, (void*)&H_kSub48740},
    {"step 1B9A5A0", 0x1B9A5A0, {0x48, 0x8B, 0xC4, 0x48, 0x89, 0x48, 0x08, 0x55, 0x53, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55}, 15, 15, (void*)&H_kSubA5A0},
    {"irrigation plan", 0x1A4DD90, {0x48, 0x8B, 0xC4, 0x48, 0x89, 0x48, 0x08, 0x55, 0x53, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55}, 15, 15, (void*)&H_kIrrigPlan},
    {"irrigation candidate", 0x1A648D0, {0x48, 0x89, 0x5C, 0x24, 0x18, 0x4C, 0x89, 0x4C, 0x24, 0x20, 0x48, 0x89, 0x54, 0x24, 0x10}, 15, 15, (void*)&H_kIrrigPath},
};

// Executable memory within +-2 GB of 'anchor' (for redirecting a rel32 jump).
static BYTE* AllocNear(BYTE* anchor)
{
    SYSTEM_INFO si;
    GetSystemInfo(&si);
    const uintptr_t gran = si.dwAllocationGranularity;
    for (uintptr_t step = 1; step < 0x7000; ++step) {
        for (int dir = -1; dir <= 1; dir += 2) {
            uintptr_t a = ((uintptr_t)anchor & ~(gran - 1)) + dir * (intptr_t)(step * gran);
            void* p = VirtualAlloc((void*)a, 4096, MEM_RESERVE | MEM_COMMIT, PAGE_EXECUTE_READWRITE);
            if (p) {
                intptr_t dist = (BYTE*)p - anchor;
                if (dist > -0x7FFF0000LL && dist < 0x7FFF0000LL)
                    return (BYTE*)p;
                VirtualFree(p, 0, MEM_RELEASE);
            }
        }
    }
    return nullptr;
}

static bool Install(HookSite& h, Fn* orig)
{
    BYTE* target = g_base + h.rva;
    if (memcmp(target, h.sig, (size_t)h.sigLen) != 0) {
        Log("  %-22s signature not found, skipped", h.name);
        return false;
    }
    DWORD old, tmp;
    if (h.stolen == 0) {
        // protected stub: jmp rel32 into .text1. Point the rel32 at a near trampoline that jumps to the hook.
        int32_t rel = Rd<int32_t>(target + 1);
        BYTE* real = target + 5 + rel;
        BYTE* tramp = AllocNear(target);
        if (!tramp) {
            Log("  %-22s no near memory, skipped", h.name);
            return false;
        }
        tramp[0] = 0xFF;
        tramp[1] = 0x25;
        memset(tramp + 2, 0, 4);
        uint64_t dest = (uint64_t)h.hook;
        memcpy(tramp + 6, &dest, 8);
        *orig = (Fn)real;
        int32_t newRel = (int32_t)(tramp - (target + 5));
        if (!VirtualProtect(target + 1, 4, PAGE_EXECUTE_READWRITE, &old))
            return false;
        memcpy(target + 1, &newRel, 4);
        VirtualProtect(target + 1, 4, old, &tmp);
        FlushInstructionCache(GetCurrentProcess(), target, 5);
        Log("  %-22s hooked (stub -> rva 0x%07X)", h.name, Rva(real));
        return true;
    }
    BYTE* tramp = static_cast<BYTE*>(VirtualAlloc(nullptr, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE));
    if (!tramp)
        return false;
    memcpy(tramp, target, (size_t)h.stolen);
    tramp[h.stolen] = 0xFF;
    tramp[h.stolen + 1] = 0x25;
    memset(tramp + h.stolen + 2, 0, 4);
    uint64_t back = (uint64_t)(target + h.stolen);
    memcpy(tramp + h.stolen + 6, &back, 8);
    BYTE jump[14] = {0xFF, 0x25, 0, 0, 0, 0};
    uint64_t dest = (uint64_t)h.hook;
    memcpy(jump + 6, &dest, 8);
    if (!VirtualProtect(target, (size_t)h.stolen, PAGE_EXECUTE_READWRITE, &old)) {
        VirtualFree(tramp, 0, MEM_RELEASE);
        return false;
    }
    *orig = (Fn)tramp;
    memcpy(target, jump, sizeof(jump));
    memset(target + sizeof(jump), 0x90, (size_t)h.stolen - sizeof(jump));
    VirtualProtect(target, (size_t)h.stolen, old, &tmp);
    FlushInstructionCache(GetCurrentProcess(), target, (size_t)h.stolen);
    Log("  %-22s hooked", h.name);
    return true;
}

static DWORD WINAPI InstallThread(void*)
{
    Sleep(20000);
    Log("Installing hooks (exe base %p)", g_base);
    int ok = 0;
    // TrySettle last, so no attempt runs while the planner hooks are half installed.
    for (int i = kCount - 1; i >= 0; --i)
        ok += Install(g_sites[i], &g_orig[i]) ? 1 : 0;
    Log("%d of %d hooks installed. Waiting for AI settle attempts.", ok, (int)kCount);
    return 0;
}

static bool IsGameProcess()
{
    wchar_t exe[MAX_PATH];
    GetModuleFileNameW(nullptr, exe, MAX_PATH);
    const wchar_t* name = wcsrchr(exe, L'\\');
    name = name ? name + 1 : exe;
    if (_wcsicmp(name, L"Anno1800.exe") != 0)
        return false;
    return wcsstr(GetCommandLineW(), L"--type=") == nullptr; // not a CEF helper process
}

// The game is started twice (a short-lived launcher hand-off instance first), so the game log is opened for
// shared appending: with an exclusive handle the second, real game process could not log at all (2026-11-24).
static FILE* OpenLogNextToDll(const wchar_t* fileName, bool append)
{
    wchar_t path[MAX_PATH];
    GetModuleFileNameW(g_self, path, MAX_PATH);
    wchar_t* slash = wcsrchr(path, L'\\');
    if (slash)
        slash[1] = 0;
    wcscat_s(path, fileName);
    return _wfsopen(path, append ? L"a" : L"w", _SH_DENYNO);
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID)
{
    if (reason == DLL_PROCESS_ATTACH) {
        g_self = inst;
        DisableThreadLibraryCalls(inst);
        InitializeCriticalSection(&g_cs);
        g_tls = TlsAlloc();
        if (IsGameProcess()) {
            g_base = reinterpret_cast<BYTE*>(GetModuleHandleW(nullptr));
            g_log = OpenLogNextToDll(L"ai_settle_diag.log", true);
            Log("=== ai_settle_diag loaded (version.dll proxy) in %ls, hooks in 20 s", GetCommandLineW());
            HANDLE t = CreateThread(nullptr, 0, InstallThread, nullptr, 0, nullptr);
            if (t)
                CloseHandle(t);
        }
    }
    return TRUE;
}

// rundll32 version.dll,SelfTest <path to Anno1800.exe>
extern "C" __declspec(dllexport) void CALLBACK SelfTest(HWND, HINSTANCE, LPSTR cmdLine, int)
{
    g_log = OpenLogNextToDll(L"ai_settle_diag_selftest.log", false);
    char path[MAX_PATH] = {};
    if (cmdLine)
        strncpy_s(path, cmdLine, _TRUNCATE);
    for (char* p = path; *p; ++p)
        if (*p == '"')
            memmove(p, p + 1, strlen(p));
    HANDLE f = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ, nullptr, OPEN_EXISTING, 0, nullptr);
    if (f == INVALID_HANDLE_VALUE) {
        Log("cannot open %s (%lu)", path, GetLastError());
        return;
    }
    HANDLE map = CreateFileMappingA(f, nullptr, PAGE_READONLY | SEC_IMAGE, 0, 0, nullptr);
    BYTE* base = map ? static_cast<BYTE*>(MapViewOfFile(map, FILE_MAP_READ, 0, 0, 0)) : nullptr;
    if (!base) {
        Log("cannot map %s as image (%lu)", path, GetLastError());
        return;
    }
    g_base = base;
    int ok = 0;
    for (int i = 0; i < kCount; ++i) {
        HookSite& h = g_sites[i];
        bool match = memcmp(base + h.rva, h.sig, (size_t)h.sigLen) == 0;
        if (match && h.stolen == 0)
            Log("  %-22s rva 0x%07X OK (stub -> rva 0x%07X)", h.name, h.rva, Rva(base + h.rva + 5 + Rd<int32_t>(base + h.rva + 1)));
        else
            Log("  %-22s rva 0x%07X %s", h.name, h.rva, match ? "OK" : "SIGNATURE MISMATCH");
        ok += match;
    }
    Log("Self-test: %d of %d hook signatures match.", ok, (int)kCount);
    UnmapViewOfFile(base);
    CloseHandle(map);
    CloseHandle(f);
}
