; One uninitialized voice contribution with the original public names.
.386
_BSS segment dword public use32 'BSS'
public _sNETRecordSettings
_sNETRecordSettings       dd 4 dup (?)
public _sNETPlaySettings
_sNETPlaySettings         dd 4 dup (?)
public _hNETRecordDriver
_hNETRecordDriver         dd ?
public _hNETPlayDriver
_hNETPlayDriver           dd ?
public _sNETRecordDriver
_sNETRecordDriver         dd 19 dup (?)
public _sNETPlayDriver
_sNETPlayDriver           dd 19 dup (?)
public _hNETRecordTimer
_hNETRecordTimer          dd ?
public _hNETPlayTimer
_hNETPlayTimer            dd ?
public _sNETRecordSample
_sNETRecordSample         dd 29 dup (?)
public _sNETPlaySample
_sNETPlaySample           dd 29 dup (?)
public _wNETNodes
_wNETNodes                dd ?
public _wNETSocket
_wNETSocket               dd ?
public _wNETRecordBufferSize
_wNETRecordBufferSize     dd ?
public _wNETVoiceBufferSize
_wNETVoiceBufferSize      dd ?
public _wNETDMABufferSize
_wNETDMABufferSize        dd ?
public _wNETVoiceBuffers
_wNETVoiceBuffers         dd ?
public _wNETTimerRate
_wNETTimerRate            dd ?
public _wNETSampleRate
_wNETSampleRate           dd ?
public _wNETRecordDeviceID
_wNETRecordDeviceID       dd ?
public _wNETPlayDeviceID
_wNETPlayDeviceID         dd ?
public _wNETRecordEnableFlag
_wNETRecordEnableFlag     dd ?
public _wNETASyncFlag
_wNETASyncFlag            dd ?
public _wNETInfoFlag
_wNETInfoFlag             dd ?
public _wNETQuietFlag
_wNETQuietFlag            dd ?
public _wNETAutoSettingsFlag
_wNETAutoSettingsFlag     dd ?
public _wNETAutoDetectFlag
_wNETAutoDetectFlag       dd ?
public _wNETDebugFlag
_wNETDebugFlag            dd ?
_BSS ends
DGROUP group _BSS
end
