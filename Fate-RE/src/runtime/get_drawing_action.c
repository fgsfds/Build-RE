extern short _PlotAct;
extern short _getplotaction(void);
#pragma aux _getplotaction modify exact [eax];

short _getplotaction(void)
{
    switch (_PlotAct) {
    case 0:
    default:
        return 3;
    case 1:
        return 4;
    case 2:
        return 1;
    case 3:
        return 0;
    }
}

short _setplotaction(short action)
{
    short previous = _getplotaction();
    switch (action) {
    case 4:
        _PlotAct = 1;
        break;
    case 1:
        _PlotAct = 2;
        break;
    case 0:
        _PlotAct = 3;
        break;
    case 2:
    case 3:
    default:
        _PlotAct = 0;
        break;
    }
    return previous;
}
