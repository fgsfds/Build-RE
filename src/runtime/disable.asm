; Interrupt flag control used by the Build video driver.
bits 32
segment _TEXT public use32 class=CODE align=1
global _disable_

_disable_:
    cli
    ret

segment CONST  public use32 class=DATA align=4
segment CONST2 public use32 class=DATA align=4
segment _DATA  public use32 class=DATA align=4
group DGROUP CONST CONST2 _DATA
