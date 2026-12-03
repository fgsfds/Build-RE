extern int nGrenadeCount;
extern short GrenadeFree[50];
extern int nGrenadesFree;

void InitGrenades(void) {
    short i;
    nGrenadeCount = 0;
    for (i = 0; (int)i < 50; i++) {
        GrenadeFree[i] = i;
    }
    nGrenadesFree = i;
}

short GrabGrenade(void) {
    nGrenadesFree--;
    return GrenadeFree[nGrenadesFree];
}
