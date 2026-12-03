extern void *Z_GetZonePtr(int zone);
extern void Z_SetZonePtr(int zone, void *ptr);
extern void Z_FreeZone(int zone);
extern void _nfree(void *ptr);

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
