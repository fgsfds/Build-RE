extern void *Z_GetZonePtr(int zone);
extern void Z_SetZonePtr(int zone, void *ptr);
extern int Z_GetFreeZone(void);
extern void *Z_AllocateZone(int zone, long size);
extern void Z_FreeZone(int zone);
extern void _nfree(void *ptr);

int Z_Init(long size) {
    int zone = Z_GetFreeZone();
    void *ptr = Z_AllocateZone(zone, size);
    Z_SetZonePtr(zone, ptr);
    return zone;
}

void Z_ShutDownZone(int zone) {
    if (Z_GetZonePtr(zone) != 0) {
        Z_FreeZone(zone);
        _nfree(Z_GetZonePtr(zone));
        Z_SetZonePtr(zone, 0);
    }
}

void Z_ShutDown(void) {
    int i;
    for (i = 0; i < 8; i++) {
        if (Z_GetZonePtr(i) != 0) {
            Z_FreeZone(i);
            _nfree(Z_GetZonePtr(i));
            Z_SetZonePtr(i, 0);
        }
    }
}
