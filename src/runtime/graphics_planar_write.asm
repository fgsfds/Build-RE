; Upload planar bitmap pixels and restore the VGA sequencer plane mask.
BITS 32
ORG 0x7229f

__PlotAct equ 0x16c9f

%include "src/runtime/rr.inc"
%include "src/runtime/egawrite.inc"
