; The resident PCM tables each start one byte into a dword-aligned
; lock range. Keep the ordinary C return objects as build controls.
.386
_TEXT segment dword public use32 'CODE'
assume cs:_TEXT
ifdef INPUT_MIXER
public audio_input_region_start_
audio_input_region_start_:
else
public audio_output_region_start_
audio_output_region_start_:
endif
    ret
_TEXT ends
end
