"""Strict OMF32 CODE/DATA leaves and qualified external binding forms."""

from dataclasses import dataclass, replace
from hashlib import sha256
import re

DATA_LEAF_LIMIT = 1 << 20


@dataclass(frozen=True)
class Rel32Binding:
    offset: int
    symbol: str
    define: str
    target_source: str


def rel32_bindings(records):
    if not isinstance(records, list):
        raise ValueError("Relative declarations must be a list")
    result = []
    for record in records:
        if not isinstance(record, dict) or set(record) != {"offset", "symbol", "define", "target_source"}:
            raise ValueError("Unexpected rel32 declaration fields")
        binding = Rel32Binding(**record)
        if (type(binding.offset) is not int or binding.offset < 0 or
                not isinstance(binding.symbol, str) or not binding.symbol or
                not isinstance(binding.define, str) or
                not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", binding.define) or
                not isinstance(binding.target_source, str) or not binding.target_source):
            raise ValueError("Invalid rel32 declaration")
        result.append(binding)
    result.sort(key=lambda item: item.offset)
    if not result or any(a.offset+4 > b.offset for a, b in zip(result, result[1:])):
        raise ValueError("Missing or overlapping rel32 declarations")
    return tuple(result)


@dataclass(frozen=True)
class Rel32Fragment:
    data: bytes
    bindings: tuple

    def __len__(self):
        return len(self.data)

    def bind(self, defines):
        """NASM call definitions are target offsets relative to the fragment."""
        code = bytearray(self.data)
        for binding in self.bindings:
            if type(binding.offset) is not int or binding.offset < 0 or binding.offset+4 > len(code):
                raise ValueError("Relative operand lies outside the fragment")
            if isinstance(defines, dict):
                target = defines.get(binding.define)
                if type(target) is not int:
                    raise ValueError(f"Missing integer binding {binding.define}")
            else:
                prefix = "-D"+binding.define+"="
                values = [value[len(prefix):] for value in defines if value.startswith(prefix)]
                if len(values) != 1:
                    raise ValueError(f"Missing or ambiguous binding {binding.define}")
                target = int(values[0], 0)
            displacement = target - (binding.offset+4)
            if not -(1 << 31) <= displacement < (1 << 31):
                raise ValueError("Relative target is outside signed 32-bit reach")
            code[binding.offset:binding.offset+4] = displacement.to_bytes(4, "little", signed=True)
        return bytes(code)


@dataclass(frozen=True)
class Abs32Binding:
    offset: int
    symbol: str
    define: str
    target_source: str


def abs32_bindings(records):
    bindings = tuple(Abs32Binding(item.offset, item.symbol, item.define, item.target_source)
                     for item in rel32_bindings(records))
    if bindings == (VOICE_IDLE_SLOT,) or bindings in DOS_OPERANDS or bindings in ENGINE_OPERANDS:
        return bindings
    if any(b.symbol in ('_lot7p_stack_bottom','_lot7p_voice_runtime_flag_1') or b.define in ('STACK_BOTTOM','VOICE_RUNTIME_FLAG_1') for b in bindings):
        if bindings not in (STACK_DISTANCE_BINDINGS,VOICE_FLAG_BINDINGS):raise ValueError('Wrong runtime small-leaf declarations')
        return bindings
    if any(b.symbol in ('_lot7p_voice_state','_lot7p_voice_critical_depth') or b.define in ('STATE_332C','VOICE_CRITICAL_DEPTH') for b in bindings):
        if bindings not in (VOICE_RESET_BINDINGS,VOICE_INCREMENT_BINDINGS):raise ValueError('Wrong voice critical-state declarations')
        return bindings
    if len(bindings)==6:
        if bindings!=EXIT_REGISTER_BINDINGS:raise ValueError("Wrong exit-registration declarations")
        return bindings
    if len(bindings)==4:
        if bindings!=RUNTIME_CALLBACK_INIT_BINDINGS:raise ValueError("Wrong runtime callback initializer declarations")
        return bindings
    if len(bindings)==3:
        if bindings not in (HEAP_TAIL_BINDINGS,EXIT_DISPATCH_BINDINGS):raise ValueError('Wrong canonical three-operand absolute declarations')
        return bindings
    if len(bindings)==1 and bindings[0].offset==1:
        if bindings[0] not in {binding for binding, _ in SCALAR_GETTERS.values()}:
            raise ValueError('Wrong runtime getter declaration')
        return bindings
    if len(bindings) != 1 or bindings[0].offset not in (2, 36):
        raise ValueError("Only the observed fade-pointer and digit-table absolute operands are qualified")
    return bindings


@dataclass(frozen=True)
class Abs32Fragment:
    data: bytes
    bindings: tuple

    def __len__(self):
        return len(self.data)

    def bind(self, defines):
        code = bytearray(self.data)
        for binding in self.bindings:
            if type(binding.offset) is not int or binding.offset < 0 or binding.offset+4 > len(code):
                raise ValueError("Absolute operand lies outside the fragment")
            if isinstance(defines, dict):
                target = defines.get(binding.define)
                if type(target) is not int:
                    raise ValueError(f"Missing integer binding {binding.define}")
            else:
                prefix = "-D"+binding.define+"="
                values = [value[len(prefix):] for value in defines if value.startswith(prefix)]
                if len(values) != 1:
                    raise ValueError(f"Missing or ambiguous binding {binding.define}")
                target = int(values[0], 0)
            if not 0 <= target < (1 << 32):
                raise ValueError("Absolute target is outside unsigned 32-bit reach")
            code[binding.offset:binding.offset+4] = target.to_bytes(4, "little")
        return bytes(code)


@dataclass(frozen=True)
class Mixed32Binding:
    kind: str
    offset: int
    symbol: str
    define: str
    target_source: str
    symbol_addend: int = 0


def mixed32_bindings(records):
    required={'kind','offset','symbol','define','target_source'}
    pinned = pinned_mixed_bindings(records)
    if pinned:
        return pinned
    if (isinstance(records,list) and len(records)==11 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in MUSIC_CONFIG2_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=MUSIC_CONFIG2_BINDINGS:raise ValueError('Wrong music callback installer declarations')
        return bindings
    if (isinstance(records,list) and len(records)==15 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in MUSIC_CONFIG1_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=MUSIC_CONFIG1_BINDINGS:raise ValueError('Wrong optional music installer declarations')
        return bindings
    if (isinstance(records,list) and len(records)==2 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[10,15]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=MUSIC_REGISTER_BINDINGS:raise ValueError('Wrong music callback registration declarations')
        return bindings
    if (isinstance(records,list) and len(records)==6 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in FX03_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=FX03_BINDINGS:raise ValueError('Wrong FX03 declarations')
        return bindings
    if (isinstance(records,list) and len(records)==5 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in FX10_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=FX10_BINDINGS:raise ValueError('Wrong FX10 declarations')
        return bindings
    if (isinstance(records,list) and len(records)==6 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in FX12_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=FX12_BINDINGS:raise ValueError('Wrong FX12 declarations')
        return bindings
    if (isinstance(records,list) and len(records)==10 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in FX11_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=FX11_BINDINGS:raise ValueError('Wrong FX11 declarations')
        return bindings
    if (isinstance(records,list) and len(records)==6 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in FX05_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=FX05_BINDINGS:raise ValueError('Wrong FX05 declarations')
        return bindings
    if (isinstance(records,list) and len(records)==8 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in FX04_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=FX04_BINDINGS:raise ValueError('Wrong FX04 declarations')
        return bindings
    if (isinstance(records,list) and len(records)==7 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in FX09_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=FX09_BINDINGS:raise ValueError('Wrong FX09 declarations')
        return bindings
    if (isinstance(records,list) and len(records)==2 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records] in ([6,22],[6,25])):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings not in (VOICE_CONFIG_FIRST_BINDINGS,VOICE_CONFIG_SECOND_BINDINGS):raise ValueError('Wrong voice configuration declarations')
        return bindings
    if (isinstance(records,list) and len(records)==7 and all(isinstance(item,dict) and set(item)==required for item in records)
            and [item['offset'] for item in records]==[b.offset for b in FX01_BINDINGS]):
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if any(type(item['offset']) is not int for item in records) or bindings!=FX01_BINDINGS:raise ValueError('Wrong FX01 declarations')
        return bindings
    installer_form=(isinstance(records,list) and len(records)==4 and
        all(isinstance(item,dict) and set(item)==required|{'symbol_addend'} and
            type(item['offset']) is int and type(item['symbol_addend']) is int for item in records))
    if installer_form:
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if bindings not in VOICE_INSTALLER_BINDINGS.values():raise ValueError('Wrong voice installer declarations')
        return bindings
    callback_form=(isinstance(records,list) and len(records)==2 and
        all(isinstance(item,dict) and set(item)==required|{'symbol_addend'} and
            type(item['offset']) is int and type(item['symbol_addend']) is int for item in records))
    if callback_form:
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if bindings not in VOICE_CALLBACK_WRAPPER_BINDINGS.values():raise ValueError('Wrong callback wrapper declarations')
        return bindings
    voice_form=(isinstance(records,list) and len(records)==13 and
        all(isinstance(item,dict) and set(item)==required|{'symbol_addend'} and
            type(item['offset']) is int and type(item['symbol_addend']) is int
            for item in records))
    if voice_form:
        bindings=tuple(Mixed32Binding(**item) for item in records)
        if bindings!=VOICE_INIT_BINDINGS:raise ValueError('Wrong voice initializer declarations')
        return bindings
    addend_form=(isinstance(records,list) and len(records)==1 and isinstance(records[0],dict)
        and set(records[0])==required|{'symbol_addend'} and records[0]['kind']=='abs32'
        and type(records[0]['offset']) is int and records[0]['offset']==18
        and type(records[0]['symbol_addend']) is int and records[0]['symbol_addend']==6)
    if not isinstance(records,list) or any(not isinstance(item,dict) or
            set(item)!=(required|{'symbol_addend'} if addend_form else required) for item in records):
        raise ValueError('Mixed bindings require explicit qualified external declaration fields')
    base=rel32_bindings([{key:value for key,value in item.items() if key not in ('kind','symbol_addend')}
                         for item in records])
    kinds={item['offset']:item['kind'] for item in records}
    bindings=tuple(Mixed32Binding(kinds[item.offset],item.offset,item.symbol,item.define,
                   item.target_source,6 if addend_form else 0) for item in base)
    if addend_form:
        return bindings
    operands = [(item.kind, item.offset) for item in bindings]
    if operands==[(b.kind,b.offset) for b in CLOSE_STREAMS_BODY_BINDINGS]:
        if bindings!=CLOSE_STREAMS_BODY_BINDINGS:raise ValueError("Wrong shared close-helper declarations")
        return bindings
    if operands==[(b.kind,b.offset) for b in STANDARD_INIT_BINDINGS]:
        if bindings!=STANDARD_INIT_BINDINGS:raise ValueError("Wrong standard-stream initializer declarations")
        return bindings
    if operands==[(b.kind,b.offset) for b in REOPEN_STREAM_BINDINGS]:
        if bindings!=REOPEN_STREAM_BINDINGS:raise ValueError("Wrong reopen-stream declarations")
        return bindings
    if operands==[(b.kind,b.offset) for b in ENVIRONMENT_BINDINGS]:
        if bindings!=ENVIRONMENT_BINDINGS:raise ValueError('Wrong environment declarations')
        return bindings
    if operands==[(b.kind,b.offset) for b in MUSIC_ERROR_BINDINGS]:
        if bindings!=MUSIC_ERROR_BINDINGS:raise ValueError('Wrong music error-message declarations')
        return bindings
    if operands==[(b.kind,b.offset) for b in DISPATCH_ERROR_BINDINGS]:
        if bindings!=DISPATCH_ERROR_BINDINGS:raise ValueError('Wrong dispatch-error declarations')
        return bindings
    if operands==[(b.kind,b.offset) for b in SELECT_MUSIC_BINDINGS]:
        if bindings!=SELECT_MUSIC_BINDINGS:raise ValueError('Wrong music selector declarations')
        return bindings
    if operands==[(b.kind,b.offset) for b in MUSIC_OPERATION04_BINDINGS]:
        if bindings!=MUSIC_OPERATION04_BINDINGS:raise ValueError('Wrong music-operation04 declarations')
        return bindings
    if operands==[(b.kind,b.offset) for b in DMA_ERROR_BINDINGS]:
        if bindings!=DMA_ERROR_BINDINGS:raise ValueError('Wrong DMA error-message declarations')
        return bindings
    if operands==[(b.kind,b.offset) for b in DMA_VALIDATE_BINDINGS]:
        if bindings!=DMA_VALIDATE_BINDINGS:raise ValueError("Wrong DMA validator declarations")
        return bindings
    if operands==[(b.kind,b.offset) for b in VOICE_STARTUP_BINDINGS]:
        if bindings!=VOICE_STARTUP_BINDINGS:raise ValueError("Wrong voice startup declarations")
        return bindings
    if operands==[(b.kind,b.offset) for b in PATCH_VALIDATOR_BINDINGS]:
        if bindings!=PATCH_VALIDATOR_BINDINGS:raise ValueError("Wrong validator declarations")
        return bindings
    if operands in ([("rel32",14),("abs32",20)],[("rel32",4),("abs32",10)]):
        if bindings not in PATCH_IO_BINDINGS.values():raise ValueError("Patch IO requires canonical service and error bindings")
        return bindings
    if operands == [('rel32',15),('rel32',36),('rel32',49)]:
        if bindings!=HANDLE_LENGTH_BINDINGS:
            raise ValueError('File length requires three canonical calls to the same seek service')
        return bindings
    if operands == [('abs32',34),('rel32',114),('rel32',170),('rel32',243)]:
        if bindings!=STRING_INTEGER_BINDINGS:
            raise ValueError('Integer parser requires its canonical table and repeated errno/radix calls')
        return bindings
    if operands == [('rel32',13),('rel32',20)]:
        if len({(b.symbol,b.define,b.target_source) for b in bindings})!=1:
            raise ValueError('Voice pair requires two identical runtime helper bindings')
        return bindings
    if operands == [('abs32',9),('rel32',24),('abs32',30),('abs32',58),
                    ('rel32',74),('abs32',97),('abs32',115),('abs32',121),
                    ('abs32',132),('abs32',147),('abs32',152),('rel32',157),
                    ('abs32',162),('abs32',172),('rel32',188)]:
        identities = [(b.symbol,b.define,b.target_source) for b in bindings]
        unique = (0,1,3,4,5,6,7,8,9,10,11,13,14)
        if (identities[0] != identities[2] or identities[0] != identities[12] or
                any(len({getattr(bindings[i],key) for i in unique}) != 13
                    for key in ('symbol','define'))):
            raise ValueError('Fade starter requires thirteen externals and exact task repetitions')
        return bindings
    if operands == [('abs32',8),('abs32',14),('abs32',22),('abs32',28),
                    ('abs32',37),('rel32',42),('rel32',49),('abs32',55),
                    ('abs32',63),('abs32',77),('abs32',86),('rel32',91)]:
        identities = [(b.symbol,b.define,b.target_source) for b in bindings]
        if (any(identities[a] != identities[b] for a,b in ((1,3),(2,9),(8,10),(5,11))) or
                any(len({getattr(bindings[i],key) for i in (0,1,2,4,5,6,7,8)}) != 8
                    for key in ('symbol','define'))):
            raise ValueError('Fade tick requires its eight distinct externals and exact repetitions')
        return bindings
    if operands == [('abs32', 4), ('rel32', 17), ('abs32', 23)]:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        if (identities[0] != identities[2] or
                any(getattr(bindings[0], key) == getattr(bindings[1], key)
                    for key in ('symbol', 'define', 'target_source'))):
            raise ValueError("Fade cancellation requires one repeated pointer and one task remover")
        return bindings
    if operands in ([('abs32', 12), ('abs32', 46)], [('abs32', 70), ('abs32', 108)]):
        if len({(item.symbol, item.define, item.target_source) for item in bindings}) != 1:
            raise ValueError("Parser requires two identical character-table bindings")
        return bindings
    if operands == [('abs32', 6), ('abs32', 24), ('rel32', 46), ('abs32', 55), ('abs32', 65)]:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        if (identities[1] != identities[3] or identities[1] != identities[4] or
                any(len({getattr(bindings[i], key) for i in (0, 1, 2)}) != 3
                    for key in ("symbol", "define")) or
                bindings[0].target_source != bindings[1].target_source or
                bindings[0].target_source == bindings[2].target_source):
            raise ValueError("Handle flags require count, one repeated table pointer, and terminal test")
        return bindings
    if operands == [('abs32', 3), ('rel32', 21), ('rel32', 30), ('abs32', 49),
                    ('abs32', 56), ('abs32', 76), ('rel32', 88), ('abs32', 111),
                    ('abs32', 118), ('rel32', 125)]:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        if (identities[1] != identities[6] or identities[2] != identities[9] or
                any(identities[i] != identities[3] for i in (4, 7, 8)) or
                any(len({getattr(bindings[i], key) for i in (0, 1, 2, 3, 5)}) != 5
                    for key in ("symbol", "define")) or
                len({bindings[i].target_source for i in (0, 3, 5)}) != 1 or
                len({bindings[i].target_source for i in (0, 1, 2)}) != 3):
            raise ValueError("Stream allocation requires array bounds, one repeated head, and allocation/errno helpers")
        return bindings
    if operands == [('rel32', site) for site in (10, 22, 65, 124, 154, 167, 189)]:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        unique = (0, 1, 2, 4, 5, 6)
        if (identities[2] != identities[3] or
                any(len({getattr(bindings[i], key) for i in unique}) != 6
                    for key in ("symbol", "define", "target_source"))):
            raise ValueError("Stream opening requires six distinct helpers and one repeated open call")
        return bindings
    if operands == [('rel32', site) for site in (9, 38, 62, 75)]:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        if (identities[1] != identities[2] or identities[1] != identities[3] or
                any(getattr(bindings[0], key) == getattr(bindings[1], key)
                    for key in ("symbol", "define", "target_source"))):
            raise ValueError("Temporary naming requires seed and three identical hex-digit calls")
        return bindings
    if operands == [('rel32', site) for site in (11, 44, 94, 138)]:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        if (identities[2] != identities[3] or
                any(len({getattr(bindings[i], key) for i in (0, 1, 2)}) != 3
                    for key in ("symbol", "define", "target_source"))):
            raise ValueError("Character writer requires errno/allocate and two identical flush calls")
        return bindings
    repeated_mode = operands == [('rel32', 18), ('rel32', 38), ('abs32', 83), ('abs32', 135)]
    if repeated_mode:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        if (identities[2] != identities[3] or
                any(len({getattr(bindings[i], key) for i in (0, 1, 2)}) != 3
                    for key in ("symbol", "define", "target_source"))):
            raise ValueError("Mode parser requires lowercase/errno and one repeated data global")
        return bindings
    repeated_seek = operands == [('rel32', site) for site in (38, 43, 72, 108, 133, 152, 195, 258, 275, 321, 367)]
    if repeated_seek:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        unique = (0, 1, 3, 4, 5, 6, 8)
        if (identities[0] != identities[2] or
                any(identities[i] != identities[3] for i in (7, 9, 10)) or
                any(len({getattr(bindings[i], key) for i in unique}) != 7
                    for key in ("symbol", "define", "target_source"))):
            raise ValueError("Stream seek requires its seven distinct helpers and exact repeated calls")
        return bindings
    repeated_item_write = operands == [('rel32', site) for site in (22, 66, 138, 147, 191, 221, 275, 309)]
    if repeated_item_write:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        unique = (0, 1, 2, 4, 5, 6)
        if (identities[0] != identities[3] or identities[5] != identities[7] or
                any(len({getattr(bindings[i], key) for i in unique}) != 6
                    for key in ("symbol", "define", "target_source"))):
            raise ValueError("Item writer requires errno/allocate/write/errno/copy/flush/text/flush")
        return bindings
    repeated_text_call = operands == [('rel32', 14), ('rel32', 51)]
    if repeated_text_call:
        if len({(item.symbol, item.define, item.target_source) for item in bindings}) != 1:
            raise ValueError("Text-byte calls must identify the same external")
        return bindings
    repeated_flush_call = operands == [('rel32', 15), ('rel32', 71), ('rel32', 81), ('rel32', 137)]
    if repeated_flush_call:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        if (identities[0] != identities[2] or
                len({bindings[i].symbol for i in (0, 1, 3)}) != 3 or
                len({bindings[i].define for i in (0, 1, 3)}) != 3):
            raise ValueError("Flush calls require errno/write/errno/seek")
        return bindings
    repeated_input_call = operands == [('rel32', 10), ('rel32', 41), ('rel32', 79)]
    if repeated_input_call:
        identities = [(item.symbol, item.define, item.target_source) for item in bindings]
        if (identities[1] != identities[2] or
                bindings[0].symbol == bindings[1].symbol or
                bindings[0].define == bindings[1].define):
            raise ValueError("Checked-reader calls require errno then two identical reads")
        return bindings
    if (operands not in ([('abs32',10),('abs32',18)], [('rel32',1)], [('rel32',2),('abs32',12)], [('abs32', 20),('rel32',27)], [('abs32',2),('rel32',9)], [('abs32', 20)], [('abs32', 9), ('abs32', 22), ('rel32', 27)],
                         [('abs32', 23), ('rel32', 33)],
                         [('abs32', 12), ('rel32', 26)],
                         [('rel32', 17), ('rel32', 61), ('rel32', 112), ('rel32', 171), ('rel32', 209), ('rel32', 231)],
                         [('rel32', 12), ('rel32', 34), ('rel32', 76), ('rel32', 120)],
                         [('abs32', 7), ('rel32', 31)],
                         [('abs32', 10), ('abs32', 24), ('abs32', 70), ('rel32', 89)],
                         [('abs32', 5), ('rel32', 29)], [('rel32', 7), ('rel32', 20)],
                         [('abs32', 13), ('rel32', 57), ('rel32', 66), ('rel32', 83), ('rel32', 91), ('rel32', 107), ('rel32', 133), ('rel32', 141)],
                         [('rel32', 4)], [('rel32', 8)], [('rel32', 13)], [('rel32', 16)], [('rel32', 55)], [('rel32', 4), ('rel32', 55)], [('rel32', 9), ('rel32', 18)],
                         [('rel32', 31), ('abs32', 57), ('rel32', 64), ('rel32', 85)]) or
            len({item.symbol for item in bindings}) != len(bindings) or
            len({item.define for item in bindings}) != len(bindings)):
        raise ValueError("Only observed mixed external operand groups are qualified")
    return bindings


@dataclass(frozen=True)
class Mixed32Fragment:
    data: bytes
    bindings: tuple

    def __len__(self):
        return len(self.data)

    def bind(self, defines):
        """Bind physical operand targets, already including any pinned symbol addend."""
        data = self.data
        for item in self.bindings:
            if item.kind == "abs32":
                binding = Abs32Binding(item.offset, item.symbol, item.define, item.target_source)
                data = Abs32Fragment(data, (binding,)).bind(defines)
            elif item.kind == "rel32":
                binding = Rel32Binding(item.offset, item.symbol, item.define, item.target_source)
                data = Rel32Fragment(data, (binding,)).bind(defines)
            else:
                raise ValueError("Unknown mixed external operand kind")
        return data


class SwitchTableFragment(Mixed32Fragment):
    """Bind a closed switch object's observed internal CODE targets."""

    def bind(self, defines):
        if isinstance(defines,dict):
            base=defines.get('CODE_BASE')
        else:
            values=[v[len('-DCODE_BASE='):] for v in defines if v.startswith('-DCODE_BASE=')]
            if len(values)!=1:raise ValueError('Missing or ambiguous switch CODE base')
            base=int(values[0],0)
        if type(base) is not int or not 0<=base<=(1<<32)-1-max(delta for _,delta in self.internal_targets):
            raise ValueError('Switch CODE base outside unsigned reach')
        code=bytearray(super().bind(defines))
        for site,delta in self.internal_targets:
            code[site:site+4]=(base+delta).to_bytes(4,'little')
        return bytes(code)


# AudioLib switch tables use 32-bit destinations within the same CODE
# contribution. The ninth internal fixup addresses the table itself.
class DetectFxFragment(SwitchTableFragment):
    internal_targets = tuple((4*i, t) for i, t in enumerate((74, 191, 253, 272, 272, 303, 362, 253))) + ((70, 0),)


class Fx00Fragment(SwitchTableFragment):
    internal_targets = tuple((4*i, t) for i, t in enumerate((72, 72, 168, 231, 231, 136, 72, 199))) + ((68, 0),)


class Fx02Fragment(SwitchTableFragment):
    internal_targets = tuple((4*i, t) for i, t in enumerate((55, 55, 75, 95, 95, 65, 55, 85))) + ((51, 0),)


class Fx06Fragment(SwitchTableFragment):
    internal_targets = tuple((4*i, t) for i, t in enumerate((57, 57, 129, 113, 113, 88, 57, 129))) + ((53, 0),)


class Fx07Fragment(SwitchTableFragment):
    internal_targets = tuple((4*i, t) for i, t in enumerate((72, 72, 156, 226, 226, 118, 72, 191))) + ((68, 0),)


class Fx08Fragment(SwitchTableFragment):
    internal_targets = tuple((4*i, t) for i, t in enumerate((90, 90, 178, 256, 256, 133, 90, 218))) + ((86, 0),)


FX_DISPATCH_TYPES = {
    "detect_fx_device": DetectFxFragment, "fx_operation_00": Fx00Fragment, "fx_operation_02": Fx02Fragment,
    "fx_operation_06": Fx06Fragment, "fx_operation_07": Fx07Fragment, "fx_operation_08": Fx08Fragment,
}


def fx_dispatch_bindings(number, device, errors, calls):
    state = "src/game/runtime_initialized_state.asm"
    operands = [Mixed32Binding("abs32", device, "_lot7p_fx_device", "FX_DEVICE", state)]
    operands.extend(Mixed32Binding("abs32", offset, "_lot7p_fx_error", "FX_ERROR", state)
                    for offset in errors)
    if number == "00":
        operands.extend(Mixed32Binding("abs32", offset, "_lot7p_fx_mix_rate", "FX_CONFIGURATION_VALUE",
                                       "src/game/fx_operation_00.asm") for offset in (51, 94))
    for offset, index, function, owner in calls:
        driver = f"fx{number}_backend{index}" if number else index
        operands.append(Mixed32Binding("rel32", offset, f"lot7p_{driver}_", f"FUNCTION_{function}",
                                       f"src/game/audio_backend_{owner}.asm"))
    return tuple(sorted(operands, key=lambda field: field.offset))


FX_DISPATCH_UNITS = {
    "detect_fx_device": ("lot7p_detect_fx_device_", fx_dispatch_bindings(None, 41, (97, 148, 212, 324, 378, 445), (
        (77, "blaster_get_env", "275D8", "26954"), (123, "blaster_configure", "277D0", "26954"),
        (128, "blaster_init", "278D4", "26954"), (176, "blaster_info", "27860", "26954"),
        (192, "pas_init", "28654", "query_27ba0"), (238, "pas_info", "28468", "query_27ba0"),
        (304, "fx00_backend5", "2B14C", "dispatch_2ad20"), (368, "sound_source_init", "28F6C", "query_28d40"))),
        "a708d6646e704a948462028960374f612d60816ddc2d9f0b86f3b191abc20081", 460),
    "fx_operation_00": ("lot7p_fx_operation_00_", fx_dispatch_bindings("00", 43, (125, 157, 179, 220, 243), (
        (101, 0, "2A50A", "dispatch_29ebd"), (137, 5, "2B14C", "dispatch_2ad20"),
        (169, 2, "28C60", "query_28820"), (200, 7, "2B448", "query_2b1d0"))),
        "f798c660ef4c68ce9521627ddb463157ef47f4ebbb8549c9fc5b9dbe22a26fda", 256),
    "fx_operation_02": ("lot7p_fx_operation_02_", fx_dispatch_bindings("02", 36, (97,), (
        (56, 0, "2A504", "dispatch_29ebd"), (66, 5, "2B144", "dispatch_2ad20"),
        (76, 2, "28C58", "query_28820"), (86, 7, "2B440", "query_2b1d0"))),
        "d21aa6a006e16462d0a222f28bf171669d5a9687c0a7fbff1256c2632f3297df", 116),
    "fx_operation_06": ("lot7p_fx_operation_06_", fx_dispatch_bindings("06", 38, (81, 102, 125), (
        (60, 0, "29B20", "dispatch_29795"), (91, 5, "2AAC8", "dispatch_29ebd"))),
        "3dcfc6bf082918c44ab0639e385924c6c7ae1398998fad2600c58a82e0c80d49", 132),
    "fx_operation_07": ("lot7p_fx_operation_07_", fx_dispatch_bindings("07", 49, (99, 146, 181, 216, 228), (
        (84, 0, "2A090", "dispatch_29ebd"), (125, 5, "2AED4", "dispatch_2ad20"),
        (161, 2, "28A9C", "query_28820"), (196, 7, "2B398", "query_2b1d0"))),
        "d09ceefdcf6544d425cb77d70deb81166f7d8b1cbecce16c384b5a25cca6003c", 248),
    "fx_operation_08": ("lot7p_fx_operation_08_", fx_dispatch_bindings("08", 50, (120, 165, 205, 243, 258), (
        (95, 0, "2A218", "dispatch_29ebd"), (140, 5, "2AED4", "dispatch_2ad20"),
        (185, 2, "28A9C", "query_28820"), (223, 7, "2B398", "query_2b1d0"))),
        "ff3896cc825ad17443d4c3cad2d023b7b0dfd94ed4db8cd8751d3ad0bbde12b7", 280),
}


def fx_dispatch_records(stem, code):
    public, operands, _, size = FX_DISPATCH_UNITS[stem]
    cuts = {"detect_fx_device": (173, 345), "fx_operation_00": (173,),
            "fx_operation_07": (174,), "fx_operation_08": (172,)}
    exports = ()
    if stem != "detect_fx_device":
        # The next public requests the original alignment. Check its
        # complete return sequence, then exclude it from the matched span.
        exports = ((f"lot7p_fx{stem[-2:]}_end_", size),)
        code += b"\x31\xc0\xc3"
    return framed_external_records(public, code, operands, None, (b"C:\\LEAF.C",),
                                   cuts.get(stem, ()), entry_offset=32,
                                   internal=FX_DISPATCH_TYPES[stem].internal_targets, exports=exports)


def extract_fx_dispatch(blob, stem, symbol, bindings):
    public, operands, digest, size = FX_DISPATCH_UNITS[stem]
    records = read_legacy_flat_records(blob, (b"C:\\LEAF.C",))
    code = b"".join(d[5:] for t, d in records if t == 0xa1 and d[:1] == b"\1")[:size]
    if (symbol != public or bindings != operands or sha256(code).hexdigest() != digest
            or records != fx_dispatch_records(stem, code)):
        raise ValueError("Incorrect AudioLib device dispatch object")
    return FX_DISPATCH_TYPES[stem](code, bindings)


class BlasterMessageFragment(SwitchTableFragment):
    # Both the initial dispatch and the last-error lookup use the same table.
    entry_offset = 52
    internal_targets = tuple((4*i, t) for i, t in enumerate((
        66, 85, 91, 97, 103, 109, 115, 121, 127, 133, 139, 145, 155,
    ))) + ((62, 0), (81, 0))


class FxErrorFragment(SwitchTableFragment):
    # Both error and device dispatch precede the one public entry.
    entry_offset = 56
    internal_targets = tuple((4*i, t) for i, t in enumerate((
        77, 77, 93, 102, 193, 202, 218, 120, 136, 152, 232, 232, 168, 177,
    ))) + ((73, 0), (116, 28))
    recursive = Rel32Binding(83, "lot7p_fx_error_message_", "FX_ERROR_ENTRY", "src/game/fx_error_message.asm")

    def bind(self, defines):
        # Watcom emits EXTDEF for the recursive call to its own PUBDEF.
        # Resolve that symbol locally, independently of the switch bases.
        linked = super().bind(defines)
        return Rel32Fragment(linked, (self.recursive,)).bind({self.recursive.define: self.entry_offset})


class MidiTracksFragment(Mixed32Fragment):
    """Reset and the two readers are publics in the same Watcom object."""
    delta = Rel32Binding(154, "lot7p_midi_read_delta_", "MIDI_READ_DELTA", "src/game/audio_library_2b550.asm")
    exports = ((delta.symbol, 40), ("lot7p_midi_reset_tracks_", 112))

    def bind(self, defines):
        data = super().bind(defines)
        return Rel32Fragment(data, (self.delta,)).bind({self.delta.define: self.exports[0][1]})


class MpuFragment(Mixed32Fragment):
    """WCC emits 17 external references to publics defined in this object."""
    public = "lot7p_mpu_command_"
    callbacks = tuple((f"lot7p_music1_slot{i}_", offset)
                      for i, offset in enumerate((248, 272, 292, 312, 332, 344, 356)))
    exports = (("lot7p_mpu_reset_", 48), ("lot7p_mpu_uart_", 116),
               ("lot7p_probe_music_backend_1_", 184), *callbacks, ("lot7p_mpu_send_", 372))
    transfers = tuple(Rel32Binding(site, name, name, "src/game/audio_library_2da30.asm")
                      for name, sites in ((public, (68, 136)),
                                          ("lot7p_mpu_reset_", (223,)),
                                          ("lot7p_mpu_uart_", (232,)),
                                          ("lot7p_mpu_send_", (251, 258, 265, 275, 282, 295, 302,
                                                               315, 322, 335, 347, 359, 366)))
                      for site in sites)

    def bind(self, defines):
        targets = dict(((self.public, 0), *self.exports))
        return Rel32Fragment(super().bind(defines), self.transfers).bind(targets)


class StopMusicFragment(SwitchTableFragment):
    entry_offset = 24
    internal_targets = tuple((4*i, t) for i, t in enumerate((86, 101, 76, 121, 91, 116))) + ((72, 0),)


def audio_service_operands(*rows):
    return tuple(Mixed32Binding(kind, offset, symbol, define, f"src/game/{owner}.asm")
                 for offset, kind, symbol, define, owner in rows)


AUDIO_SERVICES = {
    "audio_library_2da30": (MpuFragment.public, audio_service_operands(
        (11, "abs32", "_lot7p_mpu_port", "STATE_2728", "sound_driver_data"),
        (63, "abs32", "_lot7p_mpu_port", "STATE_2728", "sound_driver_data"),
        (131, "abs32", "_lot7p_mpu_port", "STATE_2728", "sound_driver_data"),
        (188, "abs32", "_lot7p_mpu_delay_option", "STATE_F74", "shared_data"),
        (193, "rel32", "lot7p_command_line_option_value_", "FUNCTION_2F4EC", "command_line_option_value"),
        (202, "rel32", "lot7p_ascii_to_integer_", "FUNCTION_3489D", "ascii_to_integer"),
        (207, "abs32", "_lot7p_mpu_delay", "STATE_272C", "sound_driver_data"),
        (213, "abs32", "_lot7p_mpu_port", "STATE_2728", "sound_driver_data"),
        (383, "abs32", "_lot7p_mpu_port", "STATE_2728", "sound_driver_data"),
        (389, "abs32", "_lot7p_mpu_delay", "STATE_272C", "sound_driver_data")),
        "cc26486c21d3edd69bcfbab62fa859345e8262b5483c4a4c439cb497589b5550", 426),
    "audio_library_2b550": ("lot7p_midi_read_number_", audio_service_operands(
        (118, "abs32", "_lot7p_midi_active_tracks", "STATE_EF218", "audio_backend_dispatch_2b608"),
        (124, "abs32", "_lot7p_midi_tracks", "STATE_EF1D0", "audio_backend_dispatch_2b608"),
        (134, "abs32", "_lot7p_midi_active_tracks", "STATE_EF218", "audio_backend_dispatch_2b608"),
        (149, "abs32", "_lot7p_midi_active_tracks", "STATE_EF218", "audio_backend_dispatch_2b608")),
        "d8d02d0c0ce1a556fcd53765d24bb10f8fcbbf94489073c6080a562abf543d67", 184),
    "audio_backend_query": ("lot7p_blaster_message_", audio_service_operands(
        (67, "abs32", "_lot7p_blaster_error", "STATE_1EE0", "runtime_initialized_state"),
        (86, "abs32", "_lot7p_blaster_ok", "STATE_8D0", "shared_data"),
        (92, "abs32", "_lot7p_blaster_missing_env", "STATE_8E4", "shared_data"),
        (98, "abs32", "_lot7p_blaster_missing_port", "STATE_90C", "shared_data"),
        (104, "abs32", "_lot7p_blaster_missing_irq", "STATE_94C", "shared_data"),
        (110, "abs32", "_lot7p_blaster_missing_dma", "STATE_98C", "shared_data"),
        (116, "abs32", "_lot7p_blaster_no_type", "STATE_9D0", "shared_data"),
        (122, "abs32", "_lot7p_blaster_bad_parameter", "STATE_9F4", "shared_data"),
        (128, "abs32", "_lot7p_blaster_not_ready", "STATE_A28", "shared_data"),
        (134, "abs32", "_lot7p_blaster_idle", "STATE_A48", "shared_data"),
        (140, "abs32", "_lot7p_blaster_bad_irq", "STATE_A5C", "shared_data"),
        (151, "rel32", "lot7p_dma_error_message_", "FUNCTION_2F1B0", "dma_error_message"),
        (156, "abs32", "_lot7p_blaster_no_mixer", "STATE_A78", "shared_data"),
        (162, "abs32", "_lot7p_blaster_unknown", "STATE_AAC", "shared_data")),
        "79b2a8769b5dc3a68d7e26cab2490b09eeb805f4c4ccc8c372b451711db3dfdf", 168),
    "fx_error_message": ("lot7p_fx_error_message_", audio_service_operands(
        (78, "abs32", "_lot7p_fx_error", "FX_ERROR", "runtime_initialized_state"),
        (94, "abs32", "_lot7p_fx_ok", "FX_OK_MESSAGE", "shared_data"),
        (103, "abs32", "_lot7p_fx_device", "FX_DEVICE", "runtime_initialized_state"),
        (126, "rel32", "lot7p_blaster_message_", "FUNCTION_268E0", "audio_backend_query"),
        (142, "rel32", "lot7p_pas_message_", "FUNCTION_27BC4", "audio_backend_query_27ba0"),
        (158, "rel32", "lot7p_adlib_message_", "FUNCTION_28834", "audio_backend_query_28820"),
        (169, "abs32", "_lot7p_fx_ultrasound_error", "ULTRASOUND_ERROR_MESSAGE", "shared_data"),
        (183, "rel32", "lot7p_sound_source_message_", "FUNCTION_28D50", "audio_backend_query_28d40"),
        (194, "abs32", "_lot7p_fx_invalid_device", "INVALID_DEVICE_MESSAGE", "shared_data"),
        (208, "rel32", "lot7p_multivoc_message_", "FUNCTION_2924D", "audio_backend_query_29221"),
        (219, "abs32", "_lot7p_fx_invalid_voc", "INVALID_VOC_MESSAGE", "shared_data"),
        (228, "abs32", "_lot7p_fx_unknown_error", "UNKNOWN_FX_ERROR_MESSAGE", "shared_data")),
        "e3c29157fe6eeefca2b3597b50a5450d4c75014a68be3f50b70587ceb882a9c8", 236),
    "stop_music_device": ("lot7p_stop_music_device_", audio_service_operands(
        (27, "rel32", "lot7p_backend_stop_music_", "FUNCTION_2BB60", "audio_backend_dispatch_2b608"),
        (33, "abs32", "_lot7p_music_fade_task", "MUSIC_ALLOCATION", "runtime_initialized_state"),
        (48, "rel32", "lot7p_remove_task_", "FUNCTION_24E4E", "remove_task"),
        (54, "abs32", "_lot7p_music_fade_task", "MUSIC_ALLOCATION", "runtime_initialized_state"),
        (59, "abs32", "_lot7p_music_device", "MUSIC_DEVICE", "runtime_initialized_state"),
        (77, "rel32", "lot7p_fm_shutdown_", "FUNCTION_2CBD8", "audio_library_2bf50"),
        (87, "rel32", "lot7p_fm_shutdown_", "FUNCTION_2CBD8", "audio_library_2bf50"),
        (92, "rel32", "lot7p_blaster_restore_midi_volume_", "FUNCTION_27560", "audio_backend_26954"),
        (102, "rel32", "lot7p_fm_shutdown_", "FUNCTION_2CBD8", "audio_library_2bf50"),
        (107, "rel32", "lot7p_pas_restore_music_volume_", "FUNCTION_28650", "audio_backend_query_27ba0"),
        (117, "rel32", "lot7p_gus_midi_shutdown_", "FUNCTION_2D9E8", "audio_backend_query_2d180")),
        "7273bb6e11b27072194ebf3fdcf2fd1478b8fa65e11cc91b2aa85d7ae0641da4", 128),
    "configure_music_callbacks_0": ("lot7p_configure_music_callbacks_0_", audio_service_operands(
        (5, "rel32", "lot7p_probe_music_backend_0_", "FUNCTION_2D094", "audio_library_2bf50"),
        (27, "abs32", "_lot7p_music_error", "MUSIC_ERROR", "runtime_initialized_state"),
        (37, "rel32", "lot7p_initialize_music_backend_0_", "FUNCTION_2CC80", "audio_library_2bf50"),
        (43, "abs32", "lot7p_music0_slot0_", "CODE_2CD40", "audio_library_2bf50"),
        (50, "abs32", "lot7p_music0_slot1_", "CODE_2CE34", "audio_library_2bf50"),
        (57, "abs32", "lot7p_music0_slot3_", "CODE_2CF48", "audio_library_2bf50"),
        (64, "abs32", "lot7p_music0_slot4_", "CODE_2D00C", "audio_library_2bf50"),
        (71, "abs32", "lot7p_music0_slot6_", "CODE_2D028", "audio_library_2bf50"),
        (110, "rel32", "lot7p_probe_optional_music_", "FUNCTION_27374", "audio_backend_26954"),
        (119, "rel32", "lot7p_initialize_optional_music_", "FUNCTION_274DC", "audio_backend_26954"),
        (126, "abs32", "lot7p_music_optional_slot9_", "CODE_272C8", "audio_backend_26954"),
        (133, "abs32", "lot7p_music_optional_slot10_", "CODE_27224", "audio_backend_26954"),
        (148, "rel32", "lot7p_install_music_configuration_", "FUNCTION_2BB58", "audio_backend_dispatch_2b608"),
        (168, "abs32", "_lot7p_music_error", "MUSIC_ERROR", "runtime_initialized_state")),
        "c1ccac30aa9ca6d0838351f678ca7310e74ce3ddeae9918b835f5c8769e23354", 180),
    "load_sample_file": ("lot7p_load_sample_file_", audio_service_operands(
        (17, "rel32", "lot7p_open_handle_", "OPEN_HANDLE", "open_handle"),
        (34, "rel32", "lot7p_seek_handle_", "SEEK_HANDLE", "seek_handle"),
        (40, "abs32", "_lot7p_sample_cache", "AUDIO_SAMPLE_CACHE", "initialize_audio"),
        (54, "rel32", "lot7p_read_handle_", "READ_HANDLE", "read_handle"),
        (63, "rel32", "lot7p_close_handle_", "CLOSE_HANDLE", "close_handle")),
        "d744e101eb8ac3ed0445d6fac8ceffe97222d681ee7f23058a4c71afb558bf75", 73),
}
AUDIO_SERVICE_SWITCHES = {
    "audio_backend_query": BlasterMessageFragment,
    "fx_error_message": FxErrorFragment,
    "stop_music_device": StopMusicFragment,
}
AUDIO_SERVICE_FRAGMENTS = {**AUDIO_SERVICE_SWITCHES, "audio_library_2b550": MidiTracksFragment,
                           "audio_library_2da30": MpuFragment}
AUDIO_SERVICE_HEADERS = {"configure_music_callbacks_0": "musiccfg.h", "load_sample_file": "artio.h"}


def audio_service_sources(stem):
    header = AUDIO_SERVICE_HEADERS.get(stem)
    return ((b"C:\\" + header.encode("ascii"),) if header else ()) + (b"C:\\LEAF.C",)


def audio_service_records(stem, code):
    public, operands, _, size = AUDIO_SERVICES[stem]
    switch = AUDIO_SERVICE_SWITCHES.get(stem)
    cuts = {"audio_backend_query": (126,), "fx_error_message": (173,),
             "configure_music_callbacks_0": (114,), "stop_music_device": (121,)}
    end = {"audio_backend_query": "lot7p_blaster_message_end_",
           "configure_music_callbacks_0": "lot7p_music_config0_end_", "stop_music_device": "lot7p_stop_music_end_"}
    exports = ((end[stem], size),) if stem in end else ()
    if stem == "audio_library_2da30":
        # The first eight PUBDEFs precede the second group of EXTDEFs.
        # Preserve that boundary as well as both LEDATA cuts.
        fields = sorted((*operands, *MpuFragment.transfers), key=lambda op: op.offset)
        return framed_external_records(public, code, fields, None, audio_service_sources(stem),
                                       (173, 346), exports=MpuFragment.exports, public_split=(173, 8))
    if switch is FxErrorFragment:
        operands = (*operands, switch.recursive)
    elif stem == "audio_library_2b550":
        cuts[stem] = (172,)
        operands = (*operands, MidiTracksFragment.delta)
        exports = MidiTracksFragment.exports
    return framed_external_records(public, code + (b"\x31\xc0\xc3" if stem in end else b""),
                                   operands, None, audio_service_sources(stem), cuts.get(stem, ()),
                                   attributes=0x29 if stem == "load_sample_file" else 0x69,
                                   entry_offset=switch.entry_offset if switch else 0,
                                   internal=switch.internal_targets if switch else (),
                                   exports=exports)


def extract_audio_service(blob, stem, symbol, bindings):
    public, operands, digest, size = AUDIO_SERVICES[stem]
    records = read_legacy_flat_records(blob, audio_service_sources(stem))
    code = b"".join(d[5:] for t, d in records if t == 0xa1 and d[:1] == b"\1")[:size]
    if (symbol != public or bindings != operands or sha256(code).hexdigest() != digest
            or records != audio_service_records(stem, code)):
        raise ValueError("Incorrect audio service object")
    return AUDIO_SERVICE_FRAGMENTS.get(stem, Mixed32Fragment)(code, operands)


def game_audio_operands(*rows):
    """Keep public fields and far-pointer components in FIXUPP order."""
    fields = []
    for kind, symbol, label, owner, *sites in rows:
        addend = 4 if label == "SAVED_AUDIO_VECTOR_SELECTOR" else 0
        fields.extend(Mixed32Binding(kind, site, symbol, label, f"src/game/{owner}.asm", addend)
                      for site in sites)
    return tuple(sorted(fields, key=lambda field: field.offset))


# The game drives the DSP directly. The first DMA entry computes the
# page-bounded length, then falls through to the second public.
DMA_PAIR = ("begin_audio_dma", "program_audio_dma")
GAME_AUDIO = {
    "start_sample_channel": ("lot7p_start_sample_channel_", game_audio_operands(
        ("abs32", "_lot7p_audio_device", "AUDIO_DEVICE", "initialize_audio", 18),
        ("rel32", "lot7p_channel_return_", "CHANNEL_RETURN", "sample_channel_return", 25, 33, 475),
        ("rel32", "lot7p_strlen_", "STRING_LENGTH", "string_tail", 40),
        ("abs32", "_lot7p_channel_positions", "CHANNEL_POSITIONS", "mix_audio_samples", 61, 139, 146, 331, 470),
        ("abs32", "_lot7p_channel_names", "CHANNEL_NAMES", "start_sample_channel", 80, 188, 315),
        ("abs32", "_lot7p_sample_cache", "AUDIO_SAMPLE_CACHE", "load_sample_file", 216),
        ("abs32", "_lot7p_channel_lengths", "CHANNEL_LENGTHS", "start_sample_channel", 243, 250, 290, 447),
        ("rel32", "lot7p_load_sample_file_", "LOAD_SAMPLE_FILE", "load_sample_file", 279),
        ("abs32", "_lot7p_channel_volume_tables", "CHANNEL_VOLUME_TABLES", "mix_audio_samples", 370, 412),
        ("abs32", "_lot7p_channel_steps", "CHANNEL_STEPS", "mix_audio_samples", 435),
        ("abs32", "_lot7p_channel_ends", "CHANNEL_ENDS", "mix_audio_samples", 457)),
        "f4efe3f20866b9b677a8ceffd2c7b7aec141e8710bfdb774220eb59a895fc728", 479),
    "initialize_audio": ("lot7p_initialize_audio_", game_audio_operands(
        ("abs32", "_lot7p_audio_device", "AUDIO_DEVICE", "shutdown_audio", 6, 122),
        ("abs32", "_lot7p_audio_dos_segment", "AUDIO_DOS_SEGMENT", "engine_data", 20, 53),
        ("abs32", "_lot7p_audio_dos_selector", "AUDIO_DOS_SELECTOR", "shutdown_audio", 47),
        ("abs32", "_lot7p_audio_dma_base", "AUDIO_DMA_BASE", "initialize_audio", 82, 383),
        ("rel32", "lot7p_allocate_memory_", "ALLOCATE_MEMORY", "allocate_memory", 92),
        ("abs32", "_lot7p_sample_cache", "AUDIO_SAMPLE_CACHE", "load_sample_file", 99),
        ("abs32", "_lot7p_dsp_base_port", "DSP_BASE_PORT", "shutdown_audio", 140, 149, 202, 228, 254),
        ("abs32", "_lot7p_saved_pic_mask", "SAVED_PIC_MASK", "shutdown_audio", 278),
        ("rel32", "lot7p_get_interrupt_vector_", "GET_INTERRUPT_VECTOR", "get_interrupt_vector", 303),
        ("abs32", "_lot7p_saved_audio_vector", "SAVED_AUDIO_VECTOR_SELECTOR", "shutdown_audio", 310),
        ("abs32", "_lot7p_saved_audio_vector", "SAVED_AUDIO_VECTOR_OFFSET", "shutdown_audio", 315),
        ("rel32", "lot7p_disable_interrupts_", "DISABLE_INTERRUPTS", "runtime_entry", 320),
        ("abs32", "lot7p_audio_interrupt_", "AUDIO_INTERRUPT_ENTRY", "audio_interrupt", 332),
        ("rel32", "lot7p_runtime_set_interrupt_vector_", "SET_INTERRUPT_VECTOR", "runtime_entry", 337),
        ("rel32", "lot7p_enable_interrupts_", "ENABLE_INTERRUPTS", "runtime_entry", 342),
        ("abs32", "_lot7p_channel_positions", "CHANNEL_POSITIONS", "start_sample_channel", 356),
        ("abs32", "_lot7p_channel_steps", "CHANNEL_STEPS", "start_sample_channel", 365),
        ("abs32", "_lot7p_channel_ends", "CHANNEL_ENDS", "start_sample_channel", 372),
        ("abs32", "_lot7p_audio_current_buffer", "AUDIO_CURRENT_BUFFER", "audio_interrupt", 388, 393, 404, 416, 431, 452, 457),
        ("abs32", "_lot7p_audio_buffer_xor", "AUDIO_BUFFER_XOR", "audio_interrupt", 411, 446),
        ("rel32", "lot7p_mix_audio_samples_", "MIX_AUDIO_SAMPLES", "mix_audio_samples", 426, 467),
        ("rel32", "lot7p_begin_audio_dma_", "BEGIN_AUDIO_DMA", "begin_audio_dma", 441)),
        "99c240c9b41336db7ee8e76b1262d809aa5277c9460f44e680f4c2a5e61658fe", 478),
    "audio_interrupt": ("lot7p_audio_interrupt_", game_audio_operands(
        ("rel32", "__GETDS", "LOAD_DATA_SELECTOR", "runtime_entry", 11),
        ("abs32", "_lot7p_audio_dma_cursor", "AUDIO_DMA_CURSOR", "begin_audio_dma", 16, 29, 34, 48, 75, 80, 92),
        ("abs32", "_lot7p_audio_dma_end", "AUDIO_DMA_END", "begin_audio_dma", 40, 56, 69),
        ("rel32", "lot7p_program_audio_dma_", "PROGRAM_AUDIO_DMA", "program_audio_dma", 85),
        ("abs32", "_lot7p_audio_current_buffer", "AUDIO_CURRENT_BUFFER", "initialize_audio", 104, 125, 130),
        ("rel32", "lot7p_begin_audio_dma_", "BEGIN_AUDIO_DMA", "begin_audio_dma", 114),
        ("abs32", "_lot7p_audio_buffer_xor", "AUDIO_BUFFER_XOR", "initialize_audio", 119),
        ("rel32", "lot7p_mix_audio_samples_", "MIX_AUDIO_SAMPLES", "mix_audio_samples", 140),
        ("abs32", "_lot7p_dsp_base_port", "DSP_BASE_PORT", "initialize_audio", 148),
        ("rel32", "lot7p_read_port_byte_", "READ_PORT_BYTE", "read_port_byte", 156),
        ("rel32", "lot7p_acknowledge_audio_interrupt_", "ACKNOWLEDGE_AUDIO_INTERRUPT", "acknowledge_audio_interrupt", 161)),
        "5e885e7847b7bea472c9654c245a17e94d4c02a7dbe9c7d2702c3b2a66c4f436", 165),
    "mix_audio_samples": ("lot7p_mix_audio_samples_", game_audio_operands(
        ("abs32", "_lot7p_channel_positions", "CHANNEL_POSITIONS", "start_sample_channel", 35, 92),
        ("abs32", "_lot7p_channel_ends", "CHANNEL_ENDS", "start_sample_channel", 50),
        ("abs32", "_lot7p_sample_cache", "AUDIO_SAMPLE_CACHE", "load_sample_file", 58),
        ("abs32", "_lot7p_channel_volume_tables", "CHANNEL_VOLUME_TABLES", "start_sample_channel", 80),
        ("abs32", "_lot7p_channel_steps", "CHANNEL_STEPS", "start_sample_channel", 86)),
        "30fa80c59adc833803c4b27d218c818d57393ea94da304d3067b9a44288b78eb", 147),
    "begin_audio_dma": ("lot7p_begin_audio_dma_", tuple(
        Mixed32Binding("abs32", site, "_lot7p_" + label.lower(), label, "src/game/audio_interrupt.asm")
        for site, label in ((1, "AUDIO_DMA_CURSOR"), (6, "AUDIO_DMA_CURSOR"), (14, "AUDIO_DMA_END"),
                            (20, "AUDIO_DMA_CURSOR"), (28, "AUDIO_DMA_END"), (40, "AUDIO_DMA_END"),
                            (46, "AUDIO_DMA_CURSOR"), (54, "AUDIO_DMA_CURSOR"), (74, "AUDIO_DMA_CURSOR"))),
        "4a70f8b62235bcad7e8ba9c50c231f001d3179a8cff35cd9584dd8dfc08a5be0", 78),
    "program_audio_dma": ("lot7p_program_audio_dma_", tuple(
        Mixed32Binding("abs32", site, "_lot7p_dsp_base_port", "DSP_BASE_PORT", "src/game/initialize_audio.asm")
        for site in (137, 160, 183)),
        "4a89a92b657e70cffaf94d7b9706e4be162875028f939f291dc41aeb80f563c3", 203),
    "shutdown_audio": ("lot7p_shutdown_audio_", (
        *audio_service_operands(
            (5, "abs32", "_lot7p_audio_device", "AUDIO_DEVICE", "initialize_audio"),
            (22, "abs32", "_lot7p_dsp_base_port", "DSP_BASE_PORT", "initialize_audio"),
            (41, "abs32", "_lot7p_audio_dos_segment", "AUDIO_DOS_SEGMENT", "engine_data"),
            (58, "abs32", "_lot7p_audio_dos_selector", "AUDIO_DOS_SELECTOR", "initialize_audio"),
            (67, "abs32", "_lot7p_audio_dos_segment", "AUDIO_DOS_SEGMENT", "engine_data"),
            (76, "abs32", "_lot7p_saved_pic_mask", "SAVED_PIC_MASK", "initialize_audio"),
            (92, "rel32", "lot7p_disable_interrupts_", "DISABLE_INTERRUPTS", "runtime_entry")),
        Mixed32Binding("abs32", 99, "_lot7p_saved_audio_vector", "SAVED_AUDIO_VECTOR_SELECTOR",
                       "src/game/initialize_audio.asm", 4),
        *audio_service_operands(
            (105, "abs32", "_lot7p_saved_audio_vector", "SAVED_AUDIO_VECTOR_OFFSET", "initialize_audio"),
            (115, "rel32", "lot7p_runtime_set_interrupt_vector_", "SET_INTERRUPT_VECTOR", "runtime_entry"),
            (120, "rel32", "lot7p_enable_interrupts_", "ENABLE_INTERRUPTS", "runtime_entry"))),
        "72a317a42af469214d1236a7ade4a82594afbe4b44ff5ba43fe9cd5ef8b9277b", 128),
}
GAME_AUDIO_HEADERS = {
    stem: ("gameaud.h", "dsp.h") if stem in (*DMA_PAIR, "initialize_audio", "shutdown_audio") else ("gameaud.h",)
    for stem in GAME_AUDIO
}


def game_audio_sources(stem):
    return tuple(b"C:\\" + name.encode("ascii") for name in reversed(GAME_AUDIO_HEADERS[stem])) + (b"C:\\LEAF.C",)


def game_audio_records(stem, code):
    """Validate both sides of the fall-through even when asked for one span."""
    group = DMA_PAIR if stem in DMA_PAIR else (stem,)
    exports, operands = [], []
    base = 0
    for name in group:
        public, fields, digest, size = GAME_AUDIO[name]
        if sha256(code[base:base+size]).hexdigest() != digest:
            raise ValueError("Wrong game audio body or object addend")
        if base:
            exports.append((public, base))
        operands.extend(replace(b, offset=b.offset + base) for b in fields)
        base += size
    if len(code) != base:
        raise ValueError("Unexpected bytes after game audio code")
    cuts = {"begin_audio_dma": (175,), "shutdown_audio": (119,),
            "initialize_audio": (187, 346), "audio_interrupt": (152,),
            "start_sample_channel": (174, 347)}
    return framed_external_records(GAME_AUDIO[group[0]][0], code, operands, None, game_audio_sources(stem),
                                   cuts.get(group[0], ()), attributes=0x29, exports=exports)


def extract_game_audio(blob, stem, symbol, bindings):
    public, operands, _, size = GAME_AUDIO[stem]
    records = read_legacy_flat_records(blob, game_audio_sources(stem))
    code = b"".join(d[5:] for t, d in records if t == 0xa1 and d[:1] == b"\1")
    if symbol != public or bindings != operands or records != game_audio_records(stem, code):
        raise ValueError("Wrong game audio object, entry or operands")
    offset = GAME_AUDIO[DMA_PAIR[0]][3] if stem == DMA_PAIR[1] else 0
    return Mixed32Fragment(code[offset:offset + size], operands)


class Fx11Fragment(SwitchTableFragment):
    internal_targets=((0, 60), (4, 60), (8, 126), (12, 188), (16, 188), (20, 95), (24, 60), (28, 157), (56, 0))


class Fx05Fragment(SwitchTableFragment):
    internal_targets=((0, 57), (4, 57), (8, 88), (12, 119), (16, 119), (20, 135), (24, 57), (28, 135), (53, 0))


class Fx04Fragment(SwitchTableFragment):
    internal_targets=((0, 50), (12, 68), (16, 68), (28, 68), (46, 0))


class Fx09Fragment(SwitchTableFragment):
    internal_targets=((0, 57), (4, 57), (8, 97), (12, 134), (16, 134), (20, 87), (24, 57), (28, 150), (53, 0))


class Fx01Fragment(SwitchTableFragment):
    internal_targets=((0, 54), (4, 54), (8, 96), (12, 116), (16, 116), (20, 86), (24, 54), (28, 106), (50, 0))


class Fx12Fragment(SwitchTableFragment):
    internal_targets=((0, 52), (4, 52), (8, 118), (12, 108), (16, 108), (20, 80), (24, 52), (28, 118), (48, 0))


class Fx10Fragment(SwitchTableFragment):
    internal_targets=((0, 52), (4, 52), (8, 66), (12, 80), (16, 80), (20, 59), (24, 52), (28, 73), (48, 0))


class Fx03Fragment(SwitchTableFragment):
    internal_targets=((0, 53), (4, 71), (8, 80), (12, 96), (16, 96), (20, 89), (24, 71), (28, 96), (49, 0))


class DmaErrorFragment(SwitchTableFragment):
    internal_targets=((0,30),(4,49),(8,55),(12,61),(26,0),(45,0))


class DispatchErrorFragment(SwitchTableFragment):
    internal_targets=tuple((4*i,d) for i,d in enumerate((48,48,69,75,81,87,93,99)))+((44,0),(65,0))


class SelectMusicFragment(SwitchTableFragment):
    internal_targets=tuple((4*i,d) for i,d in enumerate((53,53,53,65,65,77,89,89)))+((49,0),)


class MusicOperation04Fragment(SwitchTableFragment):
    internal_targets=tuple((4*i,53 if i<6 else 87) for i in range(8))+((49,0),)


class MusicErrorFragment(SwitchTableFragment):
    internal_targets=tuple((4*i,delta) for i,delta in enumerate((106,97)+tuple(range(115,260,9))))+((93,0),)


def bind_replacement(fragment, defines):
    if isinstance(fragment, (Rel32Fragment, Abs32Fragment, Mixed32Fragment)):
        return fragment.bind(defines)
    if isinstance(fragment, bytes):
        return fragment
    raise TypeError("Unsupported compiled C fragment")


def template_bytes(fragment):
    return fragment.data if isinstance(fragment, (Rel32Fragment, Abs32Fragment, Mixed32Fragment)) else fragment



LIST_INSERT_PUBLIC='lot7p_list_insert_'
LIST_INSERT_TEMPLATE=bytes.fromhex('568b742408c70406000000008d34088b0a890e85c974078b7424088d1c31890389025ec204008bc0')

LIST_REMOVE_PUBLIC = "lot7p_list_remove_"
LIST_REMOVE_TEMPLATE = bytes.fromhex(
    "56575583ec048b6c241489df8d1c288d3408833b0075068b1e891aeb0e8b"
    "1301ca8914248b1c248b1689138d14088b328d1c2885f675068b138917eb"
    "0601ee8b138916c7040100000000c704280000000083c4045d5f5ec20400"
)


def audio_list_records():
    return framed_external_records(LIST_INSERT_PUBLIC, LIST_INSERT_TEMPLATE + LIST_REMOVE_TEMPLATE,
                                   (), None, (b"C:\\LEAF.C",), (), exports=((LIST_REMOVE_PUBLIC, 40),))


BINARY64_SPLIT_PUBLIC='lot7p_split_binary64_exponent_'
BINARY64_SPLIT_TEMPLATE=bytes.fromhex('50525589e583ec088b45108945f88b451431d28945fcd9eedc5d10dfe09e7421668b55fe6681e2f07f0fb7d2668165fe0f80c1fa0466814dfee03f81eafe0300008b45188910dd45f8c95a58c20c00')

def binary64_split_record_shape():
    # Native 9.01 emits two unused support externals; no FIXUPP is permitted.
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f70')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('294f000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0xa1,bytes.fromhex('80010000000050525589e583ec088b45108945f88b451431d28945fcd9eedc5d10dfe09e7421668b55fe6681e2f07f0fb7d2668165fe0f80c1fa0466814dfee03f81eafe0300008b45188910dd45f8c95a58c20c00')),
        (0x91,bytes.fromhex('00011e6c6f7437705f73706c69745f62696e61727936345f6578706f6e656e745f0000000000')),
        (0x8c,bytes.fromhex('135f5f696e69745f3338375f656d756c61746f7200065f5f3830383700')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]


FORMAT_PARSER_PUBLICS=('lot7p_format_parse_specifier_','lot7p_format_parse_flags_')
FORMAT_PARSER_MODULE_TEMPLATE=bytes.fromhex('515689d631c9884b1789dac6431620e8e6000000894b0489c28038307222803839771d6b4b040a31d28a1083ea3001d140894b04803830722380383976e5eb1c80382a75178306048b168b52fc89530485d27d07f75b04804b140840c74308ffffffff80382e754340c743080000000080382a75198306048b168b52fc89530885d27d07c74308ffffffff40eb1d803830721880383977136b4b080a31d28a1083ea3001d140894b08ebe38a088d500180f94e7217763a80f96c7209761c80f9777417eb3280f9687417eb2b80f9467226761680f94c7419eb1d40804b1420eb1689d0804b1410eb0e89d0804b1480eb0689d0804b14405e59c3c642140080382d7506804a1408eb348038237506804a1401eb2980382b750a804a1404806214fdeb1a803820750cf6421404750f804a1402eb0980383075c0c642163040ebbe')

def format_parser_module_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('2940010000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0xa1,bytes.fromhex('800100000000515689d631c9884b1789dac6431620e8e6000000894b0489c28038307222803839771d6b4b040a31d28a1083ea3001d140894b04803830722380383976e5eb1c80382a75178306048b168b52fc89530485d27d07f75b04804b140840c74308ffffffff80382e754340c743080000000080382a75198306048b168b52fc89530885d27d07c74308ffffffff40eb1d803830721880383977136b4b080a31d28a1083ea3001d140894b08ebe3')),
        (0x91,bytes.fromhex('00011d6c6f7437705f666f726d61745f70617273655f7370656369666965725f0000000000')),
        (0xa1,bytes.fromhex('8001ab0000008a088d500180f94e7217763a80f96c7209761c80f9777417eb3280f9687417eb2b80f9467226761680f94c7419eb1d40804b1420eb1689d0804b1410eb0e89d0804b1480eb0689d0804b14405e59c3c642140080382d7506804a1408eb348038237506804a1401eb2980382b750a804a1404806214fdeb1a803820750cf6421404750f804a1402eb0980383075c0c642163040ebbe')),
        (0x91,bytes.fromhex('0001196c6f7437705f666f726d61745f70617273655f666c6167735ffa00000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]



CALLBACK_STORE_PUBLICS=('lot7p_set_voice_callback_', 'lot7p_set_voice_callback_alternate_')
CALLBACK_STORE_TEMPLATE=bytes.fromhex('5589e55389c3833800740485d2750b669cfa8913669d31c0eb05b8010000008d65fc5b5dc38d4000')

def callback_store_record_shape(symbol):
    shapes={
        'lot7p_set_voice_callback_': [
            (0x80,bytes.fromhex('09433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80aa4f53323230')),
            (0x88,bytes.fromhex('809b33664f70')),
            (0x88,bytes.fromhex('80fe44010043')),
            (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80e9')),
            (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
            (0x96,bytes.fromhex('055f54455854')),
            (0x99,bytes.fromhex('6931000000070201')),
            (0x88,bytes.fromhex('80fe4f01')),
            (0x96,bytes.fromhex('05434f4e5354')),
            (0x99,bytes.fromhex('a900000000080301')),
            (0x96,bytes.fromhex('06434f4e535432')),
            (0x99,bytes.fromhex('a900000000090301')),
            (0x96,bytes.fromhex('055f44415441')),
            (0x99,bytes.fromhex('a9000000000a0301')),
            (0x96,bytes.fromhex('045f425353')),
            (0x99,bytes.fromhex('a9000000000b0401')),
            (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
            (0x9a,bytes.fromhex('05')),
            (0xa1,bytes.fromhex('01000000005589e55389c3833800740485d2750b669cfa8913669d31c0eb05b8010000008d65fc5b5dc38d40005589e531c089ec5dc3')),
            (0x91,bytes.fromhex('0201196c6f7437705f7365745f766f6963655f63616c6c6261636b5f0000000000196c6f7437705f63616c6c6261636b5f73746f72655f656e645f2800000000')),
            (0x88,bytes.fromhex('809f6d61746833383772')),
            (0x88,bytes.fromhex('809f656d75333837')),
            (0x8a,bytes.fromhex('00')),
        ],
        'lot7p_set_voice_callback_alternate_': [
            (0x80,bytes.fromhex('09433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80aa4f53323230')),
            (0x88,bytes.fromhex('809b33664f70')),
            (0x88,bytes.fromhex('80fe44010043')),
            (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80e9')),
            (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
            (0x96,bytes.fromhex('055f54455854')),
            (0x99,bytes.fromhex('6931000000070201')),
            (0x88,bytes.fromhex('80fe4f01')),
            (0x96,bytes.fromhex('05434f4e5354')),
            (0x99,bytes.fromhex('a900000000080301')),
            (0x96,bytes.fromhex('06434f4e535432')),
            (0x99,bytes.fromhex('a900000000090301')),
            (0x96,bytes.fromhex('055f44415441')),
            (0x99,bytes.fromhex('a9000000000a0301')),
            (0x96,bytes.fromhex('045f425353')),
            (0x99,bytes.fromhex('a9000000000b0401')),
            (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
            (0x9a,bytes.fromhex('05')),
            (0xa1,bytes.fromhex('01000000005589e55389c3833800740485d2750b669cfa8913669d31c0eb05b8010000008d65fc5b5dc38d40005589e531c089ec5dc3')),
            (0x91,bytes.fromhex('0201236c6f7437705f7365745f766f6963655f63616c6c6261636b5f616c7465726e6174655f0000000000196c6f7437705f63616c6c6261636b5f6f746865725f656e645f2800000000')),
            (0x88,bytes.fromhex('809f6d61746833383772')),
            (0x88,bytes.fromhex('809f656d75333837')),
            (0x8a,bytes.fromhex('00')),
        ],
    }
    if symbol not in shapes:raise ValueError('Wrong callback store public')
    return shapes[symbol]


PORT_READER_TEMPLATES={'lot7p_read_port_byte_': b'R\x89\xc2)\xc0\xecZ\xc3', 'lot7p_read_port_word_': b'R\x89\xc2)\xc0f\xedZ\xc3'}

def port_reader_record_shape(symbol):
    shapes={
        'lot7p_read_port_byte_': [
            (0x80,bytes.fromhex('09433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80aa4f53323230')),
            (0x88,bytes.fromhex('809b33664f70')),
            (0x88,bytes.fromhex('80fe44010043')),
            (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80e9')),
            (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
            (0x96,bytes.fromhex('055f54455854')),
            (0x99,bytes.fromhex('690b000000070201')),
            (0x88,bytes.fromhex('80fe4f01')),
            (0x96,bytes.fromhex('05434f4e5354')),
            (0x99,bytes.fromhex('a900000000080301')),
            (0x96,bytes.fromhex('06434f4e535432')),
            (0x99,bytes.fromhex('a900000000090301')),
            (0x96,bytes.fromhex('055f44415441')),
            (0x99,bytes.fromhex('a9000000000a0301')),
            (0x96,bytes.fromhex('045f425353')),
            (0x99,bytes.fromhex('a9000000000b0401')),
            (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
            (0x9a,bytes.fromhex('05')),
            (0xa1,bytes.fromhex('01000000005289c229c0ec5ac331c0c3')),
            (0x91,bytes.fromhex('0201156c6f7437705f726561645f706f72745f627974655f0000000000146c6f7437705f706f72745f726561645f656e645f0800000000')),
            (0x88,bytes.fromhex('809f6d61746833383772')),
            (0x88,bytes.fromhex('809f656d75333837')),
            (0x8a,bytes.fromhex('00')),
        ],
        'lot7p_read_port_word_': [
            (0x80,bytes.fromhex('09433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80aa4f53323230')),
            (0x88,bytes.fromhex('809b33664f70')),
            (0x88,bytes.fromhex('80fe44010043')),
            (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80e9')),
            (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
            (0x96,bytes.fromhex('055f54455854')),
            (0x99,bytes.fromhex('690f000000070201')),
            (0x88,bytes.fromhex('80fe4f01')),
            (0x96,bytes.fromhex('05434f4e5354')),
            (0x99,bytes.fromhex('a900000000080301')),
            (0x96,bytes.fromhex('06434f4e535432')),
            (0x99,bytes.fromhex('a900000000090301')),
            (0x96,bytes.fromhex('055f44415441')),
            (0x99,bytes.fromhex('a9000000000a0301')),
            (0x96,bytes.fromhex('045f425353')),
            (0x99,bytes.fromhex('a9000000000b0401')),
            (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
            (0x9a,bytes.fromhex('05')),
            (0xa1,bytes.fromhex('01000000005289c229c066ed5ac38d400031c0c3')),
            (0x91,bytes.fromhex('0201156c6f7437705f726561645f706f72745f776f72645f0000000000146c6f7437705f776f72645f726561645f656e645f0c00000000')),
            (0x88,bytes.fromhex('809f6d61746833383772')),
            (0x88,bytes.fromhex('809f656d75333837')),
            (0x8a,bytes.fromhex('00')),
        ],
    }
    if symbol not in shapes:raise ValueError('Wrong port reader public')
    return shapes[symbol]

# Watcom 9.01 CLIB3R emits group-relative 32-bit targets and compact 56h
# FIXUPP records. Unused BSS is omitted from the flag setter.
def dos_error_call(site, define="SET_DOS_ERROR"):
    return Rel32Binding(site, "lot7p_set_dos_error_", define, "src/game/set_dos_error.asm")


def console_operands(*sites):
    return tuple(Abs32Binding(site, "_lot7p_console_lookahead", "CONSOLE_LOOKAHEAD",
                              "src/game/sound_driver_data.asm") for site in sites)



# Ordered OMF references from the allocator. Program startup sets the first
# pair, the CRT owns the second, and the main wrapper consumes the BSS pair.
ARGUMENT_STATE = {
    "RAW_COMMAND_LINE": "sound_driver_data", "PROGRAM_NAME": "sound_driver_data",
    "ARGUMENT_COUNT": "runtime_initialized_state", "ARGUMENT_VECTOR": "runtime_initialized_state",
    "GAME_ARGUMENT_COUNT": "main_wrapper", "GAME_ARGUMENT_VECTOR": "main_wrapper",
}


def argument_operand(site, define):
    if define in ARGUMENT_STATE:
        return Mixed32Binding("abs32", site, f"_lot7p_{define.lower()}", define,
                              f"src/game/{ARGUMENT_STATE[define]}.asm")
    return Mixed32Binding("rel32", site, f"lot7p_{define.lower()}_", define, f"src/game/{define.lower()}.asm")


COMMAND_OPERANDS = tuple(argument_operand(site, name) for site, name in (
    (15, "RAW_COMMAND_LINE"), (22, "PARSE_COMMAND_ARGUMENTS"), (35, "RAW_COMMAND_LINE"),
    (49, "ALLOCATE_MEMORY"), (61, "RAW_COMMAND_LINE"), (70, "ARGUMENT_VECTOR"),
    (97, "ARGUMENT_VECTOR"), (103, "PROGRAM_NAME"), (111, "ARGUMENT_VECTOR"),
    (126, "PARSE_COMMAND_ARGUMENTS"), (135, "ARGUMENT_VECTOR"), (149, "ARGUMENT_VECTOR"),
    (154, "ARGUMENT_COUNT"), (162, "GAME_ARGUMENT_COUNT"), (167, "ARGUMENT_VECTOR"),
    (172, "GAME_ARGUMENT_VECTOR"),
))


def runtime_call(site, name):
    return Rel32Binding(site, f"lot7p_{name.lower()}_", name, f"src/game/{name.lower()}.asm")


DOS_RECORD_CUTS = {"read_handle": (171,), "open_shared_handle": (173, 345),
                   "parse_command_arguments": (173,), "build_command_arguments": (171,), "write_handle": (174, 346)}


OPTION_LOOKUPS = ("has_command_line_option", "command_line_option_value")


def option_operands(value):
    comparison = Mixed32Binding("rel32", 54, "lot7p_compare_strings_ignore_case_",
                                "COMPARE_STRING_IGNORE_CASE", "src/game/compare_strings_ignore_case.asm")
    return (argument_operand(15, "ARGUMENT_COUNT"), argument_operand(31, "ARGUMENT_VECTOR"),
            comparison, *((argument_operand(63, "ARGUMENT_VECTOR"),) if value else ()),
            argument_operand(75 if value else 71, "ARGUMENT_COUNT"))


DOS_SERVICES = {
    "calibrate_delay": (
        bytes.fromhex("53515256b42ccd2131c088f089c3b42ccd2131c088f039c374f431f688c3b42ccd21"
                      "4638f374f78935000000005e5a595bc3"),
        (Abs32Binding(41, "_lot7p_delay_iterations", "DELAY_ITERATIONS_PER_SECOND",
                      "src/game/calibrate_delay.asm"),),
        ((6, 2), (16, 2), (30, 4))),
    "delay_milliseconds": (
        bytes.fromhex("5351525685c074290faf0500000000bee803000031d205f4010000f7f689c685c0750146"
                      "31c088c3b42ccd2138f34e75f75e5a595bc3"),
        (Abs32Binding(11, "_lot7p_delay_iterations", "DELAY_ITERATIONS_PER_SECOND",
                      "src/game/calibrate_delay.asm"),),
        ((42, 4),)),
    "delay_milliseconds_thunk": (
        bytes.fromhex("e900000000"),
        (Rel32Binding(1, "lot7p_delay_milliseconds_", "DELAY_MILLISECONDS",
                      "src/game/delay_milliseconds.asm"),), ()),
    "open_shared_handle": (
        bytes.fromhex("53515256575589e583ec0c8b751c803e20750346ebf88b452025830000008945f88a45f889f20a4524bf"
                      "ffffffffb43dcd21d1d0d1c88945f485c07c040fb77df4f64520030f84ad00000083ffff0f84a4000000"
                      "89f8e80000000085c00f859500000089f26631db31c0b443cd21720ff6c302740af6c1017405b000b406"
                      "f9d1d0d1c88945f485c07d126689fbb43ecd21d1d0d1c8bfffffffffeb5cf645210474206689fbb43ecd"
                      "21d1d0d1c8e800000000c70007000000b8ffffffffe91b010000f645204074308d55fc6689fb31c9b440"
                      "cd21d1d0d1c88945f485c07d196689fbb43ecd21d1d0d1c80fb745f4e800000000e9e500000083ffff0f"
                      "8572000000f645202074e38d452883c0048b40fc85c07505b88001000033050000000031c9a8807505b9"
                      "0100000089f20fb6c9b43ccd21d1d0d1c88945f485c07cac0fb745f46689c3b43ecd21d1d0d1c88945f4"
                      "85c07c968a45f889f20a4524b43dcd21d1d0d1c88945f485c00f8c7bffffff0fb77df489f8e800000000"
                      "243c89c289f8e80000000085c0740380ce208065f87f837df802750380ca03837df800750380ca01837d"
                      "f801750380ca02f6452010740380ca8089d00c40f64521037408f64521027410eb0c813d000000000002"
                      "0000750289c289f8e80000000089f8c95f5e5a595bc3"),
        (Mixed32Binding("rel32", 87, "lot7p_is_terminal_", "IS_TERMINAL",
                        "src/game/is_terminal.asm"),
         Mixed32Binding("rel32", 174, "lot7p_errno_address_", "ERRNO_ADDRESS",
                        "src/game/errno_address.asm"),
         Mixed32Binding("rel32", 239, "lot7p_set_dos_error_", "SET_DOS_ERROR",
                        "src/game/set_dos_error.asm"),
         Mixed32Binding("abs32", 283, "_lot7p_file_create_mask", "FILE_CREATE_MASK",
                        "src/game/runtime_file_and_opl_data.asm"),
         Mixed32Binding("rel32", 374, "lot7p_get_handle_flags_", "GET_HANDLE_FLAGS",
                        "src/game/get_handle_flags.asm"),
         Mixed32Binding("rel32", 385, "lot7p_is_terminal_", "IS_TERMINAL",
                        "src/game/is_terminal.asm"),
         Mixed32Binding("abs32", 456, "_lot7p_default_stream_translation", "DEFAULT_FILE_MODE",
                        "src/game/runtime_initialized_state.asm"),
         Mixed32Binding("rel32", 471, "lot7p_set_handle_flags_", "SET_HANDLE_FLAGS",
                        "src/game/set_handle_flags.asm")),
        ((46, 8), (104, 27), (141, 8), (165, 8), (208, 8), (226, 8), (303, 8), (325, 8), (348, 8))),
    "set_handle_raw_mode": (
        bytes.fromhex("535152565589e583ec0489c6e8000000000c4089c389f089dae800000000f6c720743b6689f3b000b444"
                      "cd21d1d2d1ca8955fc85d27d0b0fb745fce800000000eb1e8a55fc6689f380ca2030f6b001b444cd21d1"
                      "d2d1ca8955fc85d27cd931c0c95e5a595bc3"),
        (Rel32Binding(13, "lot7p_get_handle_flags_", "GET_HANDLE_FLAGS", "src/game/get_handle_flags.asm"),
         Rel32Binding(26, "lot7p_set_handle_flags_", "SET_HANDLE_FLAGS", "src/game/set_handle_flags.asm"),
         dos_error_call(60)),
        ((38, 10), (75, 12))),
    "read_handle": (
        bytes.fromhex("5156575589e583ec105089d789d9e80000000089c28945f485c07515e800000000c70004000000b8ffff"
                      "ffffe99a000000f6c201750de800000000c70006000000ebe4f6c2407427668b5dec89fab43fcd21d1d0"
                      "d1c88945f08945f885c00f8d640000000fb745f0e800000000eb5cc745f800000000895dfc668b5dec8b"
                      "4dfc89fab43fcd21d1d0d1c889c68945f085c07cd1743389f889fa31db01feeb1180381a741080380d74"
                      "068a0843880a424039f072eb015df8295dfc01dff645f5207506837dfc0075b18b45f8c95f5e59c3"),
        (Rel32Binding(15, "lot7p_get_handle_flags_", "GET_HANDLE_FLAGS", "src/game/get_handle_flags.asm"),
         Rel32Binding(29, "lot7p_errno_address_", "ERRNO_ADDRESS", "src/game/errno_address.asm"),
         Rel32Binding(55, "lot7p_errno_address_", "ERRNO_ADDRESS", "src/game/errno_address.asm"),
         dos_error_call(105)),
        ((78, 8), (130, 8))),
    # Complete CODE, external operands, handwritten hardware instructions.
    "parse_command_arguments": (
        bytes.fromhex("5156575589e583ec0c89d6895df431c98038207405803809750340ebf38038000f84a800000080382275"
                      "3a408945f889c28038220f845b0000008038000f845200000080385c750d8078012274068078015c7501"
                      "408d580185f674058a0088024289d8ebcc8945f889c280380074268038207421803809741c80385c7507"
                      "807801227501408d580185f674058a0088024289d8ebd58d5801895dfc8d590185f6741d8b7df8893c8e"
                      "89d98038007505c60200eb1a8b45fcc60200e951ffffff89d980380074088b45fce942ffffff8b55f489"
                      "0289c8c95f5e59c3"),
        (), ()),
    "build_command_arguments": (
        bytes.fromhex("53515256575589e583ec088d5df8a10000000031d2e800000000408b4df88945fc2b0d00000000c1e002"
                      "4183c00401c8e80000000089c285c074598b350000000001c889d7a300000000068cd88ec05789c8c1e9"
                      "02f2a58ac880e103f2a45f07a1000000008b1d0000000089188b0d000000008d5df883c10489d089cae8"
                      "000000008b45fc8b1500000000c7048200000000eb05a300000000a3000000008b45fca300000000a100"
                      "000000a300000000c95f5e5a595bc3"),
        COMMAND_OPERANDS, ()),
    "raw_write_handle": (
        bytes.fromhex("5156575589e583ec0889c68955f8895dfce800000000a880742cb0026689f331d2b4428bcac1e910cd21"
                      "66d1d266d1cac1e210668bd089d785d27d0a0fb7c2e800000000eb328b55f88b4dfc6689f3b440cd21d1"
                      "d0d1c889c689c789c285c07d050fb7c0ebd93b45fc740be800000000c7000c00000089d0c95f5e59c3"),
        (runtime_call(18, "GET_HANDLE_FLAGS"), dos_error_call(64), runtime_call(108, "ERRNO_ADDRESS")),
        ((33, 21), (79, 8))),
    "write_handle": (
        bytes.fromhex("5156575589e583ec18505253e80000000089c28945ec85c07515e800000000c70004000000b8ffffffff"
                      "e99f010000a802750de800000000c70006000000ebe5a8807432668b5de431c2b002b4428bcac1e910cd"
                      "2166d1d266d1cac1e210668bd08955e885d27d0e0fb745e8e800000000e958010000f645ec407437668b"
                      "5de48b55e08b4ddcb440cd21d1d0d1c889c68945e885c07cd13b45dc0f842b010000e8000000008975dc"
                      "c7000c000000e918010000e80000000089c63db00000007305e800000000bf0002000081fe3002000073"
                      "05bf8000000089f829c489e08945f031c08945fc8945f88b45e031f68945f48b45fc3b45dc0f83960000"
                      "008b45f480380a754a8b45f0c604060d4639fe753e668b5de489c289f9b440cd21d1d0d1c889c68945e8"
                      "85c00f8c3affffff39f87415e800000000c7000c0000008b45f801f0e9870000008b45fc31f68945f88b"
                      "55f48b45f08a12ff45fc88140646ff45f439fe758c668b5de489c289f9b440cd21d1d0d1c889c68945e8"
                      "85c00f8ce6feffff39f875ac8b45fc31f68945f8e95effffff85f67434668b5de48b55f089f1b440cd21"
                      "d1d0d1c889c28945e885c00f8cb3feffff39f07412e800000000c7000c0000008b45f801d0eb038b45dc"
                      "c95f5e59c3"),
        (runtime_call(13, "GET_HANDLE_FLAGS"), runtime_call(27, "ERRNO_ADDRESS"),
         runtime_call(52, "ERRNO_ADDRESS"), dos_error_call(109), runtime_call(161, "ERRNO_ADDRESS"),
         runtime_call(180, "AVAILABLE_STACK_BYTES"), runtime_call(194, "STACK_OVERFLOW"),
         runtime_call(307, "ERRNO_ADDRESS"), runtime_call(442, "ERRNO_ADDRESS")),
        ((76, 21), (134, 8), (218, 4), (281, 8), (365, 8), (416, 8))),
    "has_command_line_option": (
        bytes.fromhex("53515256575589c6bb010000008b150000000031ff39da7e3ab904000000a1000000008b14018a2280fc"
                      "2d740580fc2f75134289f0e80000000085c07507bf01000000eb0e8b2d000000004383c10439eb7ccb89"
                      "f85d5f5e5a595bc3"),
        option_operands(False), ()),
    "command_line_option_value": (
        bytes.fromhex("53515256575589c6bb010000008b150000000031ff39da7e3eb904000000a1000000008b14018a2280fc"
                      "2d740580fc2f75174289f0e80000000085c0750ba100000000438b3c98eb0e8b2d000000004383c10439"
                      "eb7cc789f85d5f5e5a595bc3"),
        option_operands(True), ()),
    "save_segment_registers": (
        bytes.fromhex("5289c28cc8668942028cd8668942068cc06689028cd0668942048ce0668942088ce86689420a5ac3"),
        (), ((3, 2), (9, 2), (15, 2), (20, 2), (26, 2), (32, 2))),
    "is_terminal": (
        bytes.fromhex("5351526689c3b000b444cd21d1d2d1caf6c2800f95c00fb6c05a595bc3"), (), ((6, 10),)),
    "read_console_input": (
        bytes.fromhex("a100000000c705000000000000000085c07507b401cd210fb6c0c3"), console_operands(1, 7), ((19, 4),)),
    "read_console_byte": (
        bytes.fromhex("a100000000c705000000000000000085c07507b408cd210fb6c0c3"), console_operands(1, 7), ((19, 4),)),
    "console_input_available": (
        bytes.fromhex("833d00000000007406b801000000c3b40bcd21669898c3"), console_operands(2), ((15, 4),)),
    "delete_file": (
        bytes.fromhex("5289c2b441cd21d1d0d1c885c07d0a0fb7c0e800000000eb0231c05ac3"),
        (dos_error_call(19, "FUNCTION_2E97F"),), ((3, 8),)),
    "close_handle": (
        bytes.fromhex("535289c26689c3b43ecd21d1d0d1c885c07c0d89d031d2e80000000031c0eb10"
                      "e800000000c70004000000b8ffffffff5a5bc3"),
        (Rel32Binding(24, "lot7p_set_handle_flags_", "SET_HANDLE_FLAGS", "src/game/set_handle_flags.asm"),
         Rel32Binding(33, "lot7p_errno_address_", "ERRNO_ADDRESS", "src/game/errno_address.asm")), ((7, 8),)),
    "seek_handle": (
        bytes.fromhex("5189d96689c388c8b4428bcac1e910cd2166d1d266d1cac1e210668bd089d085"
                      "d27d0d0fb7c2e800000000b8ffffffff59c3"), (dos_error_call(39),), ((6, 23),)),
    "tell_handle": (
        bytes.fromhex("5351526689c331d2b001b4428bcac1e910cd2166d1d266d1cac1e210668bd089"
                      "d085d27d0f0fb7c2e800000000b8ffffffffeb0a35000000c005000000405a595bc3"),
        (dos_error_call(41),), ((10, 21),)),
    "read_stream_handle": (
        bytes.fromhex("5189d96689c3b43fcd21d1d0d1c889c285c07d080fb7c0e80000000059c3"),
        (dos_error_call(24),), ((6, 8),)),
    "set_handle_flags": (
        bytes.fromhex("5380ce4089d38b1500000000891c825bc3"),
        (Abs32Binding(8, "_lot7p_handle_flags", "HANDLE_FLAGS_POINTER", "src/game/runtime_file_and_opl_data.asm"),), ()),
    "get_interrupt_vector": (
        bytes.fromhex("535189c3803d00000000027211803d0000000008770866b8022588d9eb0e81e3ff"
                      "00000080cf3530c96689d806cd218cc20789d8595bc3"),
        tuple(Abs32Binding(i, "_lot7p_dos_extender_kind", "DOS_EXTENDER_KIND", "src/game/sound_driver_data.asm")
              for i in (6, 15)), ((44, 6),)),
}
DOS_PUBLICS = {f"lot7p_{stem}_": stem for stem in DOS_SERVICES}
DOS_OPERANDS = {bindings for _, bindings, _ in DOS_SERVICES.values() if bindings}


def small_model_body(code, bindings, cuts, exports):
    """Each LEDATA restarts fixup sites. External ordinals span all records."""
    def named(value):
        return bytes([len(value)]) + value.encode("ascii")

    externals = []
    body = []
    for lo, hi in zip((0, *cuts), (*cuts, len(code))):
        part = [b for b in bindings if lo <= b.offset < hi]
        added = list(dict.fromkeys(b.symbol for b in part
                                   if b.symbol != "_TEXT" and b.symbol not in externals))
        if added:
            body.append((0x8c, b"".join(named(name) + b"\0" for name in added)))
            externals.extend(added)
        body.append((0xa1, b"\x80\x01" + lo.to_bytes(4, "little") + code[lo:hi]))
        if part:
            fixups = bytearray()
            for b in part:
                if b.offset + 4 > hi:
                    raise ValueError("Small-model operand straddles OMF records")
                absolute = isinstance(b, Abs32Binding) or getattr(b, "kind", None) == "abs32"
                if b.symbol == "_TEXT":
                    if not absolute or code[b.offset:b.offset+4] != b.symbol_addend.to_bytes(4, "little"):
                        raise ValueError("Expected a local CODE pointer with its exact offset")
                    fixups.extend((0xe4, b.offset - lo, 0x54, 1))
                else:
                    fixups.extend((0xe4 if absolute else 0xa4, b.offset - lo, 0x56, externals.index(b.symbol) + 1))
            body.append((0x9d, bytes(fixups)))
        publics = b"".join(named(name) + offset.to_bytes(4, "little") + b"\0"
                           for name, offset in exports.items() if lo <= offset < hi)
        if publics:
            body.append((0x91, b"\0\1" + publics))
    return body


# Watcom 9.01 small-model x87 modules. Each member may publish several
# routines, including an EXTDEF resolved back to a PUBDEF in the same member.
# One 9.01 object for both decimal fields. The mantissa jumps back into
# the exponent's POP ESI / RET. Accept only the complete object and its
# actual public offsets, then select the span for each original placement.
FIELD_PUBLICS = {"lot7p_format_exponent_": 0, "lot7p_format_mantissa_": 162}
FIELD_CODE = bytes.fromhex("56575589e583ec0c89d7894df489c689d885d27d08c645fc2df7dfeb04c645fc2bbb64000000b9030000"
                      "0039df7d15bb0a000000b90200000039df7d07b90100000089cb85c0750cb80200000083f903750289c8"
                      "8d50018955f83b55f47f3c39c17f348a55fc88164639c87e0648c60630ebf589f899f7fb83c030880689"
                      "f899f7fbb90a00000089d889d799f7f94689c385c07406ebdc41894df88b45f8c95f5ec35689de85c975"
                      "0e85db7f0ac6003040c6002e40ebe985f67e0e803a0074094e8a1a42881840ebee85f67e074ec6003040"
                      "ebf5c6002e4085c97e0e85f6740a4946c600304085c975f285c97eb2803a00740b498a1a4288184085c9"
                      "75f085c9749e49c6003040ebf5")
FILL_CODE = bytes.fromhex("515789d989c788d0061e075788c4d1e9f266ab11c9f2aa5f0789f85f59c3")
NUMERIC_LEAVES = {
    "runtime_float_3ae5c": ("format_exponent", "lot7p_format_exponent_", FIELD_CODE[:162]),
    "runtime_float_3aefe": ("format_exponent", "lot7p_format_mantissa_", FIELD_CODE[162:]),
    "fill_bytes": ("fill_bytes", "lot7p_fill_bytes_", FILL_CODE),
}
NUMERIC_PUBLICS = {public: code for _, public, code in NUMERIC_LEAVES.values()}


# Lot7P waits before loading the control word and uses a near branch
# in the 287/387 test. Keep the original instruction streams intact.
X87_ASSEMBLY = {
    "chp": bytes.fromhex("509bd93c249bff3424c64424011f9bd92c24d9fc9bd96c24049b8d642408c3"),
    "ini87386": bytes.fromhex("66509bdbe3d9e8d9eedef9d9c0d9e0ded99bdfe0b0029e0f8402000000b003"
                              "9bdbe39bd92c24668704246658c3"),
}


# Watcom 9.01 CLIB3R, INT386XA. Both register loaders push an address
# into the same three-byte vector table. The member places its table
# addends in FIXUPP. WASM places them in LEDATA instead.
INTERRUPT_PARTS = (
    ("execute_dos_interrupt", 0, 55),
    ("load_interrupt_registers", 55, 36),
    ("execute_extended_interrupt", 91, 74),
    ("load_extended_interrupt_registers", 165, 51),
    ("interrupt_stubs", 216, 768),
)
INTERRUPT_LEAS = (60, 175)


def check_interrupt_module(code, table):
    if (len(code) != 984 or type(table) is not int or not 0 <= table <= (1 << 32) - 768
            or any(code[site:site+4] != table.to_bytes(4, "little") for site in INTERRUPT_LEAS)):
        raise ValueError("Invalid Watcom interrupt table address")
    # Hash the original member representation after checking both operands.
    digest = sha256(code[:60] + bytes(4) + code[64:175] + bytes(4) + code[179:])
    if digest.hexdigest() != "bacde55193ac528058126f7c7887dd82296f1b3f6da4a64b8edd48d8bd8d6799":
        raise ValueError("Changed Watcom interrupt frame or vector")


def check_heap_module(code):
    # CLIB3R member 17. The first five bytes of the release span branch
    # to cleanup. __MemFree starts after this branch at +176.
    if (len(code) != 443 or code[171:176] != b"\xe9\x06\x01\0\0"
            or sha256(code).hexdigest() != "615794c906ab573e453ec7233fa9563852d1df4ba4b4fbbed8f68cdcd4e1d808"):
        raise ValueError("Wrong Watcom near heap block manager")


# Checked against whole _TEXT contributions in the original MATH387R.LIB.
# The exp limit constants and both stack wrappers are part of the proof,
# but only instructions from the assembly bodies belong in KEEP.
MATH387_TEXT = {
    "dosinite": (("initialize_fpu_runtime", 49), ("install_fpu_handler", 200),
                 ("build_fpu_interrupt_gate", 27), ("install_fpu_vector", 76),
                 ("configure_machine_fpu", 32), ("shutdown_fpu_runtime", 122),
                 ("restore_fpu_vector", 58), ("update_fpu_machine_flags", 33)),
    "pow387": (("floating_power", 293), ("floating_integer_power", 35), ("floating_power_stack", 16)),
    "exp387": (("runtime_exp_limits", 16), ("floating_exp_entry", 8),
               ("floating_exponential", 164), ("floating_exp_stack", 12)),
}
MATH387_HASHES = {
    "dosinite": "dcf723963def2981b4b39ea1c66ee4634fc81f924dd5ee09a6baed9a400a2c4c",
    "pow387": "cb9c140091c442da43dee52cefa5ed57de91b4208230c1803d6db88fccb6029e",
    "exp387": "e7cee3de05be5f74153a7f99d3b7a6d1df06ec29b897a00085aaeed315fe9f4a",
}


def check_x87_member(module, code):
    if module not in X87_ASSEMBLY or code != X87_ASSEMBLY[module]:
        raise ValueError("Wrong x87 truncation, generation test or control-word restoration")


def check_decimal_returns(code):
    """All three short branches target the same POP ESI / RET."""
    if len(code) != 265 or code[160:162] != b"\x5e\xc3":
        raise ValueError("Missing decimal fields' shared exit")
    for site, opcode in ((181, 0xeb), (236, 0x7e), (256, 0x74)):
        if code[site:site+2] != bytes([opcode, (160 - site - 2) & 0xff]):
            raise ValueError("Misdirected mantissa return")


def numeric_records(symbol):
    if symbol not in NUMERIC_PUBLICS:
        raise ValueError("Unknown decimal field or buffer fill")
    if symbol in FIELD_PUBLICS:
        code, cuts, exports = FIELD_CODE, (171,), FIELD_PUBLICS
    else:
        code, cuts, exports = FILL_CODE, (), {symbol: 0}
    records = errno_invalid_record_shape()
    records[6] = (0x99, b"\x29" + len(code).to_bytes(4, "little") + b"\x06\x02\x01")
    records[17:21] = small_model_body(code, (), cuts, exports)
    return records


MATH_EXPORTS = {
    "runtime_float_3af65": {"lot7p_adjust_field_": 0, "lot7p_float_to_text_": 101},
    "format_floating_argument": {"lot7p_format_floating_argument_": 0},
    "format_float_decimal": {"lot7p_format_decimal_": 0},
    "parse_floating_text": {"lot7p_parse_floating_text_": 0},
    "put_string": {"lot7p_put_string_": 0},
    "math_errno": {"lot7p_domain_errno_": 0, "lot7p_range_errno_": 7, "lot7p_set_error_number_": 12},
    "set_math_error_handler": {"lot7p_set_math_error_handler_": 0},
    "runtime_binary64_helpers": {"lot7p_classify_": 0, "lot7p_decimal_shift_": 114,
                                 "lot7p_scale_decimal_": 175},
    "math_error_dispatch": {"lot7p_math1_error_": 0, "lot7p_math2_error_": 10},
    "runtime_math_error_callback": {"lot7p_math_error_callback_": 0},
    "math_error_stack_entry": {"lot7p_input_error_": 0},
    "power_error_dispatch": {"lot7p_power_error_": 0},
}
MATH_PUBLICS = {next(iter(exports)): stem for stem, exports in MATH_EXPORTS.items()}
MATH_CUTS = {"runtime_float_3af65": (172, 343, 517),
             "runtime_binary64_helpers": (171, 343), "math_error_dispatch": (172,),
             "format_floating_argument": (173,), "format_float_decimal": (173, 345),
             "parse_floating_text": (171, 346)}
MATH_SOFTWARE = {"format_floating_argument", "put_string", "math_errno", "set_math_error_handler"}


def math_data(site, name, define, owner, addend=0):
    return Mixed32Binding("abs32", site, f"_lot7p_{name}", f"STATE_{define}", f"src/game/{owner}.asm", addend)


def math_call(site, name, define, owner):
    key = f"FUNCTION_{define}" if define else "LOCAL_PUBLIC"
    return Mixed32Binding("rel32", site, f"lot7p_{name}_", key, f"src/game/{owner}.asm")


MATH_UNITS = {
    "runtime_float_3af65": (
        bytes.fromhex("5156575589e583ec0489c789d639da744f897dfc8a68018d140301f04e484a8a084b880a3b45fc75f380"
                      "3f2e75094b8d041fc60030eb1d803f2b7405803f2d751380fd2e750e8d041f4bc600308d041f8a178810"
                      "ba2000000089f8e800000000c95f5e59c356575589e583ec348b7d108945f088cd8d45cc50ff7204ff32"
                      "e80000000085c0741f8b45f031f6eb0c39fe7d068a5435cc88104046807c35cc0075ede98d0100008a4d"
                      "2080f9477558dd02d9e1dd5de0d9eedc5de0dfe09e743edd45e0d9ecd9c9d9f1dd55e0e800000000db5d"
                      "fc837dfcfc7c053b5dfc7f04b145eb24d9eedc5de0dfe09e7703ff45fcc7451400000000b1462b5dfceb"
                      "09c7451400000000b14680f945752589d8f7d83b45147d088d43023b45147f148b45f0ba2a00000089fb"
                      "e800000000e91701000089de807d20457512837d14007e058d7301eb077d058b751401de8b028945e88b"
                      "42048945ecd9eedc5de8dfe09e741c80f9457417837d14007411ff7514ff75ecff75e8e800000000dd5d"
                      "e88d45cc500fb6c1508d45f4508d45f85056ff75ecff75e88b55f0e8000000008d4201837df4007405c6"
                      "022deb0784ed7405c6022b89c280f94575538b5d1489f189d08d55cc2b4d14e80000000089c389c689c2"
                      "2b75f0807d1c00740d39fe7d098a451c468d53018803d9eedc5de8dfe09e74068b45142945f88b5d1889"
                      "f989d08b55f829f1e80000000001c6eb2a8b5df889d0432b45f001f301d839c77d058d7701eb148b5df8"
                      "89f189d08d55cce80000000089c62b75f039fe0f8fe1feffff8b45f089f289fbe800000000c95f5ec214"
                      "00"),
        (math_call(92, "fill_bytes", "236C3", "fill_bytes"),
         math_call(127, "classify", "3B3DB", "runtime_binary64_helpers"),
         Mixed32Binding("rel32", 204, "__CHP", "FUNCTION_309D0", "src/game/truncate_floating_integer.asm"),
         math_call(295, "fill_bytes", "236C3", "fill_bytes"),
         math_call(372, "scale_decimal", "3B48A", "runtime_binary64_helpers"),
         math_call(406, "format_decimal", "3B55D", "format_float_decimal"),
         math_call(452, "format_mantissa", "3AEFE", "runtime_float_3aefe"),
         math_call(513, "format_exponent", "3AE5C", "runtime_float_3ae5c"),
         math_call(554, "format_mantissa", "3AEFE", "runtime_float_3aefe"),
         math_call(579, "adjust_field", None, "runtime_float_3af65"))),
    "format_floating_argument": (
        bytes.fromhex("5156575589e583ec0c89c689df31c9894f0c894dfc8a6f158cdb88e980fd47721d762880fd66720c7638"
                      "80fd67741ce99900000080fd657422e98f00000080fd450f82860000007612eb17837f08007507c74708"
                      "0100000080ed02c745fc010000008302088b128b42f88945f48b42fc8945f8837f08ff7507c747080600"
                      "00008a4715245f0fb6c05031c088e8508d55f46a038b5f08ff75fc31c96a2789f0e800000000803e2a75"
                      "04c647162ac6462700803e20750346ebf889f089fa8cdbe80000000089f0c74708ffffffff6689da89ec"
                      "5d5f5e59c3"),
        (math_call(160, "float_to_text", "3AFCA", "runtime_float_3af65"),
         math_call(192, "copy_floating_result", "3795B", "copy_floating_result"))),
    "format_float_decimal": (
        bytes.fromhex("53515256575589e583ec248b5d248b4d288b752c8b7d345731c0ff75208906ff751c8901e80000000085"
                      "c0740789fbe94c0100006631c0668945f0668945f2668945f4668945f6d9eedc5d1cdfe09e0f84e30000"
                      "00760edd451cd9e0c706ffffffffdd5d1c51ff7520ff751ce8000000008b11ddd885d27d02f7da8d1452"
                      "8d4205c745fc0a00000099f77dfc89c28339007d02f7da8911837d3046750201d385db7c5983fb127e05"
                      "bb120000008d45f05053ff7520ff751c8b01e80000000085c074390101837d3046751801c383fb017d07"
                      "bb01000000eb0a83fb127e05bb120000008d45f05053ff7520ff751c8b01e80000000085c07e0343ff01"
                      "0fbf45f28945f80fbf45f00b45f88945f80fbf45f48945fc8b45f80b45fc8945fc0fbf45f68945f88b45"
                      "fc0b45f8750c89068901837d3046750229d383fb017d07bb01000000eb0a83fb127e05bb120000008d45"
                      "f08d55dce8000000008d75dc89fb068cd88ec05766ad84c0741366ab84e4740e66ad84c0740766ab84e4"
                      "75e8a8aa5f0789d8c95f5e5a595bc21c00"),
        (math_call(37, "classify", "3B3DB", "runtime_binary64_helpers"),
         math_call(109, "split_binary64_exponent", "3BA73", "binary64_split_exponent"),
         math_call(187, "decimal_shift", "3B44D", "runtime_binary64_helpers"),
         math_call(241, "decimal_shift", "3B44D", "runtime_binary64_helpers"),
         math_call(341, "digits_string", "3B94A", "runtime_output_and_digits"))),
    "parse_floating_text": (
        bytes.fromhex("535156575589e583ec28528945f48a1080fa20740a80fa09720880fa0d770340ebec8d580130c980fa2b"
                      "740780fa2d7504b10189d8b33031d231f68a38887dfc4080ff2e750af6c108752f80c908ebeb80ff3072"
                      "2580ff397720f6c1087401460a5dfc80fb30740d83fa117d078a7dfc887c15d84280c904ebc131dbf6c1"
                      "040f846f000000807dfc657412807dfc45740c807dfc647406807dfc4475538d78ff897df88d78018a28"
                      "80fd2b740880fd2d750580c90289f880e1fb8a2880fd30721e80fd39771981fbe80300007d0b6bdb0a0f"
                      "b6fd01fb83eb3080c90440ebdbf6c1027402f7dbf6c10475068b45f8eb01488945f429f383fa117e0a83"
                      "ea1101d3ba1100000085d27e0b807c15d73075044a43ebf185d2750b8955ec8955f0e970000000c64415"
                      "d8008d45d88d55ece80000000081fb340100007e24e800000000f6c1017408dd0500000000eb41a10000"
                      "00008945eca1040000008945f0eb3481fbbbfeffff7d0ce80000000031c08945ecebe785db740f53ff75"
                      "f0ff75ece800000000dd5decf6c1017408dd45ecd9e0dd5dec837dd40074088b55d48b45f48902dd45ec"
                      "c95f5e595bc3"),
        (math_call(303, "digits_to_double", "3B778", "runtime_decimal_digits"),
         math_call(316, "range_errno", "3B81D", "math_errno"),
         math_data(327, "huge", "15AC", "shared_data"),
         math_data(334, "huge", "15AC", "shared_data"),
         math_data(342, "huge", "15B0", "shared_data", 4),
         math_call(360, "range_errno", "3B81D", "math_errno"),
         math_call(383, "scale_decimal", "3B48A", "runtime_binary64_helpers"))),
    "put_string": (
        bytes.fromhex("5351565789c189d3837a0800750789d0e80000000031fff6430d04740d80630dfbbf01000000804b0d02"
                      "31f631c08a014185c0740e89dae80000000083f8ff75eb89c685ff741580630dfd804b0d0485f6750989"
                      "d8e80000000089c689f05f5e595bc3"),
        (math_call(17, "allocate_stream_buffer", "26552", "allocate_stream_buffer"),
         math_call(56, "write_text_byte", "2E64E", "shared_library_2e64e"),
         math_call(86, "flush_stream", "2649B", "flush_stream"))),
    "math_errno": (
        bytes.fromhex("b80d000000eb05b80e0000005289c2e80000000089105ac3"),
        (math_call(16, "errno_address", "26546", "errno_address"),)),
    "set_math_error_handler": (
        bytes.fromhex("a300000000c3"),
        (math_data(1, "math_handler", "37D8", "runtime_voice_music_fpu_data"),)),
    "runtime_binary64_helpers": (
        bytes.fromhex("53525589e583ec088b55188b45108945f88b45148945fc668b45fe6625f07f663df07f754589d0f645ff"
                      "8074068d4201c6022d0fb75dfa0fb755f809da0fb75dfc09da668b5dfe80e30f30ff0fb7db09da75088b"
                      "1500000000eb068b15000000008910b801000000eb0231c0c95a5bc20c005351525589e58b5d1c8b4d20"
                      "39d8741389da29c252ff7518ff7514e800000000dd5d148d451489cae80000000089d889cae800000000"
                      "5d5a595bc21000505351525589e583ec088b4d20dd4518dc1d00000000dfe09e750fa100000000894518"
                      "a104000000eb1bdd4518dc1d00000000dfe09e7510a100000000894518a10400000089451cb800000000"
                      "85c97d1a89caf7da81fa340100007e27dd4518dc700281ead8000000eb1689ca81f9340100007e0fdd45"
                      "18dc48028d9128ffffffdd5d18c745f800000000c745fc0000f03f0fbf1839da7c0bdd45f8dc480229da"
                      "dd5df885d2740b6683380174e483c00aebdf85c97d08dd4518dc75f8eb06dd4518dc4df8dd5d18dd4518"
                      "c95a595b58c20c00"),
        (math_data(85, "inf", "1498", "shared_data"),
         math_data(93, "nan", "149C", "shared_data"),
         math_call(142, "scale_decimal", None, "runtime_binary64_helpers"),
         math_call(155, "round_integer", "3B8DA", "runtime_output_and_digits"),
         math_call(164, "digit_count", "3B8A0", "runtime_output_and_digits"),
         math_data(193, "infinity", "15D0", "runtime_binary64_constants"),
         math_data(203, "largest", "15E0", "runtime_binary64_constants"),
         math_data(211, "largest", "15E4", "runtime_binary64_constants", 4),
         math_data(222, "neg_infinity", "15D8", "runtime_binary64_constants"),
         math_data(232, "neg_largest", "15E8", "runtime_binary64_constants"),
         math_data(240, "neg_largest", "15EC", "runtime_binary64_constants", 4),
         math_data(248, "scale_table", "15F0", "runtime_binary64_constants"))),
    "math_error_dispatch": (
        bytes.fromhex("5389d3e8000000005bc351565589e583ec2089c18b028945e88b42048945ec8b038945f08b43048945f4"
                      "f6c1407407be01000000eb3af6c1807407be02000000eb2ef6c5017407be03000000eb22f6c5087407be"
                      "04000000eb16f6c5027407be06000000eb0af6c5047405be0500000089c883e01f8b0485fcffffff8975"
                      "e08945e4f6c510740ddd0500000000d9e0dd5df8eb40f6c520740731c08945f8eb31f6c5407410c745f8"
                      "00000000c745fc0000f03feb1ff6c580740fa1000000008945f8a104000000eb088b038945f88b430489"
                      "45fc8d45e0e800000000c95e59c3"),
        (math_call(4, "math2_error", None, "math_error_dispatch"),
         math_data(120, "function_names", "3778", "runtime_voice_music_fpu_data", -4),
         math_data(137, "huge", "15AC", "shared_data"),
         math_data(187, "huge", "15AC", "shared_data"),
         math_data(195, "huge", "15B0", "shared_data", 4),
         math_call(216, "math_error_callback", "3B362", "runtime_math_error_callback"))),
    "runtime_math_error_callback": (
        bytes.fromhex("535289c3ff150000000085c0754f8b03ba340000008b048500000000e800000000b800000000ba340000"
                      "00e800000000ba340000008b4304e800000000b80a000000ba34000000e800000000833b017507e80000"
                      "0000eb05e800000000dd43185a5bc3"),
        (math_data(6, "math_handler", "37D8", "runtime_voice_music_fpu_data"),
         math_data(17, "standard_streams", "1CB8", "runtime_initialized_state", 52),
         math_data(24, "error_messages", "15B4", "shared_data"),
         math_call(29, "put_string", "3B83D", "put_string"),
         math_data(34, "in_text", "1491", "shared_data"),
         math_data(39, "standard_streams", "1CB8", "runtime_initialized_state", 52),
         math_call(44, "put_string", "3B83D", "put_string"),
         math_data(49, "standard_streams", "1CB8", "runtime_initialized_state", 52),
         math_call(57, "put_string", "3B83D", "put_string"),
         math_data(67, "standard_streams", "1CB8", "runtime_initialized_state", 52),
         math_call(72, "write_text_byte", "2E64E", "shared_library_2e64e"),
         math_call(82, "domain_errno", "3B816", "math_errno"),
         math_call(89, "range_errno", "3B81D", "math_errno"))),
    "math_error_stack_entry": (
        bytes.fromhex("505351525589e583ec088a4d2080f901722f80f903760780f9047411eb2388c80c400fb6c08d551880cc"
                      "20eb38d9eedc5d18dfe09e760a31c08945f88945fceb2c0fb6d980cf0189da80ce8080f906750fd9eedc"
                      "5d18dfe09e760580cf1089da89d08d5518e800000000dd5df8dd45f8c95a595b58c20c00"),
        (math_call(102, "math1_error", "3AD21", "math_error_dispatch"),)),
    "power_error_dispatch": (
        bytes.fromhex("5053525589e583ec088a45243c01772f84c07524d9eedc5d1cdfe09e730a31c08945f88945fceb457607"
                      "b847800000eb2eb847400000eb27b847200000eb20d9eedc5d1cdfe09e73d5d9eedc5d14dfe09e7307b8"
                      "07810000eb05b8071100008d55148d5d1ce800000000dd5df8dd45f8c95a5b58c21400"),
        (math_call(102, "math2_error", "3AD2B", "math_error_dispatch"),)),
}
MATH_OPERANDS = {bindings for _, bindings in MATH_UNITS.values()}


class MathFragment(Mixed32Fragment):
    def bind(self, defines):
        # Resolve a call within the same compiler unit from its public table.
        # The assembly version uses a local label, never a NASM definition.
        for b in self.bindings:
            if b.define != "LOCAL_PUBLIC":
                continue
            stem = b.target_source.split("/")[-1][:-4]
            if MATH_UNITS.get(stem) != (self.data, self.bindings):
                raise ValueError("Unexpected local math public")
            target = MATH_EXPORTS[stem][b.symbol]
            if isinstance(defines, dict):
                if b.define in defines:
                    raise ValueError("Cannot override a local math public")
                defines = dict(defines, LOCAL_PUBLIC=target)
            else:
                defines = [*defines, f"-DLOCAL_PUBLIC={target}"]
        return super().bind(defines)


def math_records(stem):
    code, bindings = MATH_UNITS[stem]
    records = errno_invalid_record_shape() if stem in MATH_SOFTWARE else binary64_split_record_shape()
    records[6] = (0x99, b"\x29" + len(code).to_bytes(4, "little") + b"\x06\x02\x01")
    body = small_model_body(code, bindings, MATH_CUTS.get(stem, ()), MATH_EXPORTS[stem])
    if stem in MATH_SOFTWARE:
        if stem == "format_floating_argument":
            body.append((0x8c, b"\x09_fltused_\0"))
        records[17:21] = body
        if stem == "math_errno":
            records[14:17] = [(0x9a, bytes.fromhex("05ff02ff03ff04"))]
        return records
    records[17:19] = body
    if stem != "runtime_math_error_callback":
        records[-4] = (0x8c, b"\x09_fltused_\0" + records[-4][1])
    return records


def extract_math_module(blob, symbol, bindings):
    if symbol not in MATH_PUBLICS:
        raise ValueError("Unexpected math public")
    stem = MATH_PUBLICS[symbol]
    code, expected = MATH_UNITS[stem]
    if bindings != expected:
        raise ValueError("Unexpected math operands")
    check_legacy_flat_records(blob, math_records(stem))
    return MathFragment(code, bindings)


def dos_service_records(symbol):
    if symbol not in DOS_PUBLICS:
        raise ValueError("Unexpected DOS service public")
    stem = DOS_PUBLICS[symbol]
    code, bindings, _ = DOS_SERVICES[stem]
    if stem in OPTION_LOOKUPS:
        return framed_external_records(symbol, code, bindings, None, (b"C:\\LEAF.C",), ())

    records = errno_invalid_record_shape()
    records[6] = (0x99, b"\x29" + len(code).to_bytes(4, "little") + b"\x06\x02\x01")
    records[17:21] = small_model_body(code, bindings, DOS_RECORD_CUTS.get(stem, ()), {symbol: 0})
    if stem in ("set_handle_flags", "delay_milliseconds_thunk"):
        records[14:17] = [(0x9a, bytes.fromhex("05ff02ff03ff04"))]
    return records


def extract_dos_service(blob, symbol, bindings):
    if symbol not in DOS_PUBLICS:
        raise ValueError("Unexpected DOS service public")
    code, expected, _ = DOS_SERVICES[DOS_PUBLICS[symbol]]
    if bindings != expected:
        raise ValueError("DOS service declaration differs")
    check_legacy_flat_records(blob, dos_service_records(symbol))
    if not bindings:
        return code
    if isinstance(bindings[0], Mixed32Binding):
        return Mixed32Fragment(code, bindings)
    cls = Abs32Fragment if isinstance(bindings[0], Abs32Binding) else Rel32Fragment
    return cls(code, bindings)


# The 8087 unit starts with private save/restore callbacks. Their two
# addresses bind to _TEXT plus the original addends, not an external.
def heap_operands(*groups):
    """An absent field addend denotes a direct call, including the local break entry."""
    result = []
    for name, define, owner, field, offsets in groups:
        kind = "rel32" if field is None else "abs32"
        symbol = f"lot7p_{name}_" if field is None else f"_lot7p_{name}"
        for offset in offsets:
            result.append(Mixed32Binding(kind, offset, symbol, define, f"src/game/{owner}.asm", field or 0))
    return tuple(sorted(result, key=lambda b: b.offset))


SUPPORT_CUTS = {"runtime_platform_3774b": (172,),
                "scan_conversion_helpers": (171, 343, 517, 688, 863, 1034, 1205, 1377, 1548, 1720),
                "scan_formatted_input": (171, 344, 516),
                "find_substring": (173,), "runtime_break": (171,), "heap_retry_allocation": (177, 351),
                "shared_library_2ddae": (172, 344),
                "shared_library_2e250": (171, 343, 515, 687, 860)}
SUPPORT_EXPORTS = {
    "open_handle": {"lot7p_open_handle_": 0},
    "runtime_platform_3774b": {"lot7p_copy_environment_": 0},
    "main_wrapper": {"lot7p_main_wrapper_": 0},
    "terminate_process_chain": {"lot7p_exit_": 0, "lot7p_exit_after_hooks_": 16},
    "scan_conversion_helpers": {
        "lot7p_scan_characters_": 0, "lot7p_scan_word_": 109, "lot7p_scan_position_": 324,
        "lot7p_scan_make_set_": 386, "lot7p_scan_set_": 467, "lot7p_scan_number_": 661,
        "lot7p_scan_integer_": 1353,
    },
    "scan_formatted_input": {"lot7p_scan_formatted_input_": 0},
    "find_substring": {"lot7p_find_substring_": 0},
    "shared_library_2e250": {"lot7p_format_value_": 0},
    "shared_library_2e249": {"lot7p_dispatch_floating_output_": 0},
    "fatal_memory_error": {"lot7p_no_floating_point_": 0},
    "shared_library_2ddae": {"lot7p_format_output_": 0},
    "runtime_break": {"lot7p_allocate_runtime_region_": 0, "lot7p_adjust_program_break_": 150},
    "heap_retry_allocation": {"lot7p_grow_heap_": 0},
    "allocate_dpmi_region": {"lot7p_allocate_dpmi_region_": 0},
    "allocate_memory": {"lot7p_allocate_memory_": 0},
    "release_memory": {"lot7p_release_memory_": 0},
    "heap_expand": {"lot7p_need_memory_": 0},
    "runtime_strings": {"lot7p_strupr_": 0, "lot7p_strncmp_": 31},
    "string_copy": {"lot7p_string_copy_": 0},
    "string_tail": {"lot7p_strchr_": 0, "lot7p_strlen_": 23, "lot7p_strcat_": 48},
    "copy_bytes": {"lot7p_copy_bytes_": 0},
    "dos_interrupt": {"lot7p_dos_interrupt_": 0},
    "dos_interrupt_segments": {"lot7p_dos_interrupt_segments_": 0},
    "check_8087": {"__init_8087_": 9, "_fpreset_": 50, "__chk8087_": 60},
}
SUPPORT_PUBLICS = {next(iter(exports)): stem for stem, exports in SUPPORT_EXPORTS.items()}
SCAN_CONVERSION_OPERANDS = tuple(sorted((
    *(Mixed32Binding("abs32", site, "_lot7p_character_class", "CHARACTER_CLASS_TABLE",
                     "src/game/shared_data.asm")
      for site in (195, 275, 703, 782, 816, 881, 929, 952, 1132, 1175, 1395)),
    *(Mixed32Binding("abs32", site, "_lot7p_scan_masks", "STATE_15A4", "src/game/shared_data.asm")
      for site in (439, 593)),
    Mixed32Binding("abs32", 1235, "_lot7p_float_input_callback", "STATE_32C0",
                   "src/game/runtime_voice_music_fpu_data.asm"),
    *(Mixed32Binding("rel32", site, "lot7p_scan_read_limited_", "SCAN_READ_LIMITED",
                     "src/game/scan_read_limited.asm")
      for site in (257, 757, 859, 902, 967, 1079, 1111, 1156, 1463, 1495, 1530, 1587, 1622, 1662, 1683)),
    *(Mixed32Binding("rel32", site, "lot7p_scan_decode_hex_digit_", "SCAN_HEX",
                     "src/game/scan_decode_hex_digit.asm")
      for site in (1639, 1697)),
    Mixed32Binding("rel32", 507, "lot7p_scan_make_set_", "SCAN_MAKE_SET",
                   "src/game/scan_conversion_helpers.asm"),
    Mixed32Binding("rel32", 1338, "__FDFS", "FUNCTION_3782C", "src/game/double_to_float_bits.asm"),
), key=lambda binding: binding.offset))
SUPPORT_UNITS = {
    "open_handle": (
        bytes.fromhex("5589e58d451083c0048b40fc506a00ff750cff7508e80000000083c4105dc3"),
        (Rel32Binding(22, "lot7p_open_shared_handle_", "OPEN_SHARED_HANDLE", "src/game/open_shared_handle.asm"),)),
    "runtime_platform_3774b": (
        bytes.fromhex("5351525657060fa0833d00000000000f85c20000008e250400000031db8ce08b3d000000008ec089f826"
                      "80380074128d500126803800740489d0ebf389d043ebe829f8e80000000089c189c285c00f8483000000"
                      "89d8c1e00283c00401d8e80000000085c07469a30000000031f68ce031c98ec089f88b1d000000008914"
                      "19268a1840881a4284db75f583c104462680380075e289f08b1500000000c1e002c70410000000008b15"
                      "0000000083c00401c289f189d730c0891500000000061e075788c4d1e9f266ab11c9f2aa5f07eb0789c8"
                      "e8000000000fa1075f5e5a595bc3"),
        (Mixed32Binding("abs32", 10, "_lot7p_environment_vector", "STATE_32C4",
                        "src/game/runtime_voice_music_fpu_data.asm"),
         Mixed32Binding("abs32", 23, "_lot7p_environment_source", "STATE_2768", "src/game/sound_driver_data.asm", 4),
         Mixed32Binding("abs32", 33, "_lot7p_environment_source", "STATE_2764", "src/game/sound_driver_data.asm"),
         Mixed32Binding("rel32", 68, "lot7p_allocate_memory_", "FUNCTION_23658", "src/game/allocate_memory.asm"),
         Mixed32Binding("rel32", 95, "lot7p_allocate_memory_", "FUNCTION_23658", "src/game/allocate_memory.asm"),
         *(Mixed32Binding("abs32", site, "_lot7p_environment_vector", "STATE_32C4",
                          "src/game/runtime_voice_music_fpu_data.asm") for site in (104, 120, 152, 168)),
         Mixed32Binding("abs32", 185, "_lot7p_environment_mask", "STATE_32C8",
                        "src/game/runtime_voice_music_fpu_data.asm"),
         Mixed32Binding("rel32", 211, "lot7p_release_memory_", "FUNCTION_23A08", "src/game/release_memory.asm"))),
    "main_wrapper": (
        bytes.fromhex("525589e58b150000000083c20380e2fce80000000039c2730889d029c489e0eb0231c08b150000000001"
                      "d0a300000000e8000000008b1500000000a100000000e800000000e900000000"),
        (Mixed32Binding("abs32", 6, "_lot7p_scratch_size", "SCRATCH_SIZE", "src/game/sound_driver_data.asm"),
         Mixed32Binding("rel32", 17, "lot7p_available_stack_bytes_", "STACK_AVAILABLE",
                        "src/game/available_stack_bytes.asm"),
         Mixed32Binding("abs32", 37, "_lot7p_scratch_size", "SCRATCH_SIZE", "src/game/sound_driver_data.asm"),
         Mixed32Binding("abs32", 44, "_lot7p_scratch_end", "SCRATCH_END", "src/game/sound_driver_data.asm"),
         Mixed32Binding("rel32", 49, "lot7p_initialize_heap_growth_", "INITIALIZE_HEAP_GROWTH",
                        "src/game/initialize_heap_growth.asm"),
         Mixed32Binding("abs32", 55, "_lot7p_game_argument_vector", "GAME_ARGUMENT_VECTOR", "src/game/main_wrapper.asm"),
         Mixed32Binding("abs32", 60, "_lot7p_game_argument_count", "GAME_ARGUMENT_COUNT", "src/game/main_wrapper.asm"),
         Mixed32Binding("rel32", 65, "lot7p_game_main_", "GAME_MAIN", "src/game/main_resources.asm"),
         Mixed32Binding("rel32", 70, "lot7p_exit_", "RUNTIME_EXIT", "src/game/terminate_process_chain.asm"))),
    "terminate_process_chain": (
        bytes.fromhex("89c2ff1500000000ff150000000089d089c2ff1500000000ff150000000089d0e800000000"),
        (Mixed32Binding("abs32", 4, "_lot7p_exit_hook", "EXIT_CALLBACK_1", "src/game/runtime_initialized_state.asm"),
         Mixed32Binding("abs32", 10, "_lot7p_break_exit", "EXIT_CALLBACK_2", "src/game/runtime_initialized_state.asm"),
         Mixed32Binding("abs32", 20, "_lot7p_break_exit", "EXIT_CALLBACK_2", "src/game/runtime_initialized_state.asm"),
         Mixed32Binding("abs32", 26, "_lot7p_fpu_exit", "EXIT_CALLBACK_3", "src/game/runtime_initialized_state.asm"),
         Mixed32Binding("rel32", 33, "lot7p_terminate_process_", "TERMINATE_PROCESS", "src/game/runtime_entry.asm"))),
    "scan_conversion_helpers": (
        bytes.fromhex("5351560689c3f64010017420f6401004740a8302088b02c448f8eb10f64010088302048b028cda8ec28b"
                      "48fc8b530c31f683faff7505ba0100000085d27e2789d8ff13f6431002751d4a46f643100174eaf64310"
                      "2074096626890183c102ebdb26880141ebd589f0075e595bc353515657065589e583ec0489c3f6401020"
                      "7406c645fc02eb08f6401010c645fc01f64310017420f6431004740a8302088b12c44af8eb10f6431008"
                      "8302048cd98b128ec18b4afc31f689d8ff1389c2fec00fb6f8f6870000000002740346ebe9f643100274"
                      "0431f6eb4a8b7b0cff4b0c85ff743946f64310017416807dfc017505268811eb046626891131d28a55fc"
                      "01d189d8e80000000089c283f8ff7415fec00fb6f8f687000000000274c789d089daff5304f643100174"
                      "12807dfc01750626c60100eb066626c701000089f089ec5d075f5e595bc35106f64010017433f6401004"
                      "740a8302088b12c452f8eb10f64010088302048cd98b128ec18b52fcf640101074066626891aeb07f640"
                      "102026891a0759c35351565789c389d6b92000000089d730c0061e075788c4d1e9f266ab11c9f2aa5f07"
                      "31c08a034385c0741f89c283e007c1fa038a800000000008041631c08a0385c074064383f85d75e189d8"
                      "5f5e595bc3515657065589e583ec2c89c189d78b0380385e0f94c00fb6c08945f885c07402ff038d55d4"
                      "8b03e8000000008903f64110017420f6411004740a8307088b07c470f8eb10f64110088307048cda8b07"
                      "8ec28b70fc8b410cc745f4000000008945fc837dfc00764689c8ff1189c2f6411002753a89c383e207c1"
                      "fb030fb692000000000fb65c1dd485d30f94c20fb6d23b55f8740789caff5104eb12ff4dfcff45f4f641"
                      "100174ba26880646ebb4f6411001740426c606008b45f489ec5d075f5e59c353515657065589e583ec70"
                      "89c18955e831c08d75908945f88945f489c8ff1189c289c3fec00fb6c0f68000000000027405ff45f4eb"
                      "e5f64110020f85d00100008b410cff490c85c00f84bb01000083fa2b740583fa2d7518ff45f489c8881e"
                      "e8000000004689c383f8ff0f84a001000088d8fec00fb6c0f6800000000020750983fb2e0f8580010000"
                      "88d8fec0c745f0000000000fb6c031fff68000000000207441bf01000000881e46f64110107410666b45"
                      "f20a6601d86683e830668945f289c8ff45f8e80000000089c383f8ff0f843b010000fec00fb6c0f68000"
                      "0000002075c483fb2e0f859600000089c8881ee8000000004689c383f8ff0f840f01000085ff7512fec0"
                      "0fb6c0f68000000000200f84f2000000ff45f888d8fec00fb6c0f68000000000207414ff45f889c8881e"
                      "e8000000004689c383f8ff75dcf64110107435c745fc000000008975ecff4dec8b45ec80382e74188a00"
                      "2c30bf0a0000008845fe31d28b45fcf7f78945fcebdd668b45fc668945f083fbff0f848e000000f64110"
                      "100f857d00000083fb65740983fb450f856f000000ff45f889c8881ee8000000004689c289c383f8ff74"
                      "6083f82b740583f82d7514ff45f889c8881ee8000000004689c383f8ff744288d8fec00fb6c0f6800000"
                      "0000207509c745f800000000eb22ff45f889c8881ee8000000004689c383f8ff7415fec00fb6c0f68000"
                      "0000002075de89d889caff5104837df8007e2e8b45f40145f8f6411001742ac60600f6411010740b807d"
                      "902d751bf75df0eb168d45908d55e0ff1500000000eb0831c08945e08945e4f6411001745af641100474"
                      "0d8b45e88300088b00c458f8eb13f64110088b45e88300048cda8b008ec28b58fcf641101074058b45f0"
                      "eb26f64110207506f6411040740f8b45e02689038b45e426894304eb0e8b45e08b55e4e8000000002689"
                      "038b45f8e9f2fbffff5657065589e583ec1489c68955ec894df031c031ff8945fc8945f889f0ff1689c1"
                      "89c2fec00fb6c0f68000000000027405ff45f8ebe5f64610020f85340100008b460cff4e0c85c00f841f"
                      "010000c745f42b000000837df000742283f92b740583f92d7518ff45f889f08955f4e80000000089c283"
                      "f8ff0f84f700000085db755783fa30754b89f0bf01000000e80000000089c389c283f8ff0f84d5000000"
                      "83f878740583f8587521ff45f889f031ffe800000000ff45f889c283f8ff0f84b1000000bb10000000eb"
                      "51bb08000000eb4abb0a000000eb4383fb10753e83fa30753989f0bf01000000e80000000089c189c283"
                      "f8ff0f847900000083f878740583f8587516ff45f889f031ffe800000000ff45f889c283f8ff745989d0"
                      "e80000000039d87d158b55fc0fafd34701c289f08955fce800000000ebd983fa3a752df6461080742789"
                      "f047e80000000089c189c283f8ff741de80000000039d87d0d8b55fc0fafd301c28955fcebd989d089f2"
                      "ff5604837df42d7503f75dfc85ff7e03037df8f64610017440f6461004740d8b45ec8300088b00c440f8"
                      "eb13f64610088b45ec8300048cda8b008ec28b40fcf6461010740a668b55fc66268910eb0af64610208b"
                      "55fc26891089f889ec5d075f5ec3"),
        SCAN_CONVERSION_OPERANDS),
    "scan_formatted_input": (
        bytes.fromhex("5156575589e583ec0c89c68955f489df31c0806610fd8945f88945fc8b5df4ff45f40fb61b85db0f84cd"
                      "01000088d8fec00fb6c0f6800000000002740f89f0e8000000000145fce97b01000083fb25742489f0ff"
                      "1639d87414f64610020f859701000089f2ff5604e98d010000ff45fce9520100008b45f489f231dbe800"
                      "0000008945f48a1889c285db74068d50018955f483fb65725583fb670f86ce00000083fb70722d0f86bc"
                      "00000083fb7572140f86a400000083fb780f84a8000000e90301000083fb730f84ac000000e9f5000000"
                      "83fb6e720b0f86d0000000e97100000083fb69745fe9db00000083fb5872210f867000000083fb637208"
                      "0f8690000000eb2d83fb5b0f8477000000e9b500000083fb45720c765583fb477450e9a400000083fb25"
                      "0f848f000000e996000000bb0a000000b90100000089f089fae800000000eb55b90100000089f089fa31"
                      "dbebecbb08000000ebdcbb0a00000089f089fa31c9ebd8bb10000000ebc889f089fae800000000eb2289"
                      "f089fae800000000eb178d5df489f089fae800000000eb0989f089fae80000000085c07e5b0145fcf646"
                      "1001741fff45f8eb1a8b5dfc89f089fae800000000eb0c89f0ff1639d80f8592fefffff64610020f844b"
                      "feffff8b45f48038257521ff45f489f28b45f4e8000000008945f480386e750c8b5dfc89f089fae80000"
                      "0000837df800750df64610027407b8ffffffffeb038b45f889ec5d5f5e59c3"),
        (Mixed32Binding("abs32", 54, "_lot7p_character_class", "CHARACTER_CLASS_TABLE",
                        "src/game/shared_data.asm"),
         Mixed32Binding("rel32", 64, "lot7p_scan_skip_whitespace_", "SCAN_SKIP",
                        "src/game/scan_skip_whitespace.asm"),
         Mixed32Binding("rel32", 125, "lot7p_scan_parse_specifier_", "SCAN_PARSE",
                        "src/game/scan_parse_specifier.asm"),
         Mixed32Binding("rel32", 320, "lot7p_scan_integer_", "SCAN_INTEGER",
                        "src/game/scan_conversion_helpers.asm"),
         Mixed32Binding("rel32", 371, "lot7p_scan_number_", "SCAN_NUMBER",
                        "src/game/scan_conversion_helpers.asm"),
         Mixed32Binding("rel32", 382, "lot7p_scan_word_", "SCAN_WORD",
                        "src/game/scan_conversion_helpers.asm"),
         Mixed32Binding("rel32", 396, "lot7p_scan_set_", "SCAN_SET",
                        "src/game/scan_conversion_helpers.asm"),
         Mixed32Binding("rel32", 407, "lot7p_scan_characters_", "SCAN_CHARACTERS",
                        "src/game/scan_conversion_helpers.asm"),
         Mixed32Binding("rel32", 437, "lot7p_scan_position_", "SCAN_POSITION",
                        "src/game/scan_conversion_helpers.asm"),
         Mixed32Binding("rel32", 482, "lot7p_scan_parse_specifier_", "SCAN_PARSE",
                        "src/game/scan_parse_specifier.asm"),
         Mixed32Binding("rel32", 502, "lot7p_scan_position_", "SCAN_POSITION",
                        "src/game/scan_conversion_helpers.asm"))),
    "find_substring": (
        bytes.fromhex("535156575589e583ec0889c689d3803a000f84a5000000807a010075218a1266ad38d0741084c0740838"
                      "d4740984e475ee31f666a94e4e89f0e97e000000b9ffffffff89c730c006e30b8cda8ec2f2ae75034f66"
                      "a989cf07897dfc89df068cd88ec029c94931c0f2aef7d14907894df88b4dfc29f13b4df87c4089f78a03"
                      "06e30b8cda8ec2f2ae75034f66a989cf0789fa85ff74258b4df889fe89df068cd88ec031c0f3a6740519"
                      "c083d8ff0785c0750489d0eb078d7201ebb631c089ec5d5f5e595bc3"), ()),
    "shared_library_2e250": (
        bytes.fromhex("515657065589e583ec1089c689d98cd88ec0c7430c00000000c745fc010000008a431589f73c69721276"
                      "4c3c75720876163c787412eb4a3c6febf83c58724276063c647432eb3af6411420740a8302048b028b40"
                      "fceb19f6411410740b8302048b020fb740fceb088302048b028b40fc8945f4806114f9837908ff7404c6"
                      "4116208a4115c745f80a0000003c6572590f86c20000003c6f72380f86cc0000003c7372210f86430100"
                      "003c750f828f0200000f86c90100003c780f84a0010000e97c0200003c700f84d7010000e96f0200003c"
                      "67725a0f867c0000003c690f84c5000000e9580200003c5072300f86b10100003c5872190f8663010000"
                      "3c630f823c0200000f8616020000e9990000003c530f84d5000000e9240200003c46720b760d3c477431"
                      "e9150200003c45ebf5f641141074228302048b0289cb8b50fc89f0e800000000bbffffffff8cd88cda8e"
                      "c089f089f7eb4589f089cbe800000000bbffffffff8ec289c7eb31bb08000000f64114017404c6063046"
                      "8b45f489f2e800000000837908007509803e30750426c60700bbffffffff8cc289f8e80000000089c2e9"
                      "b8010000f641142074148302048b5df88b0289f28b40fce800000000ebc2f641141074108302048b5df8"
                      "8b0289f20fbf40fcebe38302048b5df88b0289f28b40fce800000000eb98f6411480740a8302088b12c4"
                      "7af8eb10f64114408302048b028cda8ec28b78fc806114f9c745fc0000000080791553751ff641142074"
                      "0e31d266268b1783c702e92f01000031d2268a1747e924010000f641142074118cc289f88b5908e80000"
                      "0000e94effffff8cc289f88b5908e93dfffffff64114017414837df400740ec64117308a4115884118c6"
                      "411900c745f8100000008b45f48b5df889f2e800000000807915580f85edfeffff89f0e800000000e9e1"
                      "feffff837904007516f64114807409c741040d000000eb07c7410408000000806114f98302048b028b40"
                      "fc8945f0f6411480742a8302048b02bb040000008b40fc89f225ffff0000e8000000008b45f0bb080000"
                      "008d5605c646043aeb07bb0800000089f2e800000000807915500f857ffeffff89f0e800000000e973fe"
                      "ffff8302048b028a40fc880631c0884601ba01000000c74108010000008945fceb1c31d28951048a4115"
                      "88068856018955fcc7410801000000ba01000000806114f9837dfc00743a26803f2d75084ac641172d47"
                      "eb16f64114027406c6411720eb0af64114047408c641172bc64118003b51087e05895108eb088b710829"
                      "d689710c8079162a7508c6411700806114f9837908ff74053b51087d09807915637403895108bbffffff"
                      "ff8d41178cdae80000000003410803410c8cc229410489f889ec5d075f5e59c3"),
        (Rel32Binding(322, "lot7p_format_fixed_point_", "FUNCTION_2E17C",
                      "src/game/shared_library_2e17c.asm"),
         Rel32Binding(348, "lot7p_dispatch_floating_output_", "FUNCTION_2E249",
                      "src/game/shared_library_2e249.asm"),
         Rel32Binding(384, "lot7p_signed_long_to_string_", "FUNCTION_34A12",
                      "src/game/signed_integer_to_string_late.asm"),
         Rel32Binding(413, "lot7p_far_string_length_", "FUNCTION_2E0D3",
                      "src/game/shared_library_2e0d3.asm"),
         Rel32Binding(444, "lot7p_signed_long_to_string_", "FUNCTION_34A12",
                      "src/game/signed_integer_to_string_late.asm"),
         Rel32Binding(486, "lot7p_signed_integer_to_string_", "FUNCTION_2519D",
                      "src/game/signed_integer_to_ascii.asm"),
         Rel32Binding(586, "lot7p_wide_string_length_", "FUNCTION_2E0F5",
                      "src/game/shared_library_2e0f5.asm"),
         Rel32Binding(649, "lot7p_unsigned_long_to_string_", "FUNCTION_349C3",
                      "src/game/unsigned_integer_to_string_late.asm"),
         Rel32Binding(666, "lot7p_format_uppercase_", "FUNCTION_2E636",
                      "src/game/shared_library_2e636.asm"),
         Rel32Binding(745, "lot7p_format_hex_field_", "FUNCTION_2E116",
                      "src/game/shared_library_2e116.asm"),
         Rel32Binding(774, "lot7p_format_hex_field_", "FUNCTION_2E116",
                      "src/game/shared_library_2e116.asm"),
         Rel32Binding(791, "lot7p_format_uppercase_", "FUNCTION_2E636",
                      "src/game/shared_library_2e636.asm"),
         Rel32Binding(973, "lot7p_far_string_length_", "FUNCTION_2E0D3",
                      "src/game/shared_library_2e0d3.asm"))),
    "shared_library_2e249": (
        bytes.fromhex("ff1500000000c3"),
        (Mixed32Binding("abs32", 2, "_lot7p_float_output_callback", "FLOAT_OUTPUT_CALLBACK",
                        "src/game/runtime_voice_music_fpu_data.asm"),)),
    "fatal_memory_error": (
        bytes.fromhex("52b800000000ba01000000e900000000"),
        (Mixed32Binding("abs32", 2, "_lot7p_no_floating_support", "MEMORY_ERROR_MESSAGE",
                        "src/game/shared_data.asm"),
         Mixed32Binding("rel32", 12, "lot7p_runtime_fatal_", "FUNCTION_25817",
                        "src/game/runtime_entry.asm"))),
    "shared_library_2ddae": (
        bytes.fromhex("5657065589e583ec4c89de8945dc31c089d78845f08945eceb4f8d5ddc89f2e80000000089c78a004788"
                      "45f184c00f84a70100003c6e0f858a000000f645f0207445f645f08074108306088b06c450f88b45ec26"
                      "8902eb11f645f0408306048b068b50fc8b45ec8902803f000f84690100008d4701803f2574a031d28a17"
                      "89c78d45dcffd1ebe2f645f010742df645f08074128306088b06c450f8668b45ec66268902ebc4f645f0"
                      "408306048b068b50fc668b45ec668902ebaff645f0807588f645f040eb968d45b48d5ddc89f2e8000000"
                      "008ec289c3f645f008751b807df2207515ff4de0837de0007c0c31d28d45dc8a55f2ffd1ebeb8d45f389"
                      "45fc8b45fc80380074178b55fc31c08a028945f88d45dc8b55f8ff45fcffd1ebe18b45e8ff4de885c074"
                      "0c8d45dcba30000000ffd1ebeaf645f008751b807df2207415ff4de0837de0007c0c31d28d45dc8a55f2"
                      "ffd1ebeb807df1737406807df1537536f645f02074198b45e4ff4de485c0743d31d28d45dc268a13ffd1"
                      "83c302ebe78b45e4ff4de485c0742431d28d45dc268a13ffd143ebe98b45e4ff4de485c0740d31d28d45"
                      "dc268a13ffd143ebe9f645f0080f84b2feffff837de0000f8ea8feffff8b45e0ff4de085c00f849afeff"
                      "ff8d45dcba20000000ffd1ebe68b45ec89ec5d075f5ec3"),
        (Rel32Binding(32, "lot7p_format_parse_specifier_", "FUNCTION_2DF93",
                      "src/game/shared_library_2df93.asm"),
         Rel32Binding(207, "lot7p_format_value_", "FUNCTION_2E250",
                      "src/game/shared_library_2e250.asm"))),
    "runtime_break": (
        bytes.fromhex("5351525657803d0000000001740d803d00000000090f856a00000085c07e5405ff0f0000662500f0803d"
                      "0000000001752289c2c1fa106689c16689d3b405b001cd3119c0f7d075096689d8c1e0106689c8eb0f89"
                      "c3b800480080cd2119dbf7d321d885c0752ae800000000c70005000000eb0be800000000c70009000000"
                      "b8ffffffffeb0b030500000000e8000000005f5e5a595bc35351525657065589e583ec04503b05000000"
                      "007259803d0000000000756283c00fc1e8048945fc85c07507c745fcffffff0f8cd80fb7d8b4edcd21c1"
                      "e01f81e7ffff00000bf885ff7d118b5dfc8ec7b44acd21d1d0d1c885c07c138cd88b5dfc8ec0b44acd21"
                      "d1d0d1c885c07d28e800000000c70005000000b8ffffffffeb248d98ff0f0000c1eb0c85db7505bbffff"
                      "0f008cd8ebca8b5df8a100000000891d00000000c907e94fffffff"),
        heap_operands(
            ("dos_extender_kind", "DOS_EXTENDER_KIND", "sound_driver_data", 0, (7, 16, 42, 173)),
            ("program_break", "PROGRAM_BREAK", "sound_driver_data", 0, (135, 304, 310)),
            ("stack_top", "MIN_PROGRAM_BREAK", "sound_driver_data", 0, (165,)),
            ("errno_address", "ERRNO_ADDRESS", "errno_address", None, (103, 116, 261)),
            ("adjust_program_break", "ADJUST_PROGRAM_BREAK", "runtime_break", None, (140,)))),
    "allocate_dpmi_region": (
        bytes.fromhex("535152565789c2c1e8106689d16689c3b405b001cd3119c0f7d075096689d8c1e0106689c885c00f856d"
                      "00000066f70502000000f0ff740ac70500000000ffff0f0081fa00000100774e8b1d00000000c1eb0480"
                      "cb01b448cd21d1d0d1c889c185c07c3489d3c1eb04b448cd21d1d0d1c889c389c289c8068ec0b449cd21"
                      "d1d0d1c80785db7c11b400b006cd316689c8c1e010668bc2eb0231c05f5e5a595bc3"),
        heap_operands(
            ("dos_limit", "DOS_ALLOC_LIMIT_HIGH", "engine_data", 2, (48,)),
            ("dos_limit", "DOS_ALLOC_LIMIT", "engine_data", 0, (58, 76)))),
    "heap_retry_allocation": (
        bytes.fromhex("5351525689c2833d00000000fe750731c0e9d00100008d500380e2fc85d274ef803d0000000001740980"
                      "3d0000000009750583c208eb07e80000000029c28d422039d072ca89c23b050000000073098b15000000"
                      "0080e2fe803d00000000017409803d0000000009754981c2ff0f000080e6f030d2803d00000000017509"
                      "89d0e800000000eb0f89d3b800480080cd2119dbf7d321d885c00f84480100008d4808c7000000000083"
                      "ea08c7400401000000eb380315000000003b15000000007305bafeffffff89d0e80000000083f8ff0f84"
                      "39ffffff89c183f8f80f872effffff39c20f8626ffffff29c28d42f839d00f8719ffffff89c3833d0000"
                      "00000074238b150000000089d603328d51f839f275128b0d000000008d580831f60119e99400000083fb"
                      "180f82e2feffff891989caa100000000eb0739d072078b400885c075f585c0752d894208a10000000089"
                      "420485c0740e8950088b350000000083c60ceb0889150000000031f6891500000000eb288b480485c974"
                      "088d710c895108eb0889150000000031f6894a0489500489420803008d4a0c89480483c20c83eb0c3b15"
                      "08000000770e3b1d0c0000007606891d0c0000008d041ac700ffffffff80cb01897004891a8d4204c705"
                      "10000000ffffffffff0514000000e800000000b8010000005e5a595bc3"),
        heap_operands(
            ("program_break", "PROGRAM_BREAK", "sound_driver_data", 0, (8, 181, 187)),
            ("dos_extender_kind", "DOS_EXTENDER_KIND", "sound_driver_data", 0, (34, 43, 90, 99, 119)),
            ("heap_grow_size", "HEAP_GROW_SIZE", "runtime_file_and_opl_data", 0, (73, 81)),
            ("heap_block_head", "HEAP_BLOCK_HEAD", "engine_data", 0, (250, 259, 276, 306, 358, 389)),
            ("heap_tail", "HEAP_BLOCK_TAIL", "engine_data", 0, (331, 347, 366)),
            ("heap", "HEAP_STATE_10", "runtime_initialized_state", 8, (420,)),
            ("heap", "HEAP_STATE_14", "runtime_initialized_state", 12, (428, 436)),
            ("heap", "HEAP_STATE_18", "runtime_initialized_state", 16, (462,)),
            ("heap", "HEAP_REGION_COUNT", "runtime_initialized_state", 20, (472,)),
            ("heap_tail_size", "HEAP_TAIL_SIZE", "heap_tail_size", None, (56,)),
            ("allocate_dpmi_region", "ALLOCATE_DPMI_REGION", "allocate_dpmi_region", None, (129,)),
            ("adjust_program_break", "ADJUST_PROGRAM_BREAK", "runtime_break", None, (201,)),
            ("release_memory", "RELEASE_MEMORY", "release_memory", None, (477,)))),
    "allocate_memory": (
        bytes.fromhex("535152060fa00fa85589e583ec0489c185c0744dc645fc00b8000000008cdabb000000000fb7d289c8e8"
                      "0000000089c385c07524807dfc00750b89c8e80000000085c0750d89c8e80000000085c07408ebc2c645"
                      "fc01ebc0c605000000000089d8c90fa90fa1075a595bc3"),
        (Mixed32Binding("abs32", 25, "_lot7p_heap_anchor", "HEAP_SELECTOR_RECORD", "src/game/engine_data.asm"),
         Mixed32Binding("abs32", 32, "_lot7p_heap", "HEAP_STATE", "src/game/engine_data.asm"),
         Mixed32Binding("rel32", 42, "__MemAllocator", "HEAP_ALLOCATE", "src/game/heap_allocate.asm"),
         Mixed32Binding("rel32", 61, "lot7p_grow_heap_", "HEAP_RETRY_ALLOCATION", "src/game/heap_retry_allocation.asm"),
         Mixed32Binding("rel32", 72, "lot7p_need_memory_", "HEAP_EXPAND", "src/game/heap_expand.asm"),
         Mixed32Binding("abs32", 90, "_lot7p_heap_clean", "HEAP_ACTIVITY", "src/game/runtime_entry.asm"))),
    "release_memory": (
        bytes.fromhex("535289c3b8000000008cda0fb7d289d8bb00000000e800000000c60500000000005a5bc3"),
        (Mixed32Binding("abs32", 5, "_lot7p_heap_anchor", "HEAP_SELECTOR_RECORD", "src/game/engine_data.asm"),
         Mixed32Binding("abs32", 17, "_lot7p_heap", "HEAP_STATE", "src/game/engine_data.asm"),
         Mixed32Binding("rel32", 22, "__MemFree", "HEAP_RELEASE", "src/game/heap_release.asm"),
         Mixed32Binding("abs32", 28, "_lot7p_heap_clean", "HEAP_ACTIVITY", "src/game/runtime_entry.asm"))),
    "heap_expand": (bytes.fromhex("31c0c3"), ()),
    "runtime_strings": (bytes.fromhex("535289c38a1084d2741080ea6180fa19770580c241881040ebea89d85a5bc35185db750431c0eb1a8a08"
                      "3a0a740a0fb6000fb61229d0eb0a80380074e74b4240ebde59c3"), ()),
    "string_copy": (bytes.fromhex("51508a0a880880f90074138a4a0183c202884801050200000080f90075e45859c3"), ()),
    "string_tail": (bytes.fromhex("5389d331d28a1039da740a89c240803a0075f031c05bc3515789c7068cd88ec029c94931c0f2aef7d149"
                      "0789c85f59c351565789c789d6068cd88ec05729c94931c0f2ae4f66ad84c0741366ab84e4740e66ad84"
                      "c0740766ab84e475e8a8aa5f0789f85f5e59c3"), ()),
    "copy_bytes": (bytes.fromhex("51565789c789d689d9068cd88ec05789c8c1e902f2a58ac880e103f2a45f0789f85f5e59c3"), ()),
    "dos_interrupt": (
        bytes.fromhex("515589e583ec0c89c18d45f4e80000000089c88d4df4e800000000c959c3"),
        (Rel32Binding(13, "lot7p_save_segment_registers_", "SAVE_SEGMENT_REGISTERS",
                      "src/game/save_segment_registers.asm"),
         Rel32Binding(23, "lot7p_dos_interrupt_segments_", "DOS_INTERRUPT_SEGMENTS",
                      "src/game/dos_interrupt_segments.asm"))),
    "dos_interrupt_segments": (
        bytes.fromhex("56575589e55389cb89c689d78b55fce8000000008b45fc8b00c95f5ec3"),
        (Rel32Binding(16, "lot7p_execute_interrupt_", "EXECUTE_DOS_INTERRUPT",
                      "src/game/execute_dos_interrupt.asm"),)),
    "check_8087": (
        bytes.fromhex("9bdd309bc3dd209bc3803d00000000007414c7050000000000000000c70500000000050000000fb70500"
                      "000000e900000000803d000000000075cec352803d0000000000753330d28815000000002bc050dbe3d9"
                      "3c24588ac43c037507e80000000088c2803d0000000000750c8815000000008815000000005ac3"),
        (Mixed32Binding("abs32", 11, "__real87", "FPU_PRESENT", "src/game/runtime_file_and_opl_data.asm"),
         Mixed32Binding("abs32", 20, "___Save8087", "STATE_3774", "src/game/runtime_voice_music_fpu_data.asm"),
         Mixed32Binding("abs32", 24, "_TEXT", "CODE_36959", "src/game/check_8087.asm"),
         Mixed32Binding("abs32", 30, "___Rest8087", "STATE_3778", "src/game/runtime_voice_music_fpu_data.asm"),
         Mixed32Binding("abs32", 34, "_TEXT", "CODE_3695E", "src/game/check_8087.asm", 5),
         Mixed32Binding("abs32", 41, "__8087cw", "FPU_CONTROL_WORD", "src/game/runtime_voice_music_fpu_data.asm"),
         Mixed32Binding("rel32", 46, "__init_80x87", "FUNCTION_3AC7C", "src/game/probe_fpu_generation.asm"),
         Mixed32Binding("abs32", 52, "__real87", "FPU_PRESENT", "src/game/runtime_file_and_opl_data.asm"),
         Mixed32Binding("abs32", 63, "__8087", "FPU_KIND", "src/game/runtime_file_and_opl_data.asm"),
         Mixed32Binding("abs32", 74, "__real87", "FPU_PRESENT", "src/game/runtime_file_and_opl_data.asm"),
         Mixed32Binding("rel32", 94, "__init_8087_", "BIND_FPU_RUNTIME", "src/game/check_8087.asm"),
         Mixed32Binding("abs32", 102, "__no87", "STATE_2760", "src/game/sound_driver_data.asm"),
         Mixed32Binding("abs32", 111, "__8087", "FPU_KIND", "src/game/runtime_file_and_opl_data.asm"),
         Mixed32Binding("abs32", 117, "__real87", "FPU_PRESENT", "src/game/runtime_file_and_opl_data.asm"))),
}
SUPPORT_OPERANDS = {bindings for _, bindings in SUPPORT_UNITS.values() if bindings}


# The wide loop branches back to the narrow routine's POP ES / POP ESI /
# POP ECX / RET at +30. Both publics belong to a single compiler member.
LENGTH_PUBLICS = {"lot7p_far_string_length_": 0, "lot7p_wide_string_length_": 34}
LENGTH_CODE = bytes.fromhex("51560689d96689d689c231c08ec689d34226803b00740739c8740340ebee075e59c351560689d96689d6"
                      "89c231c08ec689d383c2026626833b0074e239c874de40ebeb")


def support_records(stem):
    if stem == "far_string_length":
        code, bindings, exports = LENGTH_CODE, (), LENGTH_PUBLICS
    else:
        code, bindings = SUPPORT_UNITS[stem]
        exports = SUPPORT_EXPORTS[stem]
    records = errno_invalid_record_shape()
    records[6] = (0x99, b"\x29" + len(code).to_bytes(4, "little") + b"\x06\x02\x01")
    records[17:21] = small_model_body(code, bindings, SUPPORT_CUTS.get(stem, ()), exports)
    if stem == "scan_conversion_helpers":
        # WCC emits an unreferenced floating-runtime marker after the last LEDATA.
        records.insert(-2, (0x8c, b"\x09_fltused_\0"))
    if stem == "fatal_memory_error":
        # The nonreturning diagnostic object omits the empty BSS segment.
        records[14:17] = [(0x9a, bytes.fromhex("05ff02ff03ff04"))]
    return records


def extract_support(blob, symbol, bindings):
    if symbol not in SUPPORT_PUBLICS:
        raise ValueError("Unexpected Watcom support public")
    stem = SUPPORT_PUBLICS[symbol]
    code, expected = SUPPORT_UNITS[stem]
    if bindings != expected:
        raise ValueError("Wrong Watcom support operands")
    check_legacy_flat_records(blob, support_records(stem))
    if not bindings:
        return code
    cls = Mixed32Fragment if isinstance(bindings[0], Mixed32Binding) else Rel32Fragment
    return cls(code, bindings)


def extract_leaf(blob, symbol):
    if symbol in ("lot7p_decode_fli_byte_runs_", "lot7p_decode_fli_delta_"):
        return extract_fli(blob, symbol, ())
    if symbol in ENGINE_FLAT_PUBLICS and not ENGINE_FLAT_UNITS[ENGINE_FLAT_PUBLICS[symbol]].bindings:
        return extract_engine_module(blob, symbol, ())
    if symbol in ENGINE_PUBLICS and not ENGINE_MODULES[ENGINE_PUBLICS[symbol]][1]:
        return extract_engine_module(blob, symbol, ())
    if symbol in LENGTH_PUBLICS:
        check_legacy_flat_records(blob, support_records("far_string_length"))
        return LENGTH_CODE[:34] if LENGTH_PUBLICS[symbol] == 0 else LENGTH_CODE[34:]
    if symbol in SUPPORT_PUBLICS:
        return extract_support(blob, symbol, ())
    if symbol in NUMERIC_PUBLICS:
        check_legacy_flat_records(blob, numeric_records(symbol))
        if symbol in FIELD_PUBLICS:
            check_decimal_returns(FIELD_CODE)
        return NUMERIC_PUBLICS[symbol]
    if symbol in DOS_PUBLICS:
        return extract_dos_service(blob, symbol, ())
    if symbol in PORT_READER_TEMPLATES:
        check_legacy_flat_records(blob,port_reader_record_shape(symbol))
        return PORT_READER_TEMPLATES[symbol]
    if symbol in CALLBACK_STORE_PUBLICS:
        check_legacy_flat_records(blob,callback_store_record_shape(symbol))
        return CALLBACK_STORE_TEMPLATE
    if symbol in FORMAT_PARSER_PUBLICS:
        check_legacy_flat_records(blob,format_parser_module_record_shape())
        return FORMAT_PARSER_MODULE_TEMPLATE[:250] if symbol==FORMAT_PARSER_PUBLICS[0] else FORMAT_PARSER_MODULE_TEMPLATE[250:]
    if symbol==BINARY64_SPLIT_PUBLIC:
        check_legacy_flat_records(blob,binary64_split_record_shape())
        return BINARY64_SPLIT_TEMPLATE
    if symbol in (LIST_INSERT_PUBLIC, LIST_REMOVE_PUBLIC):
        check_legacy_flat_records(blob, audio_list_records())
        return LIST_INSERT_TEMPLATE if symbol == LIST_INSERT_PUBLIC else LIST_REMOVE_TEMPLATE
    if symbol == GF1_PHYSICAL:
        return extract_gf1(blob, symbol, ())
    if symbol == VOICE_ADDRESS_HALF_PUBLIC:
        check_legacy_flat_records(blob,voice_address_half_record_shape())
        return VOICE_ADDRESS_HALF_TEMPLATE
    return _read_leaf(blob, symbol, None)


def extract_data_leaf(blob, symbol, *, expected_size=None):
    """Extract one fully initialized writable _DATA/DATA public, without fixups."""
    return _read_leaf(blob, symbol, None, ("_DATA", "DATA"), expected_size)


NATIVE_FPU_WRAPPERS = {
    'exp': dict(public='lot7p_exponential_stack_', template=bytes.fromhex('dd442404e800000000c20800'),
        binding=Rel32Binding(**{'offset': 5, 'symbol': 'lot7p_exponential_native_', 'define': 'FLOATING_EXPONENTIAL', 'target_source': 'src/game/floating_exponential.asm'}), records=[
            (0x80,bytes.fromhex('09433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80aa4f53323230')),
            (0x88,bytes.fromhex('809b33664f70')),
            (0x88,bytes.fromhex('80fe44010043')),
            (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80e9')),
            (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
            (0x96,bytes.fromhex('055f54455854')),
            (0x99,bytes.fromhex('690c000000070201')),
            (0x88,bytes.fromhex('80fe4f01')),
            (0x96,bytes.fromhex('05434f4e5354')),
            (0x99,bytes.fromhex('a900000000080301')),
            (0x96,bytes.fromhex('06434f4e535432')),
            (0x99,bytes.fromhex('a900000000090301')),
            (0x96,bytes.fromhex('055f44415441')),
            (0x99,bytes.fromhex('a9000000000a0301')),
            (0x96,bytes.fromhex('045f425353')),
            (0x99,bytes.fromhex('69000000000b0401')),
            (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
            (0x9a,bytes.fromhex('05')),
            (0x8c,bytes.fromhex('196c6f7437705f6578706f6e656e7469616c5f6e61746976655f00')),
            (0xa1,bytes.fromhex('0100000000dd442404e800000000c20800')),
            (0x9d,bytes.fromhex('a405160201')),
            (0x91,bytes.fromhex('0201186c6f7437705f6578706f6e656e7469616c5f737461636b5f0000000000')),
            (0x8c,bytes.fromhex('095f666c74757365645f00135f5f696e69745f3338375f656d756c61746f7200065f5f3830383700')),
            (0x88,bytes.fromhex('809f6d61746833383772')),
            (0x88,bytes.fromhex('809f656d75333837')),
            (0x8a,bytes.fromhex('00')),
        ]),
    'power': dict(public='lot7p_power_stack_', template=bytes.fromhex('dd44240cdd442404e800000000c21000'),
        binding=Rel32Binding(**{'offset': 9, 'symbol': 'lot7p_power_native_', 'define': 'FLOATING_POWER', 'target_source': 'src/game/floating_power.asm'}), records=[
            (0x80,bytes.fromhex('09433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80aa4f53323230')),
            (0x88,bytes.fromhex('809b33664f70')),
            (0x88,bytes.fromhex('80fe44010043')),
            (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80e9')),
            (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
            (0x96,bytes.fromhex('055f54455854')),
            (0x99,bytes.fromhex('6910000000070201')),
            (0x88,bytes.fromhex('80fe4f01')),
            (0x96,bytes.fromhex('05434f4e5354')),
            (0x99,bytes.fromhex('a900000000080301')),
            (0x96,bytes.fromhex('06434f4e535432')),
            (0x99,bytes.fromhex('a900000000090301')),
            (0x96,bytes.fromhex('055f44415441')),
            (0x99,bytes.fromhex('a9000000000a0301')),
            (0x96,bytes.fromhex('045f425353')),
            (0x99,bytes.fromhex('69000000000b0401')),
            (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
            (0x9a,bytes.fromhex('05')),
            (0x8c,bytes.fromhex('136c6f7437705f706f7765725f6e61746976655f00')),
            (0xa1,bytes.fromhex('0100000000dd44240cdd442404e800000000c21000')),
            (0x9d,bytes.fromhex('a409160201')),
            (0x91,bytes.fromhex('0201126c6f7437705f706f7765725f737461636b5f0000000000')),
            (0x8c,bytes.fromhex('095f666c74757365645f00135f5f696e69745f3338375f656d756c61746f7200065f5f3830383700')),
            (0x88,bytes.fromhex('809f6d61746833383772')),
            (0x88,bytes.fromhex('809f656d75333837')),
            (0x8a,bytes.fromhex('00')),
        ]),
}

def native_fpu_wrapper_record_shape(role):
    return list(NATIVE_FPU_WRAPPERS[role]["records"])


STACK_POINTER_HELPERS = {
    'allocate': dict(public='lot7p_allocate_pointer_',template=bytes.fromhex('6808000000e8000000005389c389d0e80000000085c07507b8ffffffff5bc3890331c05bc3'),
        bindings=tuple(Rel32Binding(**b) for b in [{'offset': 6, 'symbol': '__CHK', 'define': 'CHECK_STACK', 'target_source': 'src/game/stack_probe.asm'}, {'offset': 16, 'symbol': 'lot7p_allocate_memory_', 'define': 'ALLOCATE_MEMORY', 'target_source': 'src/game/allocate_memory.asm'}]),records=[
            (0x80,bytes.fromhex('09433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80aa4f53323230')),
            (0x88,bytes.fromhex('809b33664f70')),
            (0x88,bytes.fromhex('80fe44010043')),
            (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80e9')),
            (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
            (0x96,bytes.fromhex('055f54455854')),
            (0x99,bytes.fromhex('6925000000070201')),
            (0x88,bytes.fromhex('80fe4f01')),
            (0x96,bytes.fromhex('05434f4e5354')),
            (0x99,bytes.fromhex('a900000000080301')),
            (0x96,bytes.fromhex('06434f4e535432')),
            (0x99,bytes.fromhex('a900000000090301')),
            (0x96,bytes.fromhex('055f44415441')),
            (0x99,bytes.fromhex('a9000000000a0301')),
            (0x96,bytes.fromhex('045f425353')),
            (0x99,bytes.fromhex('a9000000000b0401')),
            (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
            (0x9a,bytes.fromhex('05')),
            (0x8c,bytes.fromhex('055f5f43484b00166c6f7437705f616c6c6f636174655f6d656d6f72795f00')),
            (0xa1,bytes.fromhex('01000000006808000000e8000000005389c389d0e80000000085c07507b8ffffffff5bc3890331c05bc3')),
            (0x9d,bytes.fromhex('a406160201a410160202')),
            (0x91,bytes.fromhex('0201176c6f7437705f616c6c6f636174655f706f696e7465725f0000000000')),
            (0x88,bytes.fromhex('809f6d61746833383772')),
            (0x88,bytes.fromhex('809f656d75333837')),
            (0x8a,bytes.fromhex('00')),
        ]),
    'release': dict(public='lot7p_release_pointer_',template=bytes.fromhex('680c000000e800000000535289c28b1885db7508b8ffffffff5a5bc389d8e800000000c7020000000031c05a5bc3'),
        bindings=tuple(Rel32Binding(**b) for b in [{'offset': 6, 'symbol': '__CHK', 'define': 'CHECK_STACK', 'target_source': 'src/game/stack_probe.asm'}, {'offset': 31, 'symbol': 'lot7p_release_memory_', 'define': 'FREE_MEMORY', 'target_source': 'src/game/release_memory.asm'}]),records=[
            (0x80,bytes.fromhex('09433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80aa4f53323230')),
            (0x88,bytes.fromhex('809b33664f70')),
            (0x88,bytes.fromhex('80fe44010043')),
            (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
            (0x88,bytes.fromhex('80e9')),
            (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
            (0x96,bytes.fromhex('055f54455854')),
            (0x99,bytes.fromhex('692e000000070201')),
            (0x88,bytes.fromhex('80fe4f01')),
            (0x96,bytes.fromhex('05434f4e5354')),
            (0x99,bytes.fromhex('a900000000080301')),
            (0x96,bytes.fromhex('06434f4e535432')),
            (0x99,bytes.fromhex('a900000000090301')),
            (0x96,bytes.fromhex('055f44415441')),
            (0x99,bytes.fromhex('a9000000000a0301')),
            (0x96,bytes.fromhex('045f425353')),
            (0x99,bytes.fromhex('a9000000000b0401')),
            (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
            (0x9a,bytes.fromhex('05')),
            (0x8c,bytes.fromhex('055f5f43484b00156c6f7437705f72656c656173655f6d656d6f72795f00')),
            (0xa1,bytes.fromhex('0100000000680c000000e800000000535289c28b1885db7508b8ffffffff5a5bc389d8e800000000c7020000000031c05a5bc3')),
            (0x9d,bytes.fromhex('a406160201a41f160202')),
            (0x91,bytes.fromhex('0201166c6f7437705f72656c656173655f706f696e7465725f0000000000')),
            (0x88,bytes.fromhex('809f6d61746833383772')),
            (0x88,bytes.fromhex('809f656d75333837')),
            (0x8a,bytes.fromhex('00')),
        ]),
}

def stack_pointer_record_shape(role):
    return list(STACK_POINTER_HELPERS[role]["records"])


VECTOR_GET_PUBLIC='lot7p_runtime_vector_get_'
VECTOR_GET_TEMPLATE=bytes.fromhex('5589e5e80000000089ec5dc3')
VECTOR_GET_BINDING=Rel32Binding(**{'offset': 4, 'symbol': 'lot7p_get_interrupt_vector_', 'define': 'GET_INTERRUPT_VECTOR', 'target_source': 'src/game/get_interrupt_vector.asm'})

def vector_get_record_shape():
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('690c000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('69000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('1b6c6f7437705f6765745f696e746572727570745f766563746f725f00')),
        (0xa1,bytes.fromhex('01000000005589e5e80000000089ec5dc3')),
        (0x9d,bytes.fromhex('a404160201')),
        (0x91,bytes.fromhex('0201196c6f7437705f72756e74696d655f766563746f725f6765745f0000000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]


VOICE_IDLE_PUBLIC = "lot7p_voice_is_idle_"
VOICE_READ_PUBLIC = "lot7p_voice_read_block_"
VOICE_WRITE_PUBLIC = "lot7p_voice_write_block_"
VOICE_IDLE_SLOT = Abs32Binding(5, "_lot7p_voice_busy", "STATE_336C", "src/game/runtime_voice_music_fpu_data.asm")


def voice_block_calls(read):
    enter, access, leave = (11, 24, 40) if read else (12, 33, 43)
    callee = "36370" if read else "363ec"
    return (Rel32Binding(enter, "lot7p_increment_voice_critical_depth_", "VOICE_ENTER_CRITICAL",
                         "src/game/voice_support_35bfb.asm"),
            Rel32Binding(access, "lot7p_voice_read_" if read else "lot7p_voice_write_",
                         "VOICE_HELPER_" + callee.upper(), f"src/game/voice_support_{callee}.asm"),
            Rel32Binding(leave, "lot7p_leave_voice_critical_", "VOICE_LEAVE_CRITICAL",
                         "src/game/voice_support_35c22.asm"))


VOICE_MEMORY_MODULES = {
    VOICE_IDLE_PUBLIC: (
        bytes.fromhex("5589e5833d00000000000f94c025ff00000089ec5dc38bc0"),
        (VOICE_IDLE_SLOT,), "lot7p_voice_idle_end_"),
    VOICE_READ_PUBLIC: (
        bytes.fromhex("5589e5535189c3669cfae80000000089d131d2eb0d89d8e80000000041424388"
                      "41ff83fa0f72eee800000000669d8d65f8595b5dc38d4000"),
        voice_block_calls(True), "lot7p_read_voice_tail_"),
    VOICE_WRITE_PUBLIC: (
        bytes.fromhex("5589e553515689c3669cfae80000000089d631c9eb0f89d84631d2418a56ff43"
                      "e80000000083f90f72ece800000000669d8d65f45e595b5dc38d4000"),
        voice_block_calls(False), "lot7p_write_voice_tail_"),
}


VOICE_PORT_READ = "lot7p_voice_read_"
VOICE_PORT_WRITE = "lot7p_voice_write_"


def voice_port_operands(read):
    def call(offset, name, define, target):
        return Mixed32Binding("rel32", offset, f"lot7p_{name}_", define, f"src/game/{target}.asm")

    def port(offset, role, define):
        return Mixed32Binding("abs32", offset, f"_lot7p_voice_{role}_port", define,
                              "src/game/runtime_voice_music_fpu_data.asm")

    def out(offset):
        return call(offset, "write_port_byte", "WRITE_PORT_BYTE", "write_port_byte")

    d = 0 if read else 2
    return (call(11+d, "increment_voice_critical_depth", "FUNCTION_35BFB", "voice_support_35bfb"),
            port(24+d, "select", "VOICE_REGISTER_PORT"), out(29+d),
            port(39+d, "address", "STATE_32E8"),
            call(44+d, "write_port_word", "FUNCTION_25F7E", "write_port_word"),
            port(57+d, "select", "VOICE_REGISTER_PORT"), out(62+d),
            port(84+d, "data", "VOICE_DATA_PORT"), out(89+d),
            port(97 if read else 101, "value", "STATE_32EC"),
            call(102, "read_port_byte", "FUNCTION_23650", "read_port_byte") if read else out(108),
            call(109 if read else 113, "leave_voice_critical", "FUNCTION_35C22", "voice_support_35c22"))


VOICE_PORT_MODULES = {
    VOICE_PORT_READ: (
        bytes.fromhex("5589e5535289c3669cfae80000000031c0ba4300000066a100000000e800000000"
                      "31c089da66a100000000e80000000031c0ba4400000066a100000000e800000000"
                      "89d8c1e81031d225ff00000088c231c066a100000000e80000000031c066a10000"
                      "0000e80000000089c3e800000000669d88d88d65f85a5b5dc3"),
        voice_port_operands(True), None),
    VOICE_PORT_WRITE: (
        bytes.fromhex("5589e5535189c388d1669cfae80000000031c0ba4300000066a100000000e800000000"
                      "31c089da66a100000000e80000000031c0ba4400000066a100000000e800000000"
                      "89d8c1e81031d225ff00000088c231c066a100000000e80000000031c031d266a1"
                      "0000000088cae800000000e800000000669d8d65f8595b5dc38bc0"),
        voice_port_operands(False), "lot7p_voice_write_tail_"),
}
VOICE_RELEASE = "lot7p_release_voice_"
VOICE_PRIORITY = "lot7p_add_voice_priority_"


def voice_enter(site):
    return Mixed32Binding("rel32", site, "lot7p_increment_voice_critical_depth_", "FUNCTION_35BFB",
                          "src/game/voice_support_35bfb.asm")


def voice_leave(site):
    return Mixed32Binding("rel32", site, "lot7p_leave_voice_critical_", "FUNCTION_35C22",
                          "src/game/voice_support_35c22.asm")


VOICE_STATE_MODULES = {
    VOICE_RELEASE: (
        bytes.fromhex("5589e5515289c1669cfae800000000b801000000d3e089c18b1500000000f7d1"
                      "21ca891500000000e800000000669d8d65f85a595dc38bc0"),
        (voice_enter(11),
         Mixed32Binding("abs32", 26, "_lot7p_active_voices", "STATE_F5F6C", "src/game/voice_support_36140.asm"),
         Mixed32Binding("abs32", 36, "_lot7p_active_voices", "STATE_F5F6C", "src/game/voice_support_36140.asm"),
         voice_leave(41)), "lot7p_release_voice_tail_"),
    VOICE_PRIORITY: (
        bytes.fromhex("5589e5535189c189d3669cfa89cae8000000008d04950000000029d0011c8504"
                      "000000e800000000669d8d65f8595b5dc3"),
        (voice_enter(15),
         Mixed32Binding("abs32", 31, "_lot7p_voice_slots", "STATE_F5DF0", "src/game/voice_support_36140.asm", 4),
         voice_leave(36)), None),

}
VOICE_MIXED_MODULES = {**VOICE_PORT_MODULES, **VOICE_STATE_MODULES}
VOICE_MEMORY_MODULES.update(VOICE_MIXED_MODULES)


# Gravis GF1 routines. The 10.5 compiler records the C file before its
# headers. The 5r model uses four-byte function alignment. Empty
# alignment companions are outside the placements.
GF1_VIBRATO_TICK = "lot7p_do_note_vibrato_"
GF1_CALC_TREMOLO = "lot7p_calculate_tremolo_"
GF1_CALC_VIBRATO = "lot7p_calculate_vibrato_"
GF1_NOTE_INIT = "lot7p_gf1_note_init_"
GF1_SILENCE_PATCH = "lot7p_silence_patch_notes_"
GF1_SET_VIBRATO = "lot7p_set_vibrato_"
GF1_PARAMETER = "lot7p_midi_parameter_"
GF1_MIDI_BEND = "lot7p_midi_pitch_bend_"
GF1_BEND = "lot7p_channel_pitch_bend_"
GF1_CHANNEL_BALANCE = "lot7p_set_channel_balance_"
GF1_CHANGE_VOLUME = "lot7p_change_voice_volume_"
GF1_CHANNEL_VOLUME = "lot7p_change_channel_volume_"
GF1_SYNTH_VOLUME = "lot7p_change_synth_volume_"
GF1_CALC_FC = "lot7p_calculate_frequency_"
GF1_SCALE_NOTE = "lot7p_scaled_frequency_"
GF1_STOP_NOTE_VOICE = "lot7p_stop_note_voice_"
GF1_VOICE_STATUS = "lot7p_note_voice_active_"
GF1_NOTE_STATUS = "lot7p_note_active_"
GF1_WAIT_NOTE_VOICE = "lot7p_wait_note_voice_"
GF1_STOP_NOTE = "lot7p_stop_note_"
GF1_SUSTAIN = "lot7p_channel_sustain_"
GF1_VOLUME_HANDLER = "lot7p_note_volume_handler_"
GF1_NOTE_HANDLER = "lot7p_note_voice_handler_"
GF1_FORGET_PATCH = "lot7p_forget_patch_"
GF1_SILENCE_CHANNEL = "lot7p_silence_channel_"
GF1_NOTES = {
    "music_operation_31f4c": GF1_VIBRATO_TICK,
    "music_operation_320b4": GF1_CALC_VIBRATO,
    "music_operation_3221c": GF1_CALC_TREMOLO,
    "music_operation_316d0": GF1_NOTE_INIT,
    "music_operation_33810": GF1_SILENCE_PATCH,
    "music_operation_31ddc": GF1_SET_VIBRATO,
    "music_operation_31c60": GF1_BEND,
    "music_operation_3395c": GF1_CHANNEL_BALANCE,
    "music_operation_317a8": GF1_CHANGE_VOLUME,
    "music_operation_31be0": GF1_CHANNEL_VOLUME,
    "music_operation_31d34": GF1_SYNTH_VOLUME,
    "music_operation_32344": GF1_CALC_FC,
    "music_operation_32384": GF1_SCALE_NOTE,
    "music_operation_323fc": GF1_STOP_NOTE_VOICE,
    "music_operation_32540": GF1_VOICE_STATUS,
    "music_operation_325e0": GF1_NOTE_STATUS,
    "music_operation_32630": GF1_WAIT_NOTE_VOICE,
    "music_operation_3272c": GF1_STOP_NOTE,
    "music_operation_33300": GF1_SUSTAIN,
    "music_operation_33424": GF1_VOLUME_HANDLER,
    "music_operation_3338c": GF1_NOTE_HANDLER,
    "music_operation_33908": GF1_FORGET_PATCH,
    "music_operation_33b68": GF1_PARAMETER,
    "music_operation_33a80": GF1_MIDI_BEND,
    "music_operation_33a00": GF1_SILENCE_CHANNEL,
}
GF1_NOTE_LOOPS = (GF1_SILENCE_PATCH, GF1_SET_VIBRATO, GF1_PARAMETER, GF1_MIDI_BEND, GF1_NOTE_INIT, GF1_CALC_TREMOLO, GF1_BEND, GF1_CHANNEL_BALANCE, GF1_CHANNEL_VOLUME, GF1_SYNTH_VOLUME,
                  GF1_VIBRATO_TICK, GF1_SCALE_NOTE, GF1_VOICE_STATUS,
                  GF1_NOTE_STATUS, GF1_WAIT_NOTE_VOICE, GF1_STOP_NOTE, GF1_SUSTAIN, GF1_FORGET_PATCH,
                  GF1_SILENCE_CHANNEL)
GF1_DETECT = "lot7p_gf1_detect_card_"
GF1_ADDRESS = "lot7p_gf1_set_address_"
GF1_PHYSICAL = "lot7p_make_physical_address_"
GF1_PAN = "lot7p_gf1_set_pan_"
GF1_PAIR = "lot7p_write_voice_addresses_"
GF1_VOICE_PAN = "lot7p_pan_voice_"
GF1_VOICE_RATE = "lot7p_set_voice_frequency_"
GF1_VOICE_VOLUME = "lot7p_set_voice_volume_"
GF1_RESUME = "lot7p_resume_voice_"
GF1_CONTROL = "lot7p_update_voice_control_"
GF1_FREQUENCY = "lot7p_update_frequency_"
GF1_START = "lot7p_start_voice_"
GF1_APPLY_VOLUME = "lot7p_apply_volume_"
GF1_PLAY = "lot7p_play_digital_"
GF1_QUEUE = "lot7p_queue_voice_data_"
GF1_SPLIT = "lot7p_split_stereo_"
GF1_REQUEST = "lot7p_request_voice_data_"
GF1_RESET_BUFFERS = "lot7p_reset_voice_buffers_"
GF1_REFILL = "lot7p_voice_timer_callback_"
GF1_UNLOAD_PATCH = "lot7p_unload_patch_"
GF1_STOP = "lot7p_stop_voice_"
GF1_WAVE = "lot7p_gf1_update_waveform_"
GF1_TIMER_INIT = "lot7p_gf1_timer_init_"
GF1_TIMER_ON2 = "lot7p_gf1_enable_timer2_"
GF1_TIMER_ON1 = "lot7p_gf1_enable_timer1_"
GF1_TIMER_OFF1 = "lot7p_gf1_disable_timer1_"
GF1_TIMER_OFF2 = "lot7p_gf1_disable_timer2_"
GF1_TIMERS = {GF1_TIMER_INIT: 0, GF1_TIMER_ON2: 36, GF1_TIMER_ON1: 232,
              GF1_TIMER_OFF1: 428, GF1_TIMER_OFF2: 536}
GF1_CONFIG = "lot7p_read_ultrasnd_"
GF1_PIC = "lot7p_acknowledge_pic_"
GF1_VOICE_INIT = "lot7p_gf1_voice_init_"
GF1_DMA_STOP = "lot7p_stop_voice_dma_"
GF1_DMA_CONFIG = "lot7p_configure_voice_channel_"
GF1_DMA_PROGRAM = "lot7p_program_voice_dma_"
GF1_DMA_MASK = "lot7p_mask_voice_dma_"
GF1_DMA_WAIT = "lot7p_wait_voice_dma_"
GF1_MIDI = "lot7p_process_midi_interrupt_"
GF1_POLL = "lot7p_poll_voice_irq_"
GF1_SERVICE = "lot7p_gf1_irq_service_"
GF1_MIDI_SERVICE = "lot7p_midi_irq_service_"
GF1_DISPATCH = "lot7p_process_interrupt_"
GF1_INTERRUPT_ENTRIES = (GF1_MIDI, GF1_POLL, GF1_SERVICE, GF1_MIDI_SERVICE, GF1_DISPATCH)
GF1_CLEAR = "lot7p_clear_voice_interrupts_"
GF1_VECTORS = "lot7p_install_voice_vectors_"
GF1_INIT = "lot7p_initialize_voice_card_"
GF1_DOWN = "lot7p_ramp_down_voices_"
GF1_LOAD = "lot7p_load_voice_driver_"
GF1_UNLOAD = "lot7p_unload_voice_driver_"
GF1_INTERFACE = "lot7p_set_voice_interface_"
GF1_RESET = "lot7p_reset_voice_card_"
GF1_CARD = (GF1_CLEAR, GF1_DOWN, GF1_RESET)
GF1_DRIVER = (GF1_INIT, GF1_LOAD, GF1_UNLOAD, GF1_INTERFACE)
GF1_XFER_SETUP = "lot7p_start_dram_transfer_"
GF1_XFER_START = "lot7p_transfer_voice_data_"
GF1_XFER_NEXT = "lot7p_voice_startup_callback_"
GF1_TRANSFERS = (GF1_XFER_SETUP, GF1_XFER_START, GF1_XFER_NEXT)
GF1_DMA_COUNT = "lot7p_voice_dma_remaining_"
GF1_PATCH_READ = "lot7p_patch_file_read_"
GF1_IRQ_SET = "lot7p_install_voice_irq_"
GF1_IRQ_REMOVE = "lot7p_remove_voice_irq_"
GF1_IRQ = {GF1_IRQ_SET: 0, GF1_IRQ_REMOVE: 152}
GF1_UPLOAD = "lot7p_upload_voice_data_"
GF1_DMA = {GF1_DMA_CONFIG: 0, GF1_DMA_PROGRAM: 140, GF1_DMA_MASK: 432, GF1_DMA_COUNT: 472}
GF1_MEM_INIT = "lot7p_initialize_voice_memory_"
GF1_MEM_ALLOC = "lot7p_allocate_voice_memory_"
GF1_MEM_FREE = "lot7p_free_voice_memory_"
GF1_MEM_AVAIL = "lot7p_voice_memory_available_"
GF1_MEM_LARGEST = "lot7p_voice_memory_largest_"
GF1_MEMORY = {GF1_MEM_INIT: 0, GF1_MEM_ALLOC: 172, GF1_MEM_FREE: 480,
              GF1_MEM_AVAIL: 708, GF1_MEM_LARGEST: 808}
GF1_SHARED = {
    "gf1_memory": (GF1_MEMORY, (172, 345, 517, 690, 862)),
    "gf1_timers": (GF1_TIMERS, (101, 274, 447, 624)),
    "gf1_dma": (GF1_DMA, (172, 345, 519)),
    "gf1_irq": (GF1_IRQ, (172,)),
}
# Companion functions induce the original alignment at the end of each
# member. They must be present in the object but have no game placement.
GF1_SHARED_TAIL = {"gf1_dma": "lot7p_voice_dma_remaining_end_", "gf1_irq": "lot7p_voice_irq_end_"}
GF1_SHARED_SOURCE = {public: name for name, (group, _) in GF1_SHARED.items() for public in group}
GF1_PUBLICS = {
    **GF1_NOTES,
    "voice_support_357e0": GF1_DISPATCH,
    "voice_support_35728": GF1_MIDI,
    "voice_support_357a4": GF1_POLL,
    "runtime_platform_37580": GF1_SERVICE,
    "runtime_platform_375fc": GF1_MIDI_SERVICE,
    "music_operation_33f20": GF1_CLEAR,
    "music_operation_34020": GF1_VECTORS,
    "music_operation_34050": GF1_INIT,
    "music_operation_34100": GF1_DOWN,
    "music_operation_3429c": GF1_LOAD,
    "music_operation_34388": GF1_UNLOAD,
    "music_operation_343ec": GF1_INTERFACE,
    "music_operation_34580": GF1_RESET,
    "voice_support_35d18": GF1_XFER_SETUP,
    "voice_support_35dcc": GF1_XFER_START,
    "voice_support_35ee4": GF1_XFER_NEXT,
    "runtime_platform_36cf8": GF1_DMA_COUNT,
    "patch_file_read": GF1_PATCH_READ,
    "runtime_platform_36e0c": GF1_IRQ_SET,
    "runtime_platform_36ea4": GF1_IRQ_REMOVE,
    "voice_support_3646c": GF1_UPLOAD,
    "voice_operation_30a64": GF1_MEM_INIT,
    "voice_operation_30b10": GF1_MEM_ALLOC,
    "voice_operation_30c44": GF1_MEM_FREE,
    "voice_operation_30d28": GF1_MEM_AVAIL,
    "voice_operation_30d8c": GF1_MEM_LARGEST,
    "runtime_platform_36b20": GF1_DMA_CONFIG,
    "runtime_platform_36bac": GF1_DMA_PROGRAM,
    "runtime_platform_36cd0": GF1_DMA_MASK,
    "voice_support_36010": GF1_DMA_WAIT,
    "music_operation_33e20": GF1_CONFIG,
    "acknowledge_pic": GF1_PIC,
    "voice_support_36140": GF1_VOICE_INIT,
    "voice_support_360a4": GF1_DMA_STOP,
    "runtime_platform_37010": GF1_WAVE,
    "runtime_platform_37160": GF1_TIMER_INIT,
    "runtime_platform_37184": GF1_TIMER_ON2,
    "runtime_platform_37248": GF1_TIMER_ON1,
    "runtime_platform_3730c": GF1_TIMER_OFF1,
    "runtime_platform_37378": GF1_TIMER_OFF2,
    "voice_operation_2f900": GF1_START,
    "voice_operation_2f9e8": GF1_APPLY_VOLUME,
    "voice_operation_307fc": GF1_PLAY,
    "voice_operation_3078c": GF1_QUEUE,
    "voice_operation_300c4": GF1_SPLIT,
    "voice_operation_30448": GF1_REQUEST,
    "voice_operation_2fe50": GF1_RESET_BUFFERS,
    "voice_timer_callback": GF1_REFILL,
    "music_operation_31654": GF1_UNLOAD_PATCH,
    "voice_operation_2fd88": GF1_STOP,
    "voice_operation_2fc24": GF1_VOICE_PAN,
    "voice_operation_2fd44": GF1_VOICE_RATE,
    "voice_operation_2fbc4": GF1_VOICE_VOLUME,
    "voice_operation_30038": GF1_RESUME,
    "update_voice_control": GF1_CONTROL,
    "voice_operation_2fc68": GF1_FREQUENCY,
    "runtime_platform_37680": GF1_DETECT,
    "voice_support_35af8": GF1_ADDRESS,
    "voice_support_35a9c": GF1_PHYSICAL,
    "voice_operation_2f990": GF1_PAN,
    "write_voice_addresses": GF1_PAIR,
}
GF1_HEADERS = {
    GF1_VIBRATO_TICK: ("voiceio.h", "gf1note.h"),
    GF1_CALC_TREMOLO: ("gf1note.h",),
    GF1_CALC_VIBRATO: ("gf1note.h",),
    GF1_NOTE_INIT: ("gf1note.h",),
    GF1_SILENCE_PATCH: ("voiceirq.h", "gf1note.h"),
    GF1_SET_VIBRATO: ("voiceirq.h", "gf1note.h"),
    GF1_BEND: ("voiceirq.h", "voiceio.h", "gf1note.h"),
    GF1_CHANGE_VOLUME: ("voiceirq.h", "voiceio.h", "gf1note.h"),
    GF1_CHANNEL_VOLUME: ("voiceirq.h", "gf1note.h", "gfscan.h"),
    GF1_CHANNEL_BALANCE: ("voiceirq.h", "voiceio.h", "gf1note.h", "gfscan.h"),
    GF1_SYNTH_VOLUME: ("voiceirq.h", "gf1note.h"),
    GF1_CALC_FC: ("voiceirq.h",),
    GF1_SCALE_NOTE: ("gf1note.h",),
    GF1_STOP_NOTE_VOICE: ("voiceirq.h", "voiceio.h", "gf1note.h"),
    GF1_VOICE_STATUS: ("voiceirq.h", "voiceio.h", "gf1note.h"),
    GF1_NOTE_STATUS: ("voiceirq.h", "gf1note.h"),
    GF1_WAIT_NOTE_VOICE: ("voiceirq.h", "voiceio.h", "gf1note.h"),
    GF1_STOP_NOTE: ("voiceirq.h", "gf1note.h"),
    GF1_SUSTAIN: ("voiceirq.h", "gf1note.h"),
    GF1_VOLUME_HANDLER: ("voiceio.h", "gf1note.h"),
    GF1_NOTE_HANDLER: ("voiceio.h", "gf1note.h"),
    GF1_FORGET_PATCH: ("gf1note.h",),
    GF1_SILENCE_CHANNEL: ("voiceirq.h", "gf1note.h"),
    GF1_DISPATCH: ("voiceio.h", "gf1irq.h"),
    GF1_MIDI: ("voiceio.h", "gf1irq.h"), GF1_POLL: ("voiceio.h",),
    GF1_CONFIG: ("gf1cfg.h",),
    GF1_CLEAR: ("voiceio.h", "gf1card.h"),
    GF1_INIT: ("gf1os.h", "gf1drv.h", "gf1card.h"),
    GF1_DOWN: ("voiceio.h", "gf1irq.h", "gf1card.h"),
    GF1_LOAD: ("voiceio.h", "gf1os.h", "gf1drv.h", "gf1cfg.h"),
    GF1_UNLOAD: ("gf1irq.h", "gf1drv.h", "gf1card.h"),
    GF1_INTERFACE: ("voiceio.h", "gf1irq.h", "gf1drv.h"),
    GF1_RESET: ("voiceio.h", "gf1irq.h", "gf1card.h"),
    GF1_PIC: ("voiceio.h",),
    GF1_VOICE_INIT: ("gfslots.h",),
    GF1_DMA_STOP: ("voiceio.h", "voiceirq.h", "gf1xfer.h"),
    GF1_XFER_SETUP: ("voiceio.h", "gf1xfer.h"),
    GF1_XFER_START: ("gf1irq.h", "gf1xfer.h"),
    GF1_XFER_NEXT: ("voiceio.h", "gf1irq.h", "gf1xfer.h"),
    **dict.fromkeys(GF1_TIMERS, ("voiceio.h", "voiceirq.h")),
    **dict.fromkeys(GF1_DMA, ("voiceio.h",)),
    **dict.fromkeys((*GF1_IRQ, GF1_UPLOAD), ("voiceio.h", "gf1irq.h")),
    **dict.fromkeys(GF1_MEMORY, ("gf1irq.h",)),
    GF1_DMA_WAIT: ("voiceio.h", "voiceirq.h"),
    GF1_WAVE: ("voiceirq.h",),
    GF1_START: ("voiceirq.h", "gfvoice.h"),
    GF1_APPLY_VOLUME: ("voiceio.h", "voiceirq.h", "gfvoice.h"),
    GF1_PLAY: ("voiceirq.h", "gfvoice.h"),
    GF1_QUEUE: ("voiceirq.h", "gfvoice.h"),
    GF1_SPLIT: ("gf1xfer.h", "gfvoice.h"),
    GF1_REQUEST: ("gfvoice.h",),
    GF1_RESET_BUFFERS: ("voiceirq.h", "gfvoice.h"),
    GF1_REFILL: ("gfvoice.h",),
    GF1_UNLOAD_PATCH: ("voiceirq.h", "gf1note.h"),
    GF1_STOP: ("voiceirq.h", "gfvoice.h"),
    GF1_PAIR: ("gfvoice.h",),
    GF1_VOICE_PAN: ("voiceirq.h", "gfvoice.h"),
    GF1_VOICE_RATE: ("voiceirq.h", "gfvoice.h"),
    GF1_VOICE_VOLUME: ("voiceirq.h", "gfvoice.h"),
    GF1_RESUME: ("voiceirq.h", "gfvoice.h"),
    GF1_CONTROL: ("voiceio.h", "gfvoice.h"),
    GF1_FREQUENCY: ("voiceio.h", "voiceirq.h", "gfvoice.h"),
    GF1_DETECT: ("voiceio.h",),
    GF1_ADDRESS: ("voiceio.h", "voiceirq.h"),
    GF1_PAN: ("voiceio.h", "voiceirq.h"),
}


def gf1_port(site, name, define):
    return Mixed32Binding("abs32", site, f"_lot7p_voice_{name}_port", define,
                          "src/game/runtime_voice_music_fpu_data.asm")


def gf1_out(site, word=False):
    name = "write_port_word" if word else "write_port_byte"
    return Mixed32Binding("rel32", site, f"lot7p_{name}_", "FUNCTION_25F7E" if word else "WRITE_PORT_BYTE",
                          f"src/game/{name}.asm")


def gf1_voice_operands(*groups):
    """Offsets are local to the whole object, including split CODE records."""
    bindings = []
    for define, sites in groups:
        kind, name, owner = GF1_OPERANDS[define]
        variable = kind == "abs32" and not define.startswith("CODE_")
        symbol = f"_lot7p_{name}" if variable else f"lot7p_{name}_"
        if define == "FUNCTION_25848":
            symbol = name  # Watcom emits the runtime's undecorated __GETDS.
        for site in sites:
            bindings.append(Mixed32Binding(kind, site, symbol, define, f"src/game/{owner}.asm",
                                           GF1_ADDENDS.get(define, 0)))
    return tuple(sorted(bindings, key=lambda b: b.offset))


# Watcom sign-extends a layer by loading the dword two bytes before
# the selected short and shifting it right 16 bits.
GF1_ADDENDS = {"STATE_F55AF": 19, "STATE_F5ABD": 1, "STATE_F5ABE": 2,
               "STATE_F59BA": -2, "STATE_F5B3D": 1, "STATE_F5B3E": 2,
               "STATE_F5B46": 10, "STATE_F5B47": 11, "STATE_F5B4A": 14, "STATE_F5D7A": -2,
               "STATE_34EC": 4, "STATE_36E4": 508,
               "VOICE_CALLBACK_SLOT_0": 4, "VOICE_CALLBACK_SLOT_1": 8,
               "VOICE_CALLBACK_SLOT_2": 12, "VOICE_CALLBACK_SLOT_3": 16,
               "STATE_3310": 20, "STATE_3314": 24, "STATE_3318": 28, "STATE_331C": 32,
               "STATE_3320": 36, "STATE_3324": 40,
               "STATE_F5DF0": 4, "STATE_F5DDD": 1, "STATE_33E8": 6, "STATE_33E4": 2,
               "STATE_F5DCE": 2, "STATE_F5DD0": 4, "STATE_F5DD4": 8, "STATE_F5DD8": 12}
GF1_OPERANDS = {
    "FUNCTION_33810": ("rel32", "silence_patch_notes", "music_operation_33810"),
    "FUNCTION_30C44": ("rel32", "free_voice_memory", "voice_operation_30c44"),
    "FUNCTION_33908": ("rel32", "forget_patch", "music_operation_33908"),
    "FUNCTION_31DDC": ("rel32", "set_vibrato", "music_operation_31ddc"),
    "FUNCTION_31BE0": ("rel32", "change_channel_volume", "music_operation_31be0"),
    "FUNCTION_3395C": ("rel32", "set_channel_balance", "music_operation_3395c"),
    "MUSIC_OPERATION_33300": ("rel32", "channel_sustain", "music_operation_33300"),
    "FUNCTION_33A00": ("rel32", "silence_channel", "music_operation_33a00"),
    "STATE_3124": ("abs32", "pbs_lsb", "music_defaults"),
    "STATE_3164": ("abs32", "rpn_msb", "music_defaults"),
    "STATE_31A4": ("abs32", "rpn_lsb", "music_defaults"),
    "STATE_31E4": ("abs32", "channel_volume", "music_defaults"),
    "STATE_3224": ("abs32", "channel_expression", "music_defaults"),
    "FUNCTION_31C60": ("rel32", "channel_pitch_bend", "music_operation_31c60"),
    "STATE_30E4": ("abs32", "pbs_msb", "music_defaults"),
    "STATE_30B0": ("abs32", "gf1_log_table", "music_defaults"),
    "MUSIC_OPERATION_3208C": ("rel32", "register_music_callback", "music_operation_3208c"),
    "MUSIC_OPERATION_320A8": ("rel32", "music_operation_320a8", "music_operation_320a8"),
    "FUNCTION_320A8": ("rel32", "music_operation_320a8", "music_operation_320a8"),
    "FUNCTION_362FC": ("rel32", "release_voice", "voice_support_362fc"),
    "MUSIC_OPERATION_323FC": ("rel32", "stop_note_voice", "music_operation_323fc"),
    "MUSIC_OPERATION_32630": ("rel32", "wait_note_voice", "music_operation_32630"),
    "MUSIC_OPERATION_32DD0": ("rel32", "note_off", "music_operation_32dd0"),
    "MUSIC_NOTE_RECORDS": ("abs32", "note_channels", "music_operation_316d0"),
    "STATE_F55AF": ("abs32", "note_voices", "music_operation_316d0"),
    "STATE_F5ABC": ("abs32", "note_status", "music_operation_327a8"),
    "STATE_F5ABD": ("abs32", "note_status", "music_operation_327a8"),
    "STATE_F5ABE": ("abs32", "note_status", "music_operation_327a8"),
    "CODE_33424": ("abs32", "note_volume_handler", "music_operation_33424"),
    "CODE_3338C": ("abs32", "note_voice_handler", "music_operation_3338c"),
    "FUNCTION_23642": ("rel32", "write_port_byte", "write_port_byte"),
    "FUNCTION_23A30": ("rel32", "fill_pattern", "fill_pattern"),
    "FUNCTION_35614": ("rel32", "voice_support_35614", "voice_support_35614"),
    "FUNCTION_3564C": ("rel32", "voice_support_3564c", "voice_support_3564c"),
    "MUSIC_OPERATION_320B4": ("rel32", "calculate_vibrato", "music_operation_320b4"),
    "MUSIC_OPERATION_32540": ("rel32", "note_voice_active", "music_operation_32540"),
    "MUSIC_RUNTIME_ACTIVE": ("abs32", "gf1_note_init_data", "runtime_voice_music_fpu_data"),
    "MUSIC_RUNTIME_FLAG": ("abs32", "gf1_linear_volumes", "music_defaults"),
    "STATE_3468": ("abs32", "gf1_volume_table", "runtime_voice_music_fpu_data"),
    "FUNCTION_3221C": ("rel32", "calculate_tremolo", "music_operation_3221c"),
    "FUNCTION_35C58": ("rel32", "read_port_word", "voice_support_35c58"),
    "MUSIC_OPERATION_317A8": ("rel32", "change_voice_volume", "music_operation_317a8"),
    "STATE_32E4": ("abs32", "voice_page_port", "runtime_voice_music_fpu_data"),
    "MUSIC_CHANNELS": ("abs32", "note_voices", "music_operation_316d0"),
    "STATE_F5B3C": ("abs32", "note_channels", "music_operation_316d0"),
    "STATE_F5B3D": ("abs32", "note_channels", "music_operation_316d0"),
    "STATE_F5B3E": ("abs32", "note_channels", "music_operation_316d0"),
    "STATE_F5B46": ("abs32", "note_channels", "music_operation_316d0"),
    "STATE_F5B4A": ("abs32", "note_channels", "music_operation_316d0"),
    "STATE_F5B47": ("abs32", "note_channels", "music_operation_316d0"),
    "STATE_F5D7A": ("abs32", "gf1_synth_volume", "music_operation_316d0"),
    "STATE_F5D7C": ("abs32", "gf1_synth_volume", "music_operation_316d0"),
    "STATE_F5D80": ("abs32", "vibrato_voice_count", "music_operation_316d0"),
    "STATE_F59BA": ("abs32", "layer_voices", "music_operation_327a8"),
    "STATE_34E8": ("abs32", "gf1_scale_table", "runtime_voice_music_fpu_data"),
    "STATE_34EC": ("abs32", "gf1_scale_table", "runtime_voice_music_fpu_data"),
    "STATE_36E4": ("abs32", "gf1_scale_table", "runtime_voice_music_fpu_data"),
    "VOICE_CRITICAL_DEPTH": ("abs32", "voice_critical_depth", "voice_support_35bfb"),
    "VOICE_CALLBACK_SLOT_0": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "VOICE_CALLBACK_SLOT_1": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "VOICE_CALLBACK_SLOT_2": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "VOICE_CALLBACK_SLOT_3": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "VOICE_RUNTIME_STATUS": ("abs32", "voice_io_state", "initialize_voice_callbacks"),
    "STATE_3310": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "STATE_3314": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "STATE_3318": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "STATE_331C": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "FUNCTION_357A4": ("rel32", "poll_voice_irq", "voice_support_357a4"),
    "STATE_32F8": ("abs32", "voice_interrupt_depth", "runtime_voice_music_fpu_data"),
    "STATE_32E0": ("abs32", "midi_status_port", "runtime_voice_music_fpu_data"),
    "STATE_32E2": ("abs32", "midi_data_port", "runtime_voice_music_fpu_data"),
    "STATE_3320": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "STATE_3324": ("abs32", "voice_callback_words", "runtime_voice_music_fpu_data"),
    "STATE_36E8": ("abs32", "midi_service_depth", "runtime_voice_music_fpu_data"),
    "FUNCTION_35728": ("rel32", "process_midi_interrupt", "voice_support_35728"),
    "FUNCTION_36F28": ("rel32", "acknowledge_pic", "acknowledge_pic"),
    "FUNCTION_25848": ("rel32", "__GETDS", "runtime_entry"),
    "CODE_37580": ("abs32", "gf1_irq_service", "runtime_platform_37580"),
    "CODE_375FC": ("abs32", "midi_irq_service", "runtime_platform_375fc"),
    "FUNCTION_33F20": ("rel32", "clear_voice_interrupts", "music_operation_33f20"),
    "FUNCTION_34000": ("rel32", "music_operation_34000", "music_operation_34000"),
    "FUNCTION_34020": ("rel32", "install_voice_vectors", "music_operation_34020"),
    "FUNCTION_34050": ("rel32", "initialize_voice_card", "music_operation_34050"),
    "FUNCTION_34100": ("rel32", "ramp_down_voices", "music_operation_34100"),
    "FUNCTION_343EC": ("rel32", "set_voice_interface", "music_operation_343ec"),
    "FUNCTION_34580": ("rel32", "reset_voice_card", "music_operation_34580"),
    "FUNCTION_35530": ("rel32", "initialize_voice_callbacks", "initialize_voice_callbacks"),
    "FUNCTION_35B9D": ("rel32", "rebase_voice_ports", "voice_support_35b9d"),
    "FUNCTION_35BE8": ("rel32", "reset_voice_critical_state", "voice_support_35be8"),
    "FUNCTION_36E0C": ("rel32", "install_voice_irq", "runtime_platform_36e0c"),
    "FUNCTION_37680": ("rel32", "gf1_detect_card", "runtime_platform_37680"),
    "FUNCTION_376E0": ("rel32", "voice_asm_init", "runtime_platform_376e0"),
    "STATE_32A8": ("abs32", "voice_users", "runtime_voice_music_fpu_data"),
    "STATE_32AC": ("abs32", "irq_latch", "runtime_voice_music_fpu_data"),
    "STATE_32D4": ("abs32", "mixer_port", "runtime_voice_music_fpu_data"),
    "STATE_32DC": ("abs32", "irq_dma_port", "runtime_voice_music_fpu_data"),
    "STATE_32DE": ("abs32", "control_port", "runtime_voice_music_fpu_data"),
    "STATE_32EE": ("abs32", "voice_index_bytes", "runtime_voice_music_fpu_data"),
    "STATE_F5DA4": ("abs32", "voice_critical_depth", "voice_support_35bfb"),
    "STATE_F5DA2": ("abs32", "voice_pending_flags", "voice_support_35c22"),
    "STATE_F5DA8": ("abs32", "mixer_mask", "music_operation_3429c"),
    "STATE_F5DAB": ("abs32", "midi_irq", "music_operation_34050"),
    "STATE_F5DAC": ("abs32", "gf1_irq", "music_operation_34050"),
    "STATE_F5DCC": ("abs32", "voice_transfer", "voice_support_35d18"),
    "STATE_F5DCE": ("abs32", "voice_transfer", "voice_support_35d18"),
    "STATE_F5DD0": ("abs32", "voice_transfer", "voice_support_35d18"),
    "STATE_F5DD4": ("abs32", "voice_transfer", "voice_support_35d18"),
    "STATE_F5DD8": ("abs32", "voice_transfer", "voice_support_35d18"),
    "STATE_F5DA9": ("abs32", "voice_selector_first", "music_operation_316d0"),
    "STATE_F5DAA": ("abs32", "voice_selector_second", "music_operation_316d0"),
    "FUNCTION_35D18": ("rel32", "start_dram_transfer", "voice_support_35d18"),
    "FUNCTION_35EE4": ("rel32", "voice_startup_callback", "voice_support_35ee4"),
    "FUNCTION_36BAC": ("rel32", "program_voice_dma", "runtime_platform_36bac"),
    "FUNCTION_3646C": ("rel32", "upload_voice_data", "voice_support_3646c"),
    "FUNCTION_3AE04": ("rel32", "dos_read", "dos_buffer_read_write"),
    "PATCH_FILE_ERROR": ("abs32", "patch_file_error", "validate_patch_file"),
    "STATE_33E2": ("abs32", "irqs", "runtime_voice_music_fpu_data"),
    "STATE_33E8": ("abs32", "irqs", "runtime_voice_music_fpu_data"),
    "STATE_33E4": ("abs32", "irqs", "runtime_voice_music_fpu_data"),
    "FUNCTION_36E00": ("rel32", "runtime_vector_get", "runtime_vector_get"),
    "FUNCTION_36DF4": ("rel32", "runtime_vector_set", "runtime_vector_set"),
    "READ_PORT_BYTE": ("rel32", "read_port_byte", "read_port_byte"),
    "FUNCTION_35BFB": ("rel32", "increment_voice_critical_depth", "voice_support_35bfb"),
    "FUNCTION_35C22": ("rel32", "leave_voice_critical", "voice_support_35c22"),
    "STATE_32EC": ("abs32", "voice_value_port", "runtime_voice_music_fpu_data"),
    "STATE_3374": ("abs32", "voice_memory_initialized", "runtime_voice_music_fpu_data"),
    "STATE_F558C": ("abs32", "voice_banks", "voice_operation_30a64"),
    "VOICE_HELPER_36544": ("rel32", "test_voice_memory", "voice_support_36544"),
    "VOICE_HELPER_363EC": ("rel32", "voice_write", "voice_support_363ec"),
    "VOICE_OPERATION_309F0": ("rel32", "voice_write_block", "voice_operation_309f0"),
    "VOICE_OPERATION_30A2C": ("rel32", "voice_read_block", "voice_operation_30a2c"),
    "STATE_F5F7C": ("abs32", "voice_dma", "runtime_platform_36b20"),
    "STATE_33D0": ("abs32", "dma_page_bytes", "runtime_voice_music_fpu_data"),
    "STATE_32D6": ("abs32", "voice_status_port", "runtime_voice_music_fpu_data"),
    "VOICE_PENDING_FLAGS": ("abs32", "voice_pending_flags", "voice_support_35c22"),
    "FUNCTION_23650": ("rel32", "read_port_byte", "read_port_byte"),
    "FUNCTION_357E0": ("rel32", "process_interrupt", "voice_support_357e0"),
    "FUNCTION_35B89": ("rel32", "voice_io_delay", "voice_support_35b89"),
    "STATE_32A4": ("abs32", "ultrasnd_name", "runtime_voice_music_fpu_data"),
    "STATE_F5D84": ("abs32", "ultrasnd_cursor", "music_operation_33e20"),
    "FUNCTION_2F3C3": ("rel32", "find_environment_value", "find_environment_value"),
    "FUNCTION_37528": ("rel32", "strtol", "runtime_platform_3751e"),
    "STATE_36EE": ("abs32", "voice_init_data", "runtime_voice_music_fpu_data"),
    "STATE_F5F6C": ("abs32", "active_voices", "voice_support_36140"),
    "STATE_F5DEC": ("abs32", "voice_slots", "voice_support_36140"),
    "STATE_F5DF0": ("abs32", "voice_slots", "voice_support_36140"),
    "STATE_336C": ("abs32", "voice_busy", "runtime_voice_music_fpu_data"),
    "STATE_F5DDC": ("abs32", "voice_dma_state", "voice_support_35d18"),
    "STATE_F5DDD": ("abs32", "voice_dma_state", "voice_support_35d18"),
    "FUNCTION_36CD0": ("rel32", "mask_voice_dma", "runtime_platform_36cd0"),
    "STATE_F5DA0": ("abs32", "voice_count", "initialize_voice_runtime"),
    "FUNCTION_35A80": ("rel32", "voice_support_35a80", "voice_support_35a80"),
    "STATE_37D0": ("abs32", "timer_init_data", "runtime_voice_music_fpu_data"),
    "STATE_32D8": ("abs32", "timer_control", "runtime_voice_music_fpu_data"),
    "STATE_32DA": ("abs32", "timer_data", "runtime_voice_music_fpu_data"),
    "STATE_32E6": ("abs32", "voice_select_port", "runtime_voice_music_fpu_data"),
    "STATE_32EA": ("abs32", "voice_data_port", "runtime_voice_music_fpu_data"),
    "STATE_F5FAC": ("abs32", "timer_mask", "runtime_platform_37160"),
    "STATE_F5DBC": ("abs32", "adlib_control", "initialize_voice_callbacks"),
    "FUNCTION_35684": ("rel32", "voice_support_35684", "voice_support_35684"),
    "VOICE_HELPER_35A80": ("rel32", "voice_support_35a80", "voice_support_35a80"),
    "WRITE_VOICE_ADDRESSES": ("rel32", "write_voice_addresses", "write_voice_addresses"),
    "UPDATE_VOICE_CONTROL": ("rel32", "update_voice_control", "update_voice_control"),
    "READ_PORT_WORD": ("rel32", "read_port_word", "voice_support_35c58"),
    "FUNCTION_360A4": ("rel32", "stop_voice_dma", "voice_support_360a4"),
    "CODE_2FD88": ("abs32", "stop_voice", "voice_operation_2fd88"),
    "VOICE_HELPER_3618C": ("rel32", "allocate_voice", "voice_support_3618c"),
    "VOICE_OPERATION_2FE50": ("rel32", "reset_voice_buffers", "voice_operation_2fe50"),
    "VOICE_OPERATION_3078C": ("rel32", "queue_voice_data", "voice_operation_3078c"),
    "VOICE_HELPER_362FC": ("rel32", "release_voice", "voice_support_362fc"),
    "VOICE_RECORDS": ("abs32", "voice_records", "initialize_voice_runtime"),
    "VOICE_RUNTIME_FLAG_0": ("abs32", "voice_runtime_flag_0", "initialize_voice_runtime"),
    "VOICE_COUNT": ("abs32", "voice_count", "initialize_voice_runtime"),
    "STATE_3328": ("abs32", "gf1_rates", "runtime_voice_music_fpu_data"),
    "VOICE_SELECT_PORT": ("abs32", "voice_page_port", "runtime_voice_music_fpu_data"),
    "VOICE_REGISTER_PORT": ("abs32", "voice_select_port", "runtime_voice_music_fpu_data"),
    "VOICE_DATA_PORT": ("abs32", "voice_data_port", "runtime_voice_music_fpu_data"),
    "STATE_32E8": ("abs32", "voice_address_port", "runtime_voice_music_fpu_data"),
    "VOICE_ENTER_CRITICAL": ("rel32", "increment_voice_critical_depth", "voice_support_35bfb"),
    "VOICE_LEAVE_CRITICAL": ("rel32", "leave_voice_critical", "voice_support_35c22"),
    "WRITE_PORT_BYTE": ("rel32", "write_port_byte", "write_port_byte"),
    "FUNCTION_25F7E": ("rel32", "write_port_word", "write_port_word"),
    "VOICE_IO_DELAY": ("rel32", "voice_io_delay", "voice_support_35b89"),
    "VOICE_OPERATION_2F990": ("rel32", "gf1_set_pan", "voice_operation_2f990"),
    "VOICE_OPERATION_2F9E8": ("rel32", "apply_volume", "voice_operation_2f9e8"),
    "VOICE_OPERATION_2FC68": ("rel32", "update_frequency", "voice_operation_2fc68"),
    "VOICE_OPERATION_2FD88": ("rel32", "stop_voice", "voice_operation_2fd88"),
    "ACTIVE_VOICE_COUNT": ("abs32", "dma_voice", "initialize_voice_runtime"),
    "FUNCTION_3608C": ("rel32", "voice_is_idle", "voice_support_3608c"),
    "VOICE_OPERATION_30448": ("rel32", "request_voice_data", "voice_operation_30448"),
    "VOICE_OPERATION_30150": ("rel32", "transfer_voice_buffer", "voice_operation_30150"),
    "VOICE_OPERATION_2FF04": ("rel32", "advance_voice", "voice_operation_2ff04"),
}


GF1_ENABLE_OPERANDS = gf1_voice_operands(
    ("VOICE_ENTER_CRITICAL", (13,)), ("FUNCTION_35684", (25,)), ("VOICE_LEAVE_CRITICAL", (36, 179)),
    ("STATE_32E6", (56, 96)), ("STATE_32EA", (71, 117)), ("STATE_F5DBC", (82, 111)),
    ("STATE_F5FAC", (128, 145, 163)), ("STATE_32D8", (139,)), ("STATE_32DA", (169,)),
    ("WRITE_PORT_BYTE", (61, 76, 101, 122, 155, 174)))
GF1_DISABLE_OPERANDS = gf1_voice_operands(
    ("VOICE_ENTER_CRITICAL", (8,)), ("FUNCTION_35684", (20,)), ("VOICE_LEAVE_CRITICAL", (94,)),
    ("STATE_F5DBC", (26, 44, 78)), ("STATE_F5FAC", (32, 50)), ("STATE_32E6", (63,)),
    ("STATE_32EA", (84,)), ("WRITE_PORT_BYTE", (68, 89)))


@dataclass(frozen=True)
class CodeDigest:
    """Validate real compiler output without storing its instructions here."""
    size: int
    digest: str

    def checked(self, data):
        if not isinstance(data, bytes) or len(data) != self.size or sha256(data).hexdigest() != self.digest:
            raise ValueError("Wrong Watcom CODE length or digest")
        return data


GF1_MODULES = {
    GF1_VIBRATO_TICK: (
        bytes.fromhex("9a0000007f0000008b0000008f0000005589e55351525657bb0000000031f6e90d010000f64313010f84"
                      "ff0000008b0380784700751c31c08a431d8d0cc50000000001c1803c4d0b000000000f84db0000008b53"
                      "0a31c0c1fa108a43170fafc231c98a4b1a31d2f7f189c18a43193c03772825ff0000002eff2485000000"
                      "008b430ac1f81029c889c1eb0ff7d9eb0b8b430ac1f81029c86bc8ff807b1800742d8b03807845007425"
                      "31d28a50458a43180fb6f829fa0fafd1fec88843188b0331c98a484589d0c1fa1ff7f989c131c089f266"
                      "a100000000e80000000031c0ba0100000066a100000000e80000000031d2668b530a31c001ca66a10000"
                      "000001d2e8000000008a7317fec68a4b1a88731738ce721931d28a531942b90400000089d0c1fa1ff7f9"
                      "c64317008853194683c32131c066a10000000039c60f82e3feffff31c08d65ec5f5e5a595b5dc38d4000"),
        gf1_voice_operands(
            ("MUSIC_CHANNELS", (25,)), ("STATE_F5B47", (71,)), ("STATE_32E4", (211,)),
            ("FUNCTION_23642", (216, 234)), ("STATE_32E6", (229,)), ("STATE_32E8", (250,)),
            ("FUNCTION_25F7E", (257,)), ("STATE_F5DA0", (309,))), "lot7p_do_note_vibrato_end_"),
    GF1_CALC_VIBRATO: (
        bytes.fromhex("5589e551565783ec188955e889da89c3c1e00501d8bb0000000001c389d0c1e00301d0b90000000001c0"
                      "01c10fb6710b8b0385f6740b31c08a410d0fb6790ceb100fb670470fb678468a404525ff0000008945ec"
                      "69c71e090000b96400000031d20588130000f7f189c18d3c850000000031d2b8e9b00000f7f731d28843"
                      "1ab8e9b00000f7f701c98d431a39ca0f97c281e2ff0000000010807b1a007504c6431a01b91500000089"
                      "f031d2f7f1bf0c00000031d289c1f7f78955e48d7901ba0c00000089f88955f031d2f775f0b80c000000"
                      "8955e08945f031d289c88b4df0f7f189c1b80c00000031d28945f089f8f775f08b55e48b149500000000"
                      "d3e28955dc8b55e088c18b049500000000bf15000000d3e031d289c189f0f7f78b45dc29c189c80fafc2"
                      "31d2f7f78b55dc01c231c0668b430a0fafd031c0c1ea0a668b430a29c289d0d1e88b55e86689430c85d2"
                      "740ec64317008a45ecc64319008843188d65f45f5e595dc3"),
        gf1_voice_operands(
            ("MUSIC_CHANNELS", (22,)), ("STATE_F5B3C", (36,)), ("STATE_30B0", (248, 265))), "lot7p_calculate_vibrato_end_"),
    GF1_NOTE_INIT: (
        bytes.fromhex("5589e5535152b40131d2882500000000882500000000b800000000eb2283c021c640f200c640f300c640"
                      "f440c640fb7f66c740f0ff00c640f90142c640f50083fa207cd9b80000000031d2eb3dc60000c6400164"
                      "66c740020004c7400600000000c6400b00c6400c00c6400d00c6400e00c6400f00c640100089d3c6400a"
                      "1083c012c1fb0442668958f283fa207cbeb90400000031d2b80000000066891500000000baff00ff00e8"
                      "00000000b800000000e80000000085c0750eb800000000e80000000085c07405b8080000008d65f45a59"
                      "5b5dc38d4000"),
        gf1_voice_operands(
            ("MUSIC_RUNTIME_ACTIVE", (12,)), ("MUSIC_RUNTIME_FLAG", (18,)),
            ("MUSIC_CHANNELS", (23,)), ("STATE_F5B3C", (69,)), ("STATE_F5D7C", (151,)),
            ("STATE_F5D80", (158,)), ("FUNCTION_23A30", (168,)), ("CODE_33424", (173,)),
            ("FUNCTION_3564C", (178,)), ("CODE_3338C", (187,)), ("FUNCTION_35614", (192,))), "lot7p_gf1_note_init_end_"),
    GF1_CHANNEL_BALANCE: (
        CodeDigest(164, "ab1c936e69df79870f4b0b64ae7e485b48424e01e930d82e5cb31925a62bdf68"),
        gf1_voice_operands(
            ("STATE_F5B46", (32, 54)), ("MUSIC_CHANNELS", (43,)), ("VOICE_ENTER_CRITICAL", (62,)),
            ("VOICE_SELECT_PORT", (88,)), ("WRITE_PORT_BYTE", (93, 111, 126)), ("VOICE_REGISTER_PORT", (106,)),
            ("VOICE_DATA_PORT", (121,)), ("VOICE_COUNT", (138,)), ("VOICE_LEAVE_CRITICAL", (147,))),
        "lot7p_balance_end_"),
    GF1_CALC_TREMOLO: (
        CodeDigest(296, "36d6e3c5585deaff3b4dfc8e315624cf41468df394981f079ee1d49dd87c65d4"),
        gf1_voice_operands(
            ("MUSIC_CHANNELS", (18,)), ("MUSIC_NOTE_RECORDS", (36,)), ("STATE_F5DA0", (190,))),
        "lot7p_tremolo_end_"),
    GF1_CHANGE_VOLUME: (
        CodeDigest(1080, "9e550a3cdbd9b998c9302a33ade7d9b8c3dd237771f4768451fcd8b11500c49a"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (18,)), ("MUSIC_CHANNELS", (30,)), ("STATE_F5B3C", (50,)),
            ("MUSIC_RUNTIME_FLAG", (67,)), ("STATE_3468", (81, 117)), ("STATE_F5D7A", (102, 138)),
            ("FUNCTION_3221C", (211,)), ("STATE_32E4", (221,)),
            ("FUNCTION_23642", (226, 253, 271, 294, 312, 795, 813, 831, 874, 892, 910, 928, 963,
                                981, 1016, 1034, 1057)),
            ("STATE_32E6", (245, 307, 790, 826, 869, 905, 955, 1011)),
            ("STATE_32EA", (266, 289, 808, 887, 923, 976, 1026, 1049)),
            ("FUNCTION_35B89", (276, 1039)), ("STATE_32E8", (320,)), ("FUNCTION_35C58", (325,)),
            ("VOICE_LEAVE_CRITICAL", (1062,))),
        "lot7p_voice_volume_end_"),
    GF1_CHANNEL_VOLUME: (
        CodeDigest(128, "8d45487fc3cf699b16a976a5001d8abc266502b8b246362708bc4f751ea2780f"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (43,)), ("MUSIC_CHANNELS", (57,)), ("STATE_F5B3D", (66,)),
            ("MUSIC_OPERATION_317A8", (91,)), ("STATE_F5DA0", (103,)), ("VOICE_LEAVE_CRITICAL", (112,))),
        "lot7p_channel_volume_end_"),
    GF1_SYNTH_VOLUME: (
        CodeDigest(168, "3fb3ecd726b560ace167c8805a01ddbaac1b7ad7c2c033916bc330fd9277166b"),
        gf1_voice_operands(
            ("MUSIC_RUNTIME_FLAG", (28,)), ("STATE_3468", (37,)), ("STATE_F5D7C", (65,)),
            ("VOICE_ENTER_CRITICAL", (73,)), ("MUSIC_CHANNELS", (78,)), ("STATE_F5B3C", (110,)),
            ("MUSIC_OPERATION_317A8", (132,)), ("STATE_F5DA0", (144,)), ("VOICE_LEAVE_CRITICAL", (153,))),
        "lot7p_synth_volume_end_"),
    GF1_SILENCE_PATCH: (
        CodeDigest(248, "71ba159c8b7b56a54a567d82ed3b9df027ca053fcfa5f2a3ea0d3dc2150345bc"),
        gf1_voice_operands(
            ("MUSIC_CHANNELS", (17, 131)), ("VOICE_ENTER_CRITICAL", (22,)),
            ("MUSIC_OPERATION_323FC", (104,)), ("VOICE_COUNT", (122, 223)),
            ("MUSIC_OPERATION_32630", (211,)), ("VOICE_LEAVE_CRITICAL", (232,))),
        "lot7p_silence_patch_notes_end_"),
    GF1_SET_VIBRATO: (
        CodeDigest(352, "1b6865c7c31cc851d3b798aca29bec54e187c6accba555a5d5c9113384249027"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (61,)), ("STATE_F5B3C", (78,)), ("MUSIC_CHANNELS", (107,)),
            ("STATE_F5D80", (226, 234, 257, 265)), ("MUSIC_OPERATION_3208C", (245,)),
            ("MUSIC_OPERATION_320A8", (272,)), ("MUSIC_OPERATION_320B4", (312,)),
            ("STATE_F5DA0", (324,)), ("VOICE_LEAVE_CRITICAL", (337,))), "lot7p_set_vibrato_end_"),
    GF1_PARAMETER: (
        CodeDigest(682, "3bba8de7f56ad017e45fd2861191394f5c929862453149cfa637e7696f71061e"),
        gf1_voice_operands(
            ("FUNCTION_31DDC", (239, 605)), ("STATE_3164", (254, 307, 349, 389, 574)),
            ("STATE_31A4", (268, 321, 362, 402, 560)), ("STATE_30E4", (292,)),
            ("STATE_3124", (335, 375, 415)), ("STATE_3224", (430, 501, 638)),
            ("STATE_31E4", (440, 491, 632)), ("FUNCTION_31BE0", (461, 522, 643)),
            ("FUNCTION_3395C", (476, 655)), ("MUSIC_OPERATION_33300", (546, 591)),
            ("FUNCTION_31C60", (622,)), ("FUNCTION_33A00", (670,))), None),
    GF1_MIDI_BEND: (
        CodeDigest(232, "07b82b567d114055e8da327c181753dff1b2ca8f548928bf63eac9015ef5e316"),
        gf1_voice_operands(
            ("STATE_30E4", (25,)), ("STATE_30B0", (154, 168)), ("FUNCTION_31C60", (220,))), None),
    GF1_BEND: (
        bytes.fromhex("5589e55351565783ec048945ec89d7669cfae800000000b90000000031f6e978000000f6411301746e8a"
                      "511d3a55ec756631d2668b51080fafd7c1fa0a6689510a8b11807a4700750980b80b00000000740f8b5d"
                      "ecba0100000089f0e80000000031c089f266a100000000e80000000031c0ba0100000066a100000000e8"
                      "0000000031d231c0668b510a66a10000000001d2e8000000004683c12131db668b1d000000008b55ec8d"
                      "04d50000000001d001c039de0f8269ffffff6689b802000000e800000000669d8d65f05f5e595b5dc38d"
                      "4000"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (19,)), ("MUSIC_CHANNELS", (24,)),
            ("STATE_F5B47", (75,)), ("MUSIC_OPERATION_320B4", (93,)),
            ("STATE_32E4", (103,)), ("FUNCTION_23642", (108, 126)), ("STATE_32E6", (121,)),
            ("STATE_32E8", (140,)), ("FUNCTION_25F7E", (147,)), ("STATE_F5DA0", (160,)),
            ("STATE_F5B3E", (189,)), ("VOICE_LEAVE_CRITICAL", (194,))), "lot7p_channel_pitch_bend_end_"),
    GF1_CALC_FC: (
        bytes.fromhex("5589e5515689c689d1669cfae80000000089d0c1e309d1f831d201d8f7f189c389f0c1e309d1e831d201"
                      "d8f7f689c3e800000000669d89d88d65f85e595dc390"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (13,)), ("VOICE_LEAVE_CRITICAL", (48,))), "lot7p_calculate_frequency_end_"),
    GF1_SCALE_NOTE: (
        bytes.fromhex("5589e5535131db668b5818668b401c29da25ffff00000fafd089d1c1fa0a01da81e1ff03000085d27d02"
                      "31d281fa800000007c07a1fc010000eb348b0495000000008b1c950400000083fa5f7c17c1f80529c30f"
                      "afd9c1fb0a01d8c1e0058d65f8595b5dc329c30fafcbc1f90a01c88d65f8595b5dc38bc0"),
        gf1_voice_operands(
            ("STATE_36E4", (53,)), ("STATE_34E8", (62,)), ("STATE_34EC", (69,))), "lot7p_scaled_frequency_end_"),
    GF1_STOP_NOTE_VOICE: (
        bytes.fromhex("5589e553515289c2669cfae80000000089d089c3c1e30501c381c3000000008a6313f6c4010f840a0100"
                      "0088e180e1f1884b1388cd31c080cd0c66a100000000886b13e80000000031c0ba0d00000066a1000000"
                      "00e80000000031c0ba0300000066a100000000e800000000e80000000031c0ba0300000066a100000000"
                      "e80000000031c0ba8900000066a100000000e80000000031c066a100000000e800000000c1e80883f805"
                      "0f868700000031c0ba0700000066a100000000c6431540e80000000031c0ba0500000066a100000000e8"
                      "0000000031c0ba0600000066a100000000e80000000031c0ba3f00000066a100000000e80000000031c0"
                      "ba0d00000066a100000000e80000000031c031d266a1000000008a5315e800000000e80000000031c031"
                      "d266a1000000008a5315e800000000e800000000669d8d65f45a595b5dc3"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (12,)), ("MUSIC_CHANNELS", (27,)),
            ("VOICE_SELECT_PORT", (60,)),
            ("WRITE_PORT_BYTE", (68, 86, 104, 127, 145, 192, 210, 228, 246, 264, 282, 305)),
            ("VOICE_REGISTER_PORT", (81, 140, 183, 223, 259)),
            ("VOICE_DATA_PORT", (99, 122, 205, 241, 274, 297)),
            ("VOICE_IO_DELAY", (109, 287)), ("STATE_32E8", (153,)),
            ("READ_PORT_WORD", (158,)), ("VOICE_LEAVE_CRITICAL", (310,))), None),
    GF1_VOICE_STATUS: (
        bytes.fromhex("5589e5535289c2c1e005bb0000000001d001c3669cfae800000000f6431301746f31c066a100000000e8"
                      "0000000031c0ba8d00000066a100000000e80000000031c066a100000000e800000000a803750ee80000"
                      "0000669db801000000eb3a31c0ba8000000066a100000000e80000000031c066a100000000e800000000"
                      "a803750ee800000000669db801000000eb09e800000000669d31c08d65f85a5b5dc3"),
        gf1_voice_operands(
            ("MUSIC_CHANNELS", (11,)), ("VOICE_ENTER_CRITICAL", (23,)),
            ("VOICE_SELECT_PORT", (37,)), ("WRITE_PORT_BYTE", (42, 60, 109)),
            ("VOICE_REGISTER_PORT", (55, 104)), ("VOICE_DATA_PORT", (68, 117)),
            ("FUNCTION_23650", (73, 122)), ("VOICE_LEAVE_CRITICAL", (82, 131, 145))), None),
    GF1_WAIT_NOTE_VOICE: (
        bytes.fromhex("5589e553515289c3669cfae80000000089d889c1c1e10501c181c100000000f64113010f84c400000031"
                      "c089da66a100000000e80000000031c0ba8d00000066a100000000e80000000031c066a100000000e800"
                      "000000a80374dd31c031d266a100000000e80000000031c0ba0300000066a100000000e800000000e800"
                      "00000031c0ba0300000066a100000000e800000000c641130089d8c641160030d2e80000000088149d00"
                      "00000088149d010000008b0180784700751c8a491d81e1ff0000008d1ccd0000000001cb803c5d0b0000"
                      "00007417668b1500000000664a668915000000007505e800000000e800000000669d8d65f45a595b5dc3"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (12,)), ("MUSIC_CHANNELS", (27,)),
            ("VOICE_SELECT_PORT", (47,)), ("WRITE_PORT_BYTE", (52, 70, 102, 120, 143)),
            ("VOICE_REGISTER_PORT", (65, 97)), ("VOICE_DATA_PORT", (78, 115, 138)),
            ("FUNCTION_23650", (83,)), ("VOICE_IO_DELAY", (125,)), ("FUNCTION_362FC", (160,)),
            ("STATE_F5ABC", (167,)), ("STATE_F5ABD", (174,)), ("STATE_F5B47", (207,)),
            ("STATE_F5D80", (217, 226)), ("FUNCTION_320A8", (233,)), ("VOICE_LEAVE_CRITICAL", (238,))), "lot7p_wait_note_voice_end_"),
    GF1_STOP_NOTE: (
        bytes.fromhex("5589e55351525689c1669cfae80000000031d28d1c55000000008b84cbfeffffffc1f81083f8ff7405e8"
                      "000000004283fa047cdf31d28d0455000000008b9cc8feffffffc1fb1083fbff741889d889dec1e005f6"
                      "84061300000001740789d8e8000000004283fa047ccce800000000669d8d65f05e5a595b5dc38bc0"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (13,)), ("STATE_F59BA", (29, 64)),
            ("MUSIC_OPERATION_323FC", (42,)), ("STATE_F55AF", (86,)),
            ("MUSIC_OPERATION_32630", (96,)), ("VOICE_LEAVE_CRITICAL", (107,))), "lot7p_stop_note_end_"),
    GF1_SUSTAIN: (
        bytes.fromhex("5589e5535189c1669cfa89cbe8000000008d04dd0000000001d801c085d2740980880000000001eb558a"
                      "b00000000080e6fe31db88b000000000eb368d049d000000003a88020000007526f6800000000001741d"
                      "80b80100000000741431d28a800100000088ca25ff000000e8000000004331c066a10000000039c372be"
                      "e800000000669d8d65f8595b5dc3"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (13,)), ("MUSIC_NOTE_RECORDS", (34, 43, 54)),
            ("STATE_F5ABE", (69,)), ("STATE_F5ABC", (77,)), ("STATE_F5ABD", (86, 97)),
            ("MUSIC_OPERATION_32DD0", (109,)), ("STATE_F5DA0", (118,)), ("VOICE_LEAVE_CRITICAL", (127,))), "lot7p_channel_sustain_end_"),
    GF1_VOLUME_HANDLER: (
        CodeDigest(1004, "3b16e990c5434aba396413107dfd529e75d50bc02a4b98463a983c673493d08d"),
        gf1_voice_operands(
            ("MUSIC_CHANNELS", (15,)),
            ("VOICE_SELECT_PORT", (43,)),
            ("WRITE_PORT_BYTE", (51, 69, 87, 110, 128, 273, 316, 342, 385, 425,
                                 443, 581, 644, 662, 680, 698, 716, 734, 770, 795, 901, 918, 936, 954, 977)),
            ("VOICE_REGISTER_PORT", (64, 123, 268, 311, 337, 380, 420, 576, 639, 675, 711, 757, 896, 931)),
            ("VOICE_DATA_PORT", (82, 105, 435, 458, 654, 690, 726, 790, 911, 946, 969)),
            ("VOICE_IO_DELAY", (92, 448, 959)),
            ("STATE_32E8", (136, 293, 362, 405, 589)),
            ("READ_PORT_WORD", (141, 594)),
            ("FUNCTION_25F7E", (298, 367, 410)),
            ("STATE_F5B4A", (556,))),
        "lot7p_note_volume_handler_end_"),
    GF1_NOTE_HANDLER: (
        bytes.fromhex("5589e553515289c389c1c1e10501c181c100000000f641130174718a511431c080e25f66a10000000088"
                      "511489dae80000000031c031d266a100000000e80000000031c031d266a1000000008a5114e800000000"
                      "e80000000031c031d266a1000000008a5114e800000000f6411308741480791b00740e89d8e800000000"
                      "89d8e800000000b801000000eb0231c08d65f45a595b5dc38bc0"),
        gf1_voice_operands(
            ("MUSIC_CHANNELS", (17,)), ("VOICE_SELECT_PORT", (37,)),
            ("WRITE_PORT_BYTE", (47, 62, 80, 103)), ("VOICE_REGISTER_PORT", (57,)),
            ("VOICE_DATA_PORT", (72, 95)), ("VOICE_IO_DELAY", (85,)),
            ("MUSIC_OPERATION_323FC", (122,)), ("MUSIC_OPERATION_32630", (129,))), "lot7p_note_voice_handler_end_"),
    GF1_FORGET_PATCH: (
        bytes.fromhex("5589e5535289c3b80000000031d283fa207c078d65f85a5b5dc33b58067507c74006000000004283c012"
                      "83fa207ceb8d65f85a5b5dc38bc0"),
        gf1_voice_operands(
            ("MUSIC_NOTE_RECORDS", (8,))), "lot7p_forget_patch_end_"),
    GF1_SILENCE_CHANNEL: (
        bytes.fromhex("5589e553515289c1669cfae800000000bb0000000031d2eb16f6431301740c3a4b1d750789d0e8000000"
                      "004283c32131c066a10000000039c272debb0000000031d2eb16f6431301740c3a4b1d750789d0e80000"
                      "00004283c32131c066a10000000039c272dee800000000669d8d65f45a595b5dc3"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (12,)), ("MUSIC_CHANNELS", (17, 60)),
            ("MUSIC_OPERATION_323FC", (39,)), ("VOICE_COUNT", (51, 94)),
            ("MUSIC_OPERATION_32630", (82,)), ("VOICE_LEAVE_CRITICAL", (103,))), None),
    GF1_NOTE_STATUS: (
        bytes.fromhex("5589e5535289c3669cfae80000000031d28d04dd000000008b9c50feffffffc1fb1083fbff740c89d0e8"
                      "000000006685c075064283fa047cd8e800000000669d83fa040f95c030e48d65f85a5b5dc390"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (11,)), ("STATE_F59BA", (27,)),
            ("MUSIC_OPERATION_32540", (42,)), ("VOICE_LEAVE_CRITICAL", (58,))), "lot7p_note_active_end_"),
    GF1_DISPATCH: (
        bytes.fromhex("5589e55351525657669cfa66a10000000066ff050000000031ff31f6e80000000089c385c07510668b0d"
                      "00000000f6c1040f8445020000f6c380750e66a100000000a8040f84b300000031c0ba4100000066a100"
                      "000000e80000000031c066a100000000e800000000a840750c668b1500000000f6c204743d668b0d0000"
                      "000080e1fb66890d00000000833d04000000007423b801000000ff150400000085c07514833d08000000"
                      "00740bb801000000ff150800000031c0ba4900000066a100000000e80000000031c066a100000000e800"
                      "000000a8407424833d0400000000741b31c0ff150400000085c0750f833d08000000007406ff15080000"
                      "00f6c304745531c0ba4500000066a100000000e80000000031c08b150000000066a10000000080e2fbe8"
                      "0000000031c08b150000000066a100000000e800000000833d1c000000007411ff151c00000085c07407"
                      "31c0a31c000000f6c308745631c0ba4500000066a100000000e80000000031c08b150000000066a10000"
                      "000080e2f7e80000000031c08b150000000066a100000000e800000000833d20000000007412ff152000"
                      "000085c0740831c9890d20000000f6c3600f8461fefffffa31c0ba8f00000066a100000000e800000000"
                      "31c066a100000000e80000000088c588e824c03cc00f8433feffff88e8bb01000000241f31d288c188c2"
                      "d3e3f6c580753885df740889d8f7d021c7eb2c833d0c00000000740c89d0ff150c00000085c07515833d"
                      "1000000000740e89d0ff151000000085c0740209dff6c540753685de7406f7d321deeb2c833d14000000"
                      "00740c89d0ff151400000085c07515833d1800000000740e89d0ff151800000085c0740209dee8000000"
                      "00e93fffffff66a10000000066ff0d00000000669d8d65ec5f5e5a595b5dc3"),
        gf1_voice_operands(
            ("VOICE_CRITICAL_DEPTH", (13, 20, 638, 645)),
            ("VOICE_PENDING_FLAGS", (42, 62, 112, 124, 134)),
            ("VOICE_REGISTER_PORT", (83, 191, 267, 357, 453)),
            ("VOICE_DATA_PORT", (96, 204, 286, 308, 376, 398, 466)),
            ("VOICE_CALLBACK_SLOT_0", (140, 154, 219, 230)),
            ("VOICE_CALLBACK_SLOT_1", (164, 178, 240, 249)),
            ("VOICE_RUNTIME_STATUS", (280, 302, 370, 392)), ("STATE_3318", (319, 328, 339)),
            ("STATE_331C", (409, 418, 430)), ("VOICE_CALLBACK_SLOT_2", (525, 536)),
            ("VOICE_CALLBACK_SLOT_3", (546, 557)), ("STATE_3310", (584, 595)), ("STATE_3314", (605, 616)),
            ("FUNCTION_357A4", (29, 627)),
            ("WRITE_PORT_BYTE", (88, 196, 272, 294, 313, 362, 384, 403, 458)),
            ("FUNCTION_23650", (101, 209, 471))), None),
    GF1_MIDI: (
        bytes.fromhex("5589e5535152669cfaff050000000031c066a100000000e80000000089c289c1a803744831c066a10000"
                      "0000e80000000089c3f6c201740f833d24000000007406ff1524000000f6c102742031c066a100000000"
                      "e800000000833d2800000000740a89c289d8ff1528000000ff0d00000000669d8d65f45a595b5dc3"),
        gf1_voice_operands(
            ("STATE_32F8", (11, 110)), ("STATE_32D6", (19,)), ("STATE_32E0", (40,)),
            ("STATE_3320", (58, 67)), ("STATE_32E2", (80,)), ("STATE_3324", (91, 104)),
            ("FUNCTION_23650", (24, 45, 85))), None),
    GF1_POLL: (
        bytes.fromhex("5589e5535231c0fa66a100000000e80000000089c28a1d000000003a1d00000000740424fc89c2f6c203"
                      "7405e80000000089d08d65f85a5b5dc38bc0"),
        gf1_voice_operands(
            ("STATE_32D6", (10,)), ("STATE_F5DAB", (23,)), ("STATE_F5DAC", (29,)),
            ("FUNCTION_23650", (15,)), ("FUNCTION_35728", (45,))), "lot7p_poll_voice_irq_end_"),
    GF1_SERVICE: (
        bytes.fromhex("601e060fa00fa889e5fce80000000030e4a00000000025ffff0000e80000000066833d00000000007413668b1d0000000080"
                      "cb0266891d00000000eb3466a10000000066ff05000000001e0766832500000000fde80000000066f70500000000020075e8"
                      "66a10000000066ff0d000000000fa90fa1071f61cf8d4000"),
        gf1_voice_operands(
            ("STATE_F5DAC", (18,)), ("STATE_F5DA4", (35, 63, 70, 102, 109)),
            ("STATE_F5DA2", (45, 55, 79, 92)), ("FUNCTION_25848", (11,)), ("FUNCTION_36F28", (28,)),
            ("FUNCTION_357E0", (85,))), "lot7p_gf1_irq_service_end_"),
    GF1_MIDI_SERVICE: (
        bytes.fromhex("601e060fa00fa889e5fce80000000030e4a00000000025ffff0000e800000000833d0000000000741366"
                      "8b150000000080ca0866891500000000eb3aa100000000ff05000000001e07668b1d0000000080e3f766"
                      "891d00000000e800000000668b0d00000000f6c10875dea100000000ff0d000000000fa90fa1071f61cf"),
        gf1_voice_operands(
            ("STATE_F5DAB", (18,)), ("STATE_36E8", (34, 61, 67, 108, 114)),
            ("STATE_F5DA2", (44, 54, 76, 86, 98)), ("FUNCTION_25848", (11,)), ("FUNCTION_36F28", (28,)),
            ("FUNCTION_35728", (91,))), None),
    GF1_CLEAR: (
        bytes.fromhex("5589e55231c0ba4100000066a100000000e80000000031c031d266a100000000e80000000031c0ba4500"
                      "000066a100000000e80000000031c031d266a100000000e80000000031c0ba4900000066a100000000e8"
                      "0000000031c031d266a100000000e80000000031c066a100000000e80000000031c0ba4100000066a100"
                      "000000e80000000031c066a100000000e80000000031c0ba4900000066a100000000e80000000031c066"
                      "a100000000e80000000031c0ba8f00000066a100000000e80000000031d231c066a10000000042e80000"
                      "000083fa207ced8d65fc5a5dc390"),
        gf1_voice_operands(
            ("VOICE_REGISTER_PORT", (13, 46, 79, 125, 156, 187)),
            ("VOICE_DATA_PORT", (28, 61, 94, 138, 169, 202)), ("STATE_32D6", (107,)),
            ("WRITE_PORT_BYTE", (18, 33, 51, 66, 84, 99, 130, 161, 192)),
            ("FUNCTION_23650", (112, 143, 174, 208))), "lot7p_clear_voice_interrupts_end_"),
    GF1_VECTORS: (
        bytes.fromhex("5589e553515689c6bb000000008cc9e80000000039d6740ebb000000008cc989d0e8000000008d65f45e"
                      "595b5dc38bc0"),
        gf1_voice_operands(
            ("CODE_37580", (9,)), ("CODE_375FC", (25,)), ("FUNCTION_36E0C", (16, 34))), "lot7p_install_voice_vectors_end_"),
    GF1_INIT: (
        bytes.fromhex("5589e5565783ec048b7d0c89c68855f4669cfa89f0e80000000089c285c07409669d89d0e97d000000e8"
                      "00000000e80000000031c08a45f480b800000000007510669db8020000008d65f85f5e5dc20800a20000"
                      "000031c088d880b800000000007510669db8020000008d65f85f5e5dc20800881d000000008a4508880d"
                      "0000000031d2a2000000008a150000000031c0a000000000e80000000089f8e800000000669d31c08d65"
                      "f85f5e5dc2080090"),
        gf1_voice_operands(
            ("STATE_32AC", (58, 92)), ("STATE_F5DAC", (82, 146)), ("STATE_F5DAB", (117, 139)),
            ("STATE_F5DA9", (126,)), ("STATE_F5DAA", (133,)), ("FUNCTION_35B9D", (22,)),
            ("FUNCTION_35BE8", (42,)), ("FUNCTION_35530", (47,)), ("FUNCTION_34020", (151,)),
            ("FUNCTION_34580", (158,))), "lot7p_initialize_voice_card_end_"),
    GF1_DOWN: (
        bytes.fromhex("5589e55352669cfae80000000031db663b1d00000000720731dbe96501000031c031d266a10000000066"
                      "89dae80000000031c0ba0d00000066a100000000e80000000031c0ba0300000066a100000000e8000000"
                      "00e80000000031c0ba0300000066a100000000e800000000e80000000031c0ba8900000066a100000000"
                      "e80000000031c066a100000000e800000000c1e80883f805766c31c0ba0700000066a100000000e80000"
                      "000031c0ba0500000066a100000000e80000000031c0ba0600000066a100000000e80000000031c0ba01"
                      "00000066a100000000e80000000031c0ba0d00000066a100000000e80000000031c0ba4000000066a100"
                      "000000e80000000043663b1d000000000f820dffffff31dbeb6e31c031d266a1000000006689dae80000"
                      "000031c0ba8d00000066a100000000e80000000031c066a100000000e800000000a80374dd31c031d266"
                      "a100000000e80000000031c0ba0300000066a100000000e800000000e80000000031c0ba0300000066a1"
                      "0000000043e800000000663b1d000000007289e800000000669d8d65f85a5b5dc390"),
        gf1_voice_operands(
            ("VOICE_COUNT", (18, 264, 391)), ("VOICE_SELECT_PORT", (37, 284)),
            ("VOICE_REGISTER_PORT", (58, 122, 161, 197, 233, 305, 337)),
            ("VOICE_DATA_PORT", (76, 99, 179, 215, 251, 318, 355, 378)), ("STATE_32E8", (135,)),
            ("VOICE_ENTER_CRITICAL", (9,)),
            ("WRITE_PORT_BYTE", (45, 63, 81, 104, 127, 166, 184, 202, 220, 238, 256, 292, 310, 342, 360, 384)),
            ("VOICE_IO_DELAY", (86, 109, 365)), ("READ_PORT_WORD", (140,)), ("FUNCTION_23650", (323,)),
            ("VOICE_LEAVE_CRITICAL", (398,))), "lot7p_ramp_down_voices_end_"),
    GF1_LOAD: (
        bytes.fromhex("5589e55351525689c68b150000000085d274108d5a0131c0891d00000000e9bf00000031d26689150000"
                      "0000669cfa31c0668b4602e80000000085c07510669db80a0000008d65f05e5a595b5dc3c60500000000"
                      "0331d28a150000000031c0668b460231c9e80000000031c031db668b068a4e075031c08a5e058a460631"
                      "d25031c08a5604668b4602e80000000089c285c0740d669d89d08d65f05e5a595b5dc3e800000000668b"
                      "1d0000000080cb0166891d00000000ff0500000000669de80000000085c0751a802500000000fd31d28a"
                      "1500000000668b4602e80000000031c08d65f05e5a595b5dc390"),
        gf1_voice_operands(
            ("STATE_32A8", (11, 26, 185)), ("STATE_F5DA2", (40, 169, 179)),
            ("STATE_F5DA8", (80, 89, 202, 211)), ("FUNCTION_37680", (54,)),
            ("WRITE_PORT_BYTE", (102, 220)), ("FUNCTION_34050", (138,)), ("FUNCTION_343EC", (162,)),
            ("FUNCTION_376E0", (192,))), "lot7p_load_voice_driver_end_"),
    GF1_UNLOAD: (
        bytes.fromhex("5589e55352668b1500000000f6c2017507b805000000eb438b15000000004a8915000000007532669cfa"
                      "e800000000e8000000008a150000000031c0a000000000e800000000669d668b1d0000000080e3fe6689"
                      "1d0000000031c08d65f85a5b5dc38bc0"),
        gf1_voice_operands(
            ("STATE_F5DA2", (8, 75, 85)), ("STATE_32A8", (26, 33)), ("STATE_F5DAB", (54,)),
            ("STATE_F5DAC", (61,)), ("FUNCTION_34100", (43,)), ("FUNCTION_33F20", (48,)),
            ("FUNCTION_34000", (66,))), "lot7p_unload_voice_driver_end_"),
    GF1_INTERFACE: (
        bytes.fromhex("5589e553515231db8a1d000000008abb00000000a0000000003a0500000000750580cf40eb1231c0a000"
                      "0000008a8000000000c0e00308c731c0a0000000008a15000000008a980000000038d0750580cb40eb0f"
                      "31c088d08a8000000000c0e00308c3669cfa31c0ba0500000066a100000000e80000000031d28a150000"
                      "000031c066a100000000e80000000031c031d266a100000000e80000000031c031d266a100000000e800"
                      "00000031d28a150000000031c066a100000000e80000000088d831d20c8088c231c066a100000000e800"
                      "000000a0000000000c4031d288c231c031c966a10000000088f9e80000000031c089ca66a100000000e8"
                      "0000000031d28a150000000031c066a100000000e80000000031c031d266a10000000088dae800000000"
                      "a0000000000c4031d288c231c066a100000000e80000000031c089ca66a100000000e80000000031c031"
                      "d266a100000000e800000000800d000000000831d28a150000000031c066a100000000e80000000031c0"
                      "31d266a100000000e800000000669d8d65f45a595b5dc38d4000"),
        gf1_voice_operands(
            ("STATE_F5DAC", (10, 21)), ("STATE_32AC", (16, 47)), ("STATE_F5DAB", (27, 41)),
            ("STATE_F5DA9", (59,)), ("STATE_F5DAA", (65,)), ("STATE_32EE", (71, 90)),
            ("STATE_32DE", (111, 162, 339, 382)), ("STATE_F5DA8", (124, 175, 214, 260, 295, 350, 359)),
            ("STATE_32D4", (132, 183, 230, 268, 309, 367)), ("STATE_32DC", (147, 204, 247, 283, 324)),
            ("WRITE_PORT_BYTE", (116, 137, 152, 167, 188, 209, 237, 252, 273, 290, 314, 329, 344, 372, 387))), "lot7p_set_voice_interface_end_"),
    GF1_RESET: (
        bytes.fromhex("5589e553515289c383f80e7d05bb0e00000083fb207e05bb20000000ba20000000669cfa668915000000"
                      "0031c0ba4c00000066a100000000e80000000031c031d266a100000000e800000000e800000000e80000"
                      "000031c0ba4c00000066a100000000e80000000031c0ba0100000066a100000000e800000000e8000000"
                      "00e80000000031c0ba0e00000066a100000000e800000000a000000000fec831d20cc088c231c066a100"
                      "00000031c9e800000000e800000000e9df01000031c031d266a1000000006689cae80000000031c031d2"
                      "66a100000000e80000000031c0ba0300000066a100000000e800000000e80000000031c0ba0300000066"
                      "a100000000e80000000031c0ba0d00000066a100000000e80000000031c0ba0300000066a100000000e8"
                      "00000000e80000000031c0ba0300000066a100000000e80000000031c0ba0200000066a100000000e800"
                      "00000031c031d266a100000000e80000000031c0ba0300000066a100000000e80000000031c031d266a1"
                      "00000000e80000000031c0ba0400000066a100000000e80000000031c031d266a100000000e800000000"
                      "31c0ba0500000066a100000000e80000000031c031d266a100000000e80000000031c0ba0600000066a1"
                      "00000000e80000000031c0ba3f00000066a100000000e80000000031c0ba0700000066a100000000e800"
                      "00000031c0ba0500000066a100000000e80000000031c0ba0800000066a100000000e80000000031c0ba"
                      "fb00000066a100000000e80000000031c0ba0900000066a100000000e80000000031c0ba0005000066a1"
                      "00000000e80000000031c0ba0a00000066a100000000e80000000031c031d266a100000000e800000000"
                      "31c0ba0b00000066a100000000e80000000031c0ba0060000066a10000000041e800000000663b0d0000"
                      "00000f8214feffffe80000000066891d0000000031c0ba0e00000066a100000000e800000000a0000000"
                      "00fec831d20cc088c231c066a100000000e800000000e80000000031c0ba4c00000066a100000000e800"
                      "00000031c0ba0700000066a100000000e800000000e800000000e800000000669d8d65f45a595b5dc3"),
        gf1_voice_operands(
            ("VOICE_COUNT", (39, 151, 670, 688, 711)),
            ("VOICE_REGISTER_PORT", (52, 95, 141, 212, 271, 330, 363, 396, 429, 462, 498, 534, 570, 606, 639, 701, 750)),
            ("VOICE_DATA_PORT", (67, 113, 167, 230, 253, 289, 312, 480, 516, 552, 727, 768)),
            ("VOICE_SELECT_PORT", (194,)), ("STATE_32E8", (345, 378, 411, 444, 588, 621, 657)),
            ("WRITE_PORT_BYTE", (57, 72, 100, 118, 146, 174, 202, 217, 235, 258, 276, 294, 317, 335, 368, 401, 434, 467, 485, 503, 521, 539, 557, 575, 611, 644, 706, 732, 755, 773)),
            ("VOICE_IO_DELAY", (77, 82, 123, 128, 240, 299, 778, 783)),
            ("FUNCTION_33F20", (179, 681, 737)), ("FUNCTION_25F7E", (350, 383, 416, 449, 593, 626, 663))), None),
    GF1_XFER_SETUP: (
        bytes.fromhex("5589e55689c66631c6c1ee106689350200000066a3000000008915040000008b450866a30100000031d2"
                      "89150800000089150c00000088ca8a650880ca04f6c4017442f6c1047514803d0000000004720b89d8e8"
                      "0000000088d189c331c0ba4200000066a100000000c1eb04e80000000031c031d266a1000000006689da"
                      "e800000000eb12803d0000000004720989d8e80000000088d180c921880d0000000031c0668b4508e800"
                      "0000008d65fc5e5dc2040090"),
        gf1_voice_operands(
            ("STATE_F5DCE", (15,)), ("STATE_F5DCC", (21,)), ("STATE_F5DD0", (27,)),
            ("STATE_F5DDD", (36,)), ("STATE_F5DD4", (44,)), ("STATE_F5DD8", (50,)),
            ("STATE_F5DA9", (74,)), ("FUNCTION_35A80", (84, 145)), ("VOICE_REGISTER_PORT", (101,)),
            ("WRITE_PORT_BYTE", (109,)), ("STATE_32E8", (119,)), ("FUNCTION_25F7E", (127,)),
            ("STATE_F5DAA", (135,)), ("STATE_F5DDC", (156,)), ("FUNCTION_35EE4", (167,))), "lot7p_start_dram_transfer_end_"),
    GF1_XFER_START: (
        bytes.fromhex("5589e5565783ec148945ec89d6895df0884df4669cfae800000000833d00000000007411e80000000066"
                      "9db807000000e9d8000000c70500000000010000008b45ec8b40048b7dec8945e48a65088b3ff6c4010f"
                      "8492000000803d00000000047234f645e401742ef645f001752885f674118b55f089f331c989f88a4df4"
                      "e800000000668b150000000080ca0466891500000000eb6e8b45f030e4241f6685c07444b92000000029"
                      "c189c831c96689c139f1760289f031c98a4df425ffff00008b55f08945e889c389f8e8000000008b45e8"
                      "8b4df08b55e401c129c601c201c7894df08955e483fe2072838b5df031c089f2668b450831c9508a4df4"
                      "8b45e4e800000000e800000000669d31c08d65f85f5e5dc204008bc0"),
        gf1_voice_operands(
            ("FUNCTION_35BFB", (23,)), ("STATE_336C", (29, 55)), ("FUNCTION_35C22", (37, 261)),
            ("STATE_F5DA9", (91,)), ("FUNCTION_3646C", (127, 203)), ("VOICE_PENDING_FLAGS", (134, 144)),
            ("FUNCTION_35D18", (256,))), "lot7p_transfer_voice_data_end_"),
    GF1_XFER_NEXT: (
        bytes.fromhex("5589e55351525689c2833d0000000000750731c0e90a010000a10800000001050c0000008b3504000000"
                      "85f6751189350000000031c08d65f05e5a595b5dc331f6668b3500000000b80000010029f089c63b3504"
                      "00000076068b3504000000893508000000669cfaf6c201744231c066a10000000031c9668b0d02000000"
                      "50f60500000000027407b844000000eb05b84800000031db6689c38b150800000031c0e80000000031c0"
                      "ba41000000eb2e31c066a10000000031c9668b0d02000000508b1508000000bb44000000b801000000e8"
                      "0000000031c0ba4900000066a100000000e80000000031d28a150000000031c066a100000000e8000000"
                      "00e800000000669d2935040000006601350000000066a10200000066ff0502000000b8010000008d65f0"
                      "5e5a595b5dc3"),
        gf1_voice_operands(
            ("STATE_336C", (11, 48)), ("STATE_F5DD4", (26, 97, 155, 195)), ("STATE_F5DD8", (32,)),
            ("STATE_F5DD0", (38, 83, 91, 262)), ("STATE_F5DCC", (68, 113, 179, 269)),
            ("STATE_F5DCE", (122, 188, 275, 282)), ("STATE_F5DDC", (129, 236)),
            ("FUNCTION_36BAC", (162, 210)), ("VOICE_REGISTER_PORT", (223,)),
            ("WRITE_PORT_BYTE", (228, 249)), ("VOICE_DATA_PORT", (244,)), ("FUNCTION_35B89", (254,))), None),
    GF1_DMA_COUNT: (
        bytes.fromhex("5589e553515289c3c1e00401d8bb0000000001c3669cfa31c0668b430d31d2e80000000031c0668b4307"
                      "e80000000089c131c0668b4307e80000000089c2669d81e2ff00000031c0c1e20888c801d04025ffff00"
                      "0066837b0f04720201c08d65f45a595b5dc38bc0"),
        gf1_voice_operands(
            ("STATE_F5F7C", (14,)), ("WRITE_PORT_BYTE", (32,)), ("READ_PORT_BYTE", (43, 56))), None),
    GF1_PATCH_READ: (
        bytes.fromhex("5589e5515683ec0489c689d08d55f45231d28cd96689da89c389f0e80000000066a3000000008b45f48d"
                      "65f85e595dc3"),
        gf1_voice_operands(
            ("FUNCTION_3AE04", (28,)), ("PATCH_FILE_ERROR", (34,))), None),
    GF1_IRQ_SET: (
        bytes.fromhex("5589e552565783ec048945f089df8b5df031f6669cfa668b34dd0000000089f0e800000000668914dd06"
                      "0000008904dd0200000089fb89f0e8000000008a4df0b30180e107d2e38b55f0f6d383fa077f1cb82100"
                      "0000e80000000031d225ff00000088da21c2b821000000eb1ab8a1000000e80000000031d225ff000000"
                      "88da21c2b8a1000000e800000000669d8d65f45f5e5a5dc38bc0"),
        gf1_voice_operands(
            ("STATE_33E2", (26,)), ("FUNCTION_36E00", (33,)), ("STATE_33E8", (41,)),
            ("STATE_33E4", (48,)), ("FUNCTION_36DF4", (57,)), ("READ_PORT_BYTE", (87, 115)),
            ("WRITE_PORT_BYTE", (136,))), None),
    GF1_IRQ_REMOVE: (
        bytes.fromhex("5589e553515289c3669cfa83fb02744b88d9b00180e107d2e088c183fb077f1cb821000000e800000000"
                      "31d225ff00000088ca09c2b821000000eb1ab8a1000000e80000000031d225ff00000088ca09c2b8a100"
                      "0000e80000000031c0668b0cdd06000000668b04dd000000008b1cdd02000000e800000000669d8d65f4"
                      "5a595b5dc390"),
        gf1_voice_operands(
            ("READ_PORT_BYTE", (38, 66)), ("WRITE_PORT_BYTE", (87,)), ("STATE_33E8", (97,)),
            ("STATE_33E2", (105,)), ("STATE_33E4", (112,)), ("FUNCTION_36DF4", (117,))), None),
    GF1_UPLOAD: (
        bytes.fromhex("5589e55683ec1089c688c888cc80e44089d18865f8c1ea1030e48855ec8865f0a8807404b080eb0230c0"
                      "8845f4669cfae80000000085db0f848e00000031c0ba4400000066a100000000e80000000031d231c08a"
                      "55ec66a100000000e800000000fe45ec31c0ba4300000066a100000000e80000000031c031d266a10000"
                      "00006689ca46e8000000008a46ff8a55f88a65f44130c484d2740e807df000740288e08075f001eb0288"
                      "e031d288c231c066a100000000e8000000004b0f8474ffffff6685c9759ee96affffffe800000000669d"
                      "8d65fc5e5dc3"),
        gf1_voice_operands(
            ("FUNCTION_35BFB", (49,)), ("VOICE_REGISTER_PORT", (70, 109)),
            ("WRITE_PORT_BYTE", (75, 93, 114, 182)), ("VOICE_DATA_PORT", (88,)), ("STATE_32E8", (124,)),
            ("FUNCTION_25F7E", (133,)), ("STATE_32EC", (177,)), ("FUNCTION_35C22", (204,))), None),
    GF1_MEM_INIT: (
        bytes.fromhex("5589e5535152565783ec10c605000000000131d231db6689150000000089dec1e61289f0e80000000084"
                      "c07443b801000000ba0000040088d98955dcd3e030d2668b0d000000008855ea09c18d55dc66890d0000"
                      "0000b9ffffffff89f089cf894de031cf894de466897de8e8000000004383fb047ca766833d0000000000"
                      "7507b806000000eb1ab81e00000031d2e800000000b81f00000031d2e80000000031c08d65ec5f5e5a59"
                      "5b5dc390"),
        gf1_voice_operands(
            ("STATE_3374", (13,)), ("STATE_F558C", (25, 67, 82, 121)), ("VOICE_HELPER_36544", (37,)),
            ("VOICE_OPERATION_309F0", (108,)), ("VOICE_HELPER_363EC", (143, 155))), None),
    GF1_MEM_ALLOC: (
        bytes.fromhex("5589e5535152565783ec2489c68d701f669cfae80000000031d281e6e0ffff008955e883c6208a4de831"
                      "d2b801000000668b1500000000d3e085c20f84cd0000008b5de8c1e31283fbff0f84be0000008d55c889"
                      "d8e8000000008a65d6f6c4010f85a00000008b4dc839ce0f879500000088e280ca018855d689ca29f283"
                      "fa4073198d55c889d8e800000000e800000000669d8d4320e98c0000008b45cc895de08955d831d28945"
                      "dc668955e48d043330f68945cc8875e689d88d55c88975c8e8000000008d55d88b45cce8000000008b75"
                      "dc83feff741a8d55d889f0e8000000008b45cc8d55d88945e089f0e800000000e800000000669d8d4320"
                      "8d65ec5f5e5a595b5dc38b5dcce939ffffff8b7de847897de883ff040f8c08ffffffe800000000669d31"
                      "c08d65ec5f5e5a595b5dc38d4000"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (20,)), ("STATE_F558C", (51,)), ("VOICE_OPERATION_30A2C", (86, 222)),
            ("VOICE_OPERATION_309F0", (136, 193, 204, 238)), ("VOICE_LEAVE_CRITICAL", (141, 243, 287))), None),
    GF1_MEM_FREE: (
        bytes.fromhex("5589e55351525783ec3089c38d58e08d55e0669cfae80000000089d8e800000000837de8ff74548d55c0"
                      "8b45e8e800000000f645ce0175438b45e08b4dc08b5de801c18b45e4894dc08945c483f8ff74168d55d0"
                      "e8000000008d55d08b45c4895dd8e8000000008d55c089d8e8000000008d55e089d8e8000000008b7de4"
                      "83ffff743c8d55d089f8e800000000f645de01752c8b45d08b55e001c28b45d48955e08945e483f8ff74"
                      "168d55d0e8000000008d55d08b45e4895dd8e8000000008a75ee80e6fe89d88875ee8d55e0e800000000"
                      "e800000000669d8d65f05f5a595b5dc38bc0"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (22,)), ("VOICE_OPERATION_30A2C", (29, 46, 85, 119, 137, 173)),
            ("VOICE_OPERATION_309F0", (99, 109, 187, 206)), ("VOICE_LEAVE_CRITICAL", (211,))), None),
    GF1_MEM_AVAIL: (
        bytes.fromhex("5589e55351525683ec10669cfae80000000031f631dbb80100000031d288d9668b1500000000d3e085c2"
                      "742089d8c1e01283f8ff74168d55e0e800000000f645ee0175030375e08b45e4ebe54383fb047cc4e800"
                      "000000669d89f08d65f05e5a595b5dc3"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (14,)), ("STATE_F558C", (34,)), ("VOICE_OPERATION_30A2C", (58,)),
            ("VOICE_LEAVE_CRITICAL", (83,))), None),
    GF1_MEM_LARGEST: (
        bytes.fromhex("5589e55351525683ec10669cfae80000000031f631dbb80100000031d288d9668b1500000000d3e085c2"
                      "742689d8c1e01283f8ff741c8d55e0e800000000f645ee0175098b55e039d6730289d68b45e4ebdf4383"
                      "fb047cbee800000000669d83fe2076058d46e0eb0231c08d65f05e5a595b5dc3"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (14,)), ("STATE_F558C", (34,)), ("VOICE_OPERATION_30A2C", (58,)),
            ("VOICE_LEAVE_CRITICAL", (89,))), None),
    GF1_DMA_CONFIG: (
        bytes.fromhex("5589e553515689c3c1e00401d805000000006689500f89d330f780e30383fa037f2366c740090a0066c7"
                      "400b0b0066c7400d0c0089d901d966894805668b480580c901eb2666c74009d40066c7400bd60066c740"
                      "0dd80089d9c1e10289ce81cec00000006689700580c9c26689480788580180cb0488188a145500000000"
                      "8850028d65f45e595b5dc38d4000"),
        gf1_voice_operands(("STATE_F5F7C", (14,)), ("STATE_33D0", (122,))), None),
    GF1_DMA_PROGRAM: (
        bytes.fromhex("5589e55683ec0c89de66894df089c3c1e30401c381c300000000668b430f30e4240309c666837b0f0472"
                      "34f6c20174014283ea0289d0d1e88845f831c0c1ea09668b450888d589c2c1f809d1fa88c18a65f08855"
                      "f4f6c401742380c980eb1e88d0fec88845f88a45084a8845f431c0c1ea08668b450888d5c1f80888c131"
                      "d2669cfa8a1331c0668b4309e80000000031d231c06689f2668b430be80000000031c0668b430d31d2e8"
                      "0000000031d231c08a55f4668b4305e80000000031d231c088ca668b4305e80000000031d231c0668b55"
                      "f08a4302e80000000031c0668b430d31d2e80000000031d231c08a55f8668b4307e80000000031d231c0"
                      "88ea668b4307e80000000031d28a530131c0668b4309e800000000669d8d65fc5e5dc204008d4000"),
        gf1_voice_operands(("STATE_F5F7C", (22,)),
                           ("WRITE_PORT_BYTE", (139, 155, 168, 184, 199, 215, 228, 244, 259, 275))), None),
    GF1_DMA_MASK: (
        bytes.fromhex("5589e55289c2c1e00401d0050000000031d28a10668b400925ffff0000e8000000008d65fc5a5dc3"),
        gf1_voice_operands(("STATE_F5F7C", (12,)), ("WRITE_PORT_BYTE", (30,))), None),
    GF1_DMA_WAIT: (
        bytes.fromhex("5589e5535152669cfabac0d40100833d000000000074444a744131c0fa66a100000000e800000000a880"
                      "750c668b1d00000000f6c3047406e800000000fa668b0d00000000f6c102740a66832500000000fdebe4"
                      "e800000000ebb3669d833d0000000000740b85d27507b809000000eb0231c08d65f45a595b5dc390"),
        gf1_voice_operands(("STATE_336C", (16, 95)), ("STATE_32D6", (31,)),
                           ("FUNCTION_23650", (36,)), ("VOICE_PENDING_FLAGS", (47, 65, 77)),
                           ("FUNCTION_357E0", (57,)), ("FUNCTION_35B89", (85,))), "lot7p_wait_voice_dma_end_"),
    GF1_CONFIG: (
        bytes.fromhex("5589e553515289c1a100000000e800000000a30000000085c00f84d9000000bb10000000ba00000000e8"
                      "0000000066894102a10000000080382c750640a300000000bb0a000000ba00000000a100000000e80000"
                      "0000884107a10000000080382c750640a300000000bb0a000000ba00000000a100000000e80000000088"
                      "4106a10000000080382c750640a300000000bb0a000000ba00000000a100000000e800000000884104a1"
                      "0000000080382c750640a300000000bb0a000000ba00000000a100000000e800000000668b5102884105"
                      "6685d2741f80790600741980790700741380790400740d807905007407b801000000eb0231c08d65f45a"
                      "595b5dc3"),
        gf1_voice_operands(
            ("STATE_32A4", (9,)), ("FUNCTION_2F3C3", (14,)),
            ("STATE_F5D84", (19, 37, 51, 62, 72, 77, 90, 101, 111, 116, 129, 140, 150, 155, 168, 179, 189, 194)),
            ("FUNCTION_37528", (42, 82, 121, 160, 199))), None),
    GF1_PIC: (
        bytes.fromhex("5589e552663d0700760fba20000000b8a0000000e800000000ba2000000089d0e8000000008d65fc5a5d"
                      "c3"),
        gf1_voice_operands(
            ("WRITE_PORT_BYTE", (21, 33))), None),
    GF1_VOICE_INIT: (
        bytes.fromhex("5589e55352b40131d288250000000089150000000031d2eb1f31db6689d38d049d0000000029d831db89"
                      "1c850000000042891c8504000000663b150000000072d831c08d65f85a5b5dc38bc0"),
        gf1_voice_operands(
            ("STATE_36EE", (11,)), ("STATE_F5F6C", (17,)), ("STATE_F5DEC", (44,)),
            ("STATE_F5DF0", (52,)), ("STATE_F5DA0", (59,))), "lot7p_gf1_voice_init_end_"),
    GF1_DMA_STOP: (
        bytes.fromhex("5589e55352669cfa833d00000000000f847700000031db891d00000000668b1501000000f6c201740431"
                      "c0eb05b801000000e800000000802500000000de31c0ba4100000066a100000000e80000000031d28a15"
                      "0000000031c066a100000000e80000000031c0ba4900000066a100000000e80000000031d28a15000000"
                      "0031c066a100000000e800000000669d8d65f85a5b5dc3"),
        gf1_voice_operands(
            ("STATE_336C", (10, 25)), ("STATE_F5DDD", (32,)), ("FUNCTION_36CD0", (51,)),
            ("STATE_F5DDC", (57, 84, 123)), ("VOICE_REGISTER_PORT", (71, 110)),
            ("WRITE_PORT_BYTE", (76, 97, 115, 136)), ("VOICE_DATA_PORT", (92, 131))), None),
    GF1_WAVE: (
        bytes.fromhex("5589e553515289c3669cfae8000000008a63488b4b14f6c401740b89c8e80000000089c2eb0289ca89d0"
                      "30f4c1ea0781e2ff1f000066895320247f8b13c1e00901d18a53486689431ef6c201740b89c8e8000000"
                      "0089c2eb0289ca89d030f4247fc1e0096689432289d0c1e80725ff1f0000668943248a4334240f30e466"
                      "8b5322c1e00509c2668953228b4b048b43148a734801c8f6c6017405e80000000089c289d030f4247fc1"
                      "e009668943268a4334c1ea0724f081e2ff1f000030e4668b4b2601c06689532809c166894b268a4b488b"
                      "4314f6c10174118b533083ea0201d0e80000000089c2eb060343308d50ff89d030f4247fc1ea07c1e009"
                      "81e2ff1f00006689432a6689532c31c066a100000000668b04450000000089c231c931c081e2ffff0000"
                      "668b431ac1e209d1f8668b4b1a01d031d2f7f16689432ee800000000669d31c08d65f45a595b5dc3"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (12,)), ("FUNCTION_35A80", (30, 81, 155, 226)),
            ("STATE_F5DA0", (270,)), ("STATE_3328", (278,)), ("VOICE_LEAVE_CRITICAL", (318,))), None),
    GF1_TIMER_INIT: (
        bytes.fromhex("5589e552b40131d288250000000089150000000030d231c08815000000008d65fc5a5dc3"),
        gf1_voice_operands(
            ("STATE_37D0", (10,)), ("STATE_F5FAC", (16,)), ("STATE_F5DBC", (26,))), None),
    GF1_TIMER_ON2: (
        bytes.fromhex("5589e5535189c389d1669cfae800000000b80200000089dae80000000089c385c0740ee800000000669d"
                      "89d8e98a000000ba4700000066a100000000e80000000031c089ca66a100000000e800000000800d0000"
                      "00000831c0ba4500000066a100000000e80000000031d231c08a150000000066a100000000e800000000"
                      "8a150000000031c080ca0266a100000000881500000000ba04000000e80000000031c08b150000000066"
                      "a100000000e800000000e800000000669d31c08d65f8595b5dc38bc0"),
        GF1_ENABLE_OPERANDS, None),
    GF1_TIMER_ON1: (
        bytes.fromhex("5589e5535189c389d1669cfae800000000b80100000089dae80000000089c385c0740ee800000000669d"
                      "89d8e98a000000ba4600000066a100000000e80000000031c089ca66a100000000e800000000800d0000"
                      "00000431c0ba4500000066a100000000e80000000031d231c08a150000000066a100000000e800000000"
                      "8a150000000031c080ca0166a100000000881500000000ba04000000e80000000031c08b150000000066"
                      "a100000000e800000000e800000000669d31c08d65f8595b5dc38bc0"),
        GF1_ENABLE_OPERANDS, None),
    GF1_TIMER_OFF1: (
        bytes.fromhex("5589e552669cfae800000000b80100000031d2e8000000008a25000000008a150000000080e4fb80e2fe"
                      "88250000000088150000000031c0ba4500000066a100000000e80000000031d231c08a150000000066a1"
                      "00000000e800000000e800000000669d8d65fc5a5dc38bc0"),
        GF1_DISABLE_OPERANDS, None),
    GF1_TIMER_OFF2: (
        bytes.fromhex("5589e552669cfae800000000b80200000031d2e8000000008a25000000008a150000000080e4f780e2fd"
                      "88250000000088150000000031c0ba4500000066a100000000e80000000031d231c08a150000000066a1"
                      "00000000e800000000e800000000669d8d65fc5a5dc3"),
        GF1_DISABLE_OPERANDS, None),
    GF1_START: (
        bytes.fromhex("5589e5535152565789c769f0dd00000081c600000000669cfae800000000668b0630e42403663d020075"
                      "3331d2668b562e8d04950000000001d08b4446438a5602f6c2017505e800000000b90a000000bb0b0000"
                      "0089c289f8e8000000008a763e80e6fc89f888763eba01000000e8000000008a1e80e3fc88df80cf0188"
                      "3ee800000000669d8d65ec5f5e5a595b5dc3"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (18,)), ("VOICE_ENTER_CRITICAL", (26,)),
            ("VOICE_HELPER_35A80", (71,)), ("WRITE_VOICE_ADDRESSES", (90,)),
            ("UPDATE_VOICE_CONTROL", (111,)), ("VOICE_LEAVE_CRITICAL", (128,))), None),
    GF1_APPLY_VOLUME: (
        bytes.fromhex("5589e5515689c1669cfae80000000031c081e2ffff000066a100000000e80000000031c0ba0d00000066"
                      "a100000000e8000000008a613f80e4fc88613f88e031d20c0388c231c066a100000000e800000000e800"
                      "0000008a413f31d20c0388c231c066a100000000e80000000031c0ba8900000066a100000000e8000000"
                      "0031c066a100000000e80000000025ffff0000c1f80489c631c0ba0600000066a100000000e800000000"
                      "31c0ba0700000066a10000000081e3f00f0000e8000000006683fb507305bb500000006681fbb00f7605"
                      "bbb00f000081e6f00f000031c031d26689f06689da39d076518a513f31c080ca4066a10000000088513f"
                      "ba07000000e80000000031d231c06689da66a100000000c1fa04e80000000031c0ba0800000066a10000"
                      "0000e80000000031c0bafb00000066a100000000eb5173668a713f31c080e6bf66a10000000088713fba"
                      "07000000e80000000031c0ba0500000066a100000000e80000000031c0ba0800000066a100000000e800"
                      "00000031d231c06689da66a100000000c1fa04e80000000031c0ba0d00000066a100000000e800000000"
                      "31c031d266a1000000008a513fe800000000e80000000031c031d266a1000000008a513fe800000000e8"
                      "00000000669d8d65f85e595dc390"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (11,)), ("VOICE_SELECT_PORT", (25,)),
            ("WRITE_PORT_BYTE", (30, 48, 78, 105, 123, 164, 188, 258, 279, 297, 341,
                                 359, 377, 398, 416, 434, 457)),
            ("VOICE_REGISTER_PORT", (43, 118, 159, 245, 292, 328, 372, 411)),
            ("VOICE_DATA_PORT", (73, 100, 177, 271, 310, 354, 390, 426, 449)),
            ("VOICE_IO_DELAY", (83, 439)), ("STATE_32E8", (131,)),
            ("READ_PORT_WORD", (136,)), ("VOICE_LEAVE_CRITICAL", (462,))), "lot7p_apply_volume_end_"),
    GF1_PLAY: (
        CodeDigest(465, "1d6986aefd4403b2b670064fd9bc4b6f839df733efdfe1f74a69249ea687d456"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (22,)), ("CODE_2FD88", (38, 94)), ("VOICE_HELPER_3618C", (46, 102)),
            ("VOICE_LEAVE_CRITICAL", (60, 129, 448)), ("VOICE_RECORDS", (84,)),
            ("VOICE_HELPER_362FC", (124,)), ("VOICE_OPERATION_30A2C", (203,)),
            ("VOICE_OPERATION_2FE50", (360,)), ("VOICE_OPERATION_2FC68", (373,)),
            ("VOICE_OPERATION_2F990", (397, 426)), ("VOICE_OPERATION_3078C", (443,))), None),
    GF1_QUEUE: (
        bytes.fromhex("5589e5515689c189d669d0dd00000081c200000000669cfae800000000837a0c007538895a0c8b42288b"
                      "5a2489720439d8731d31db668b5a308d049d0000000001d8f644424b01750789c8e800000000e8000000"
                      "00669d31c0eb0ce800000000669db8010000008d65f85e595dc38bc0"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (17,)), ("VOICE_ENTER_CRITICAL", (25,)), ("VOICE_OPERATION_30150", (76,)),
            ("VOICE_LEAVE_CRITICAL", (81, 92))), "lot7p_queue_voice_data_end_"),
    GF1_SPLIT: (
        bytes.fromhex("5589e5515689d689d925ffff000069c0dd00000005000000008a580280e30180fb010f94c38b501488df"
                      "8b128b400485c974064084db75014084ff741589f3eb0a428a0883c0024b884aff6685db77f1eb2131c9"
                      "6689f1d1f989cbeb11428a08404b884aff428a0883c003884aff6685db77ea8d65f85e595dc38bc0"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (21,))), "lot7p_split_stereo_end_"),
    GF1_REQUEST: (
        bytes.fromhex("5589e5535152565789c769f0dd00000081c6000000008b46283b46240f83bb00000031d2668b56308d04"
                      "950000000001d0f644464b010f85a1000000837e0c00741189f8e800000000b801000000e98c00000083"
                      "bed9000000000f847d0000001eb8010000008d4e0c89fa8d5e04ff96d900000089c21f668b1e6685db74"
                      "5e83fa017209762083fa037437eb5085d2754c89d830fc2403663d0200754089f8e800000000eb37837e"
                      "0c00740789f8e800000000b8010000008d65ec5f5e5a595b5dc38a3680e6fc88f380cb02b80100000088"
                      "1e8d65ec5f5e5a595b5dc331c08d65ec5f5e5a595b5dc38d4000"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (18,)), ("VOICE_OPERATION_30150", (69, 175)),
            ("VOICE_OPERATION_2FD88", (160,))), "lot7p_request_voice_data_end_"),
    GF1_RESET_BUFFERS: (
        bytes.fromhex("5589e5535152565789c669d0dd00000031ff669cfae80000000081c2000000008d04bd0000000001f8c7"
                      "44424300000000c74442470000000047c644424b0083ff0f7cdcc742280000000066c742300000c74236"
                      "000000008b42188942328a620266c7422e0000f6c40174058b7a18eb0a8b4218e80000000089c7b90a00"
                      "0000bb0b00000089fa89f0e800000000b902000000bb030000008d57ff89f0e800000000e80000000066"
                      "9d8d65ec5f5e5a595b5dc390"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (22,)), ("VOICE_RECORDS", (28,)), ("VOICE_HELPER_35A80", (117,)),
            ("WRITE_VOICE_ADDRESSES", (138, 158)), ("VOICE_LEAVE_CRITICAL", (163,))), "lot7p_reset_voice_buffers_end_"),
    GF1_REFILL: (
        bytes.fromhex("5589e5535152e80000000085c00f84d10000008a150000000066a10000000084d2741425ffff0000e800"
                      "000000b801000000e9af00000031c96689c169c9dd00000081c1000000008021e789c242668b1d000000"
                      "006639da750231da31c06689d069c0dd000000b90000000089d301c1eb27f60103741b31c06689d8e800"
                      "00000085c0740db8010000008d65f45a595b5dc34381c1dd000000663b1d0000000072d0b90000000031"
                      "db6639d3720a31c08d65f45a595b5dc3f60103741b31c06689d8e80000000085c0740db8010000008d65"
                      "f45a595b5dc34381c1dd0000006639d372d431c08d65f45a595b5dc38bc0"),
        gf1_voice_operands(
            ("FUNCTION_3608C", (7,)), ("VOICE_RUNTIME_FLAG_0", (21,)), ("ACTIVE_VOICE_COUNT", (27,)),
            ("VOICE_OPERATION_30448", (41, 125, 195)), ("VOICE_RECORDS", (68, 104, 163)),
            ("VOICE_COUNT", (81, 156))), "lot7p_voice_timer_callback_end_"),
    GF1_UNLOAD_PATCH: (
        bytes.fromhex("5589e5535152565789c2669cfae80000000089d0e80000000031c9eb2d8b5c8a0231f6eb198b7b1485ff"
                      "740e89f8e800000000c74314000000004683c3498b444a10c1f81039c67cdc410fbf0239c17ccc89d066"
                      "c7020000e800000000e800000000669d8d65ec5f5e5a595b5dc38bc0"),
        gf1_voice_operands(
            ("VOICE_ENTER_CRITICAL", (14,)), ("FUNCTION_33810", (21,)), ("FUNCTION_30C44", (47,)),
            ("FUNCTION_33908", (89,)), ("VOICE_LEAVE_CRITICAL", (94,))), "lot7p_unload_patch_end_"),
    GF1_STOP: (
        bytes.fromhex("5589e5535152565789c769f0dd00000081c600000000669cfae8000000008a26f6c4030f848b000000f6"
                      "c4087416e800000000803d0000000000740830db881d00000000bb5000000089f8c6463f0331d2c6463e"
                      "03e80000000031d289f06689fae800000000f64602087412bb5000000031d289f0668b5641e800000000"
                      "83bed90000000074101e89fa31c931db31c0ff96d90000001f89f866c7060000e800000000f646020874"
                      "0b8b463fc1f810e800000000e800000000669d8d65ec5f5e5a595b5dc38d4000"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (18,)), ("VOICE_ENTER_CRITICAL", (26,)),
            ("FUNCTION_360A4", (47,)), ("VOICE_RUNTIME_FLAG_0", (53, 64)),
            ("UPDATE_VOICE_CONTROL", (86,)), ("VOICE_OPERATION_2F9E8", (98, 122)),
            ("VOICE_HELPER_362FC", (159, 176)), ("VOICE_LEAVE_CRITICAL", (181,))), "lot7p_stop_voice_end_"),
    GF1_VOICE_PAN: (
        bytes.fromhex("5589e5535131db6689c369cbdd00000081c100000000669cfae800000000f601037413f6410208750d81"
                      "e2ffff000089d8e800000000e800000000669d8d65f8595b5dc3"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (18,)), ("VOICE_ENTER_CRITICAL", (26,)),
            ("VOICE_OPERATION_2F990", (50,)), ("VOICE_LEAVE_CRITICAL", (55,))), None),
    GF1_VOICE_RATE: (
        bytes.fromhex("5589e5535131db6689c369cbdd00000081c100000000669cfae800000000f6010374116689510881e2ff"
                      "ff000089d8e800000000e800000000669d8d65f8595b5dc38bc0"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (18,)), ("VOICE_ENTER_CRITICAL", (26,)),
            ("VOICE_OPERATION_2FC68", (48,)), ("VOICE_LEAVE_CRITICAL", (53,))), "lot7p_set_voice_frequency_end_"),
    GF1_VOICE_VOLUME: (
        bytes.fromhex("5589e553515689d631d26689c269cadd00000081c100000000669cfae800000000f6010374286689712c"
                      "81e6ffff000089c889f3e800000000f6410208740f89f331d289c8668b5141e800000000e80000000066"
                      "9d8d65f45e595b5dc38d4000"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (21,)), ("VOICE_ENTER_CRITICAL", (29,)),
            ("VOICE_OPERATION_2F9E8", (53, 74)), ("VOICE_LEAVE_CRITICAL", (79,))), "lot7p_set_voice_volume_end_"),
    GF1_RESUME: (
        bytes.fromhex("5589e55351525689c669c8dd00000081c100000000669cfae8000000008a61028a1180e4fd80ca048861"
                      "02881131d289f0668b510831dbe80000000089c831d2668b592c6689f2e800000000f6410208741389c8"
                      "31db31d2668b592c668b5141e800000000f601087409803d0000000000750789f0e800000000e8000000"
                      "00669d8d65f05e5a595b5dc38bc0"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (17,)), ("VOICE_ENTER_CRITICAL", (25,)),
            ("VOICE_OPERATION_2FC68", (56,)), ("VOICE_OPERATION_2F9E8", (72, 97)),
            ("VOICE_RUNTIME_FLAG_0", (108,)), ("VOICE_OPERATION_2FF04", (118,)),
            ("VOICE_LEAVE_CRITICAL", (123,))), "lot7p_resume_voice_end_"),
    GF1_CONTROL: (
        bytes.fromhex("5589e553515683ec0489d669d8dd00000081c30000000031c98a533e668b0d000000008855f089c289c8"
                      "e80000000031c0ba0d00000066a100000000e80000000031c031d266a1000000008a533fe800000000e8"
                      "0000000031c031d266a1000000008a533fe80000000031c031d266a100000000e80000000085f674158a"
                      "45f031c90c2088c131c089ca66a100000000eb0f31c931c08a4df066a10000000089cae800000000e800"
                      "00000031c089ca66a100000000e800000000f64302080f848500000031c08b533f66a100000000c1fa10"
                      "e80000000031c0ba0d00000066a100000000e80000000031c031d266a1000000008a533fe800000000e8"
                      "0000000031c031d266a1000000008a533fe80000000031c031d231db66a1000000008a5df0e800000000"
                      "31c089da66a100000000e800000000e80000000031c089da66a100000000e8000000008d65f45e595b5d"
                      "c38d4000"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (19,)), ("VOICE_SELECT_PORT", (31, 203)),
            ("VOICE_REGISTER_PORT", (56, 112, 224, 282)),
            ("VOICE_DATA_PORT", (71, 94, 140, 155, 177, 239, 262, 300, 320)),
            ("WRITE_PORT_BYTE", (43, 61, 79, 102, 117, 162, 182, 211, 229, 247, 270, 290, 305, 325)),
            ("VOICE_IO_DELAY", (84, 167, 252, 310))), "lot7p_update_voice_control_end_"),
    GF1_FREQUENCY: (
        bytes.fromhex("5589e553515689c369c8dd00000081c10000000031c066a100000000668b04450000000089c681e6ffff"
                      "000089d0d1fec1e00931d201f0668b150000000031f6668b34550000000031d2f7f625ffff000001c089"
                      "c6669cfae80000000031c089da66a10000000031dbe80000000031c0ba0100000066a1000000006689f3"
                      "e80000000031c089da66a100000000e800000000f6410208743431c08b513f66a100000000c1fa10e800"
                      "00000031c0ba0100000066a100000000e80000000031c089da66a100000000e800000000e80000000066"
                      "9d8d65f45e595b5dc390"),
        gf1_voice_operands(
            ("VOICE_RECORDS", (16,)), ("VOICE_COUNT", (24, 58)), ("STATE_3328", (32, 68)),
            ("VOICE_ENTER_CRITICAL", (89,)), ("VOICE_SELECT_PORT", (99, 159)),
            ("VOICE_REGISTER_PORT", (119, 180)), ("STATE_32E8", (137, 195)),
            ("WRITE_PORT_BYTE", (106, 127, 167, 185)), ("FUNCTION_25F7E", (142, 200)),
            ("VOICE_LEAVE_CRITICAL", (205,))), "lot7p_update_frequency_end_"),
    GF1_DETECT: (
        bytes.fromhex("5589e553515289c389c183c30883c10a81e3ffff0000baaa00000089d8e80000000081e1ffff000089c8"
                      "e8000000003daa000000751fba5500000089d8e80000000089c8e80000000083f8557507b801000000eb"
                      "0231c08d65f45a595b5dc3"),
        tuple(Rel32Binding(site, f"lot7p_{f}_", f.upper(), f"src/game/{f}.asm")
              for site, f in ((30, "write_port_byte"), (43, "read_port_byte"),
                              (62, "write_port_byte"), (69, "read_port_byte"))), None),
    GF1_ADDRESS: (
        bytes.fromhex("5589e5565783ec0489c6669cfae80000000089d0c1e80730f625ff1f000080e27f89c7c1e20931c08955"
                      "f466a10000000089f2e80000000031c089ca66a100000000e80000000031c031d266a1000000006689fa"
                      "e80000000031c089da66a100000000e80000000031d231c0668b55f466a100000000e800000000e80000"
                      "0000669d8d65f85f5e5dc3"),
        (voice_enter(14), gf1_port(45, "page", "VOICE_SELECT_PORT"), gf1_out(52),
         gf1_port(62, "select", "VOICE_REGISTER_PORT"), gf1_out(67),
         gf1_port(77, "address", "STATE_32E8"), gf1_out(85, True),
         gf1_port(95, "select", "VOICE_REGISTER_PORT"), gf1_out(100),
         gf1_port(114, "address", "STATE_32E8"), gf1_out(119, True), voice_leave(124)), None),
    GF1_PHYSICAL: (
        bytes.fromhex("5589e55189d180e51f81e1ffff000080e601c1f90981e2ffff0000c1e20725ffff0000c1f80983e07f09"
                      "d089c231c06689c889c131c0c1e1106689d001c8f6c301741189c201c081e200000c0025ffff030009d0"
                      "8d65fc595dc38bc0"), (), "lot7p_end_pack_"),
    GF1_PAN: (
        bytes.fromhex("5589e5535189c189d3669cfae80000000031c031d266a1000000006689cae80000000031c0ba0c000000"
                      "66a100000000e80000000031c031d266a1000000006689dae800000000e800000000669d8d65f8595b5d"
                      "c38d4000"),
        (Mixed32Binding("rel32", 13, "lot7p_increment_voice_critical_depth_", "VOICE_ENTER_CRITICAL",
                        "src/game/voice_support_35bfb.asm"),
         gf1_port(23, "page", "VOICE_SELECT_PORT"), gf1_out(31),
         gf1_port(44, "select", "VOICE_REGISTER_PORT"), gf1_out(49),
         gf1_port(59, "data", "VOICE_DATA_PORT"), gf1_out(67),
         Mixed32Binding("rel32", 72, "lot7p_leave_voice_critical_", "VOICE_LEAVE_CRITICAL",
                        "src/game/voice_support_35c22.asm")), "lot7p_pan_end_"),
    GF1_PAIR: (
        bytes.fromhex("5589e5565783ec088955f089df894df469f0dd00000081c600000000e8000000008a6602f6c4087424f6"
                      "c40174058b463aeb058b463ad1e88b55f08b4df401c28b463f89fbc1f810e8000000008d65f85f5e5dc3"),
        (Mixed32Binding("abs32", 24, "_lot7p_voice_records", "VOICE_RECORDS",
                        "src/game/initialize_voice_runtime.asm"),
         *(Mixed32Binding("rel32", site, GF1_ADDRESS, "WRITE_VOICE_ADDRESS",
                          "src/game/voice_support_35af8.asm") for site in (29, 73))), None),
}


def gf1_sources(symbol):
    return (b"C:\\LEAF.C", *(b"C:\\" + h.encode("ascii") for h in GF1_HEADERS.get(symbol, ())))


class VibratoFragment(SwitchTableFragment):
    # The timer calls CODE+16. Four phase offsets precede its prologue.
    internal_targets = ((0, 154), (4, 127), (8, 139), (12, 143), (123, 0))


def gf1_record_shape(symbol, candidate=None):
    cuts = {GF1_VIBRATO_TICK: (173,), GF1_CALC_VIBRATO: (173, 345),
            GF1_CALC_TREMOLO: (174,), GF1_CHANGE_VOLUME: (173, 329, 501, 673, 846, 1020),
            GF1_VOLUME_HANDLER: (172, 346, 520, 694, 868),
            GF1_SILENCE_PATCH: (173,),
            GF1_SET_VIBRATO: (172, 346),
            GF1_PARAMETER: (176, 354, 526),
            GF1_MIDI_BEND: (172,), GF1_NOTE_INIT: (172,), GF1_BEND: (144,), GF1_SYNTH_VOLUME: (148,), GF1_CHANNEL_BALANCE: (142,),
            GF1_STOP_NOTE_VOICE: (157,), GF1_VOICE_STATUS: (86,), GF1_WAIT_NOTE_VOICE: (129,),
            GF1_ADDRESS: (128,), GF1_FREQUENCY: (141,), GF1_CONTROL: (173, 345),
            GF1_REQUEST: (172,),
            GF1_PLAY: (172, 345),
            GF1_RESET_BUFFERS: (172,), GF1_REFILL: (172,),
            GF1_APPLY_VOLUME: (140, 314), GF1_STOP: (172,), GF1_WAVE: (174,),
            GF1_CONFIG: (172,), GF1_UPLOAD: (173,), GF1_CLEAR: (173,), GF1_INIT: (137,),
            GF1_DOWN: (139, 314), GF1_LOAD: (173,), GF1_INTERFACE: (128, 301),
            GF1_RESET: (173, 349, 525, 699), GF1_DISPATCH: (145, 317, 489),
            GF1_XFER_SETUP: (131,), GF1_XFER_START: (173,), GF1_XFER_NEXT: (173,)}
    if symbol in GF1_SHARED_SOURCE:
        # Require all publics and external ordinals, including those in
        # the other functions when qualifying just one placement.
        source = GF1_SHARED_SOURCE[symbol]
        group, boundaries = GF1_SHARED[source]
        code = b"".join(GF1_MODULES[name][0] for name in group)
        bindings = tuple(replace(b, offset=b.offset + start)
                         for name, start in group.items() for b in GF1_MODULES[name][1])
        # Watcom emits paragraph alignment for the external IRQ table.
        records = framed_external_records(next(iter(group)), code, bindings, GF1_SHARED_TAIL.get(source),
                                          gf1_sources(symbol), boundaries, exports=tuple(group.items())[1:],
                                          bss_attributes=0x69 if symbol in GF1_IRQ else 0xa9)
    else:
        code, bindings, tail = GF1_MODULES[symbol]
        if isinstance(code, CodeDigest):
            code = code.checked(candidate)
        # Watcom omits _BSS for the PIC and interrupt service entries.
        phase_table = symbol == GF1_VIBRATO_TICK
        records = framed_external_records(symbol, code, bindings, tail, gf1_sources(symbol), cuts.get(symbol, ()),
                                          entry_offset=16 if phase_table else 0,
                                          internal=VibratoFragment.internal_targets if phase_table else (),
                                          bss_size=None if symbol in (GF1_PIC, GF1_SERVICE, GF1_MIDI_SERVICE) else 0,
                                          bss_attributes=0x69 if symbol == GF1_VECTORS else 0xa9)
    # Watcom 10.5 puts _TEXT in the same LNAMES record as DGROUP.
    index = next(i for i, (tag, _) in enumerate(records) if tag == 0x96)
    records[index:index+2] = [(0x96, records[index][1] + records[index+1][1])]
    return records


def extract_gf1(blob, symbol, bindings):
    if symbol not in GF1_MODULES or bindings != GF1_MODULES[symbol][1]:
        raise ValueError("Invalid GF1 operands or public")
    records = read_legacy_flat_records(blob, gf1_sources(symbol))
    code = GF1_MODULES[symbol][0]
    if isinstance(code, CodeDigest):
        # The record comparison below also checks the alignment companion.
        data = b"".join(body[5:] for tag, body in records if tag == 0xa1 and body[:1] == b"\1")
        code = data[:code.size]
    if records != gf1_record_shape(symbol, code):
        raise ValueError("Wrong GF1 OMF record layout")
    if not bindings:
        return code
    if symbol == GF1_VIBRATO_TICK:
        return VibratoFragment(code, bindings)
    return (Rel32Fragment if symbol == GF1_DETECT else Mixed32Fragment)(code, bindings)


def declared_external_operands(bindings):
    return [{k: v for k, v in vars(b).items() if k != "symbol_addend" or v} for b in bindings]


def pinned_mixed_bindings(records):
    if not isinstance(records, list) or not all(isinstance(item, dict) and type(item.get("offset")) is int
                                                and type(item.get("symbol_addend", 0)) is int for item in records):
        return None
    for stem in ("play_fli", "dispatch_fli_chunks"):
        for update in (False, True):
            bindings = fli_bindings(stem, update)
            if records == declared_external_operands(bindings):
                return bindings
    for _, bindings, _, _ in (*PITCH_UNITS.values(), *DMA_PORT_UNITS.values(), *FX_DISPATCH_UNITS.values(),
                                *AUDIO_SERVICES.values(), *GAME_AUDIO.values()):
        if records == declared_external_operands(bindings):
            return bindings
    for bindings in MATH_OPERANDS | SUPPORT_OPERANDS | PROLOGUE_OPERANDS | SPACEWARE_OPERANDS | MOUSE_OPERANDS:
        if len(bindings) == len(records) and records == declared_external_operands(bindings):
            return bindings
    for stem in ENGINE_MIXED:
        bindings = ENGINE_MODULES[stem][1]
        if declared_external_operands(bindings) == records:
            return bindings
    for _, bindings, _ in (*VOICE_MIXED_MODULES.values(), *DOS_SERVICES.values(), *GF1_MODULES.values()):
        if not bindings or not isinstance(bindings[0], Mixed32Binding):
            continue
        if len(bindings) == len(records) and records == declared_external_operands(bindings):
            return bindings
    return None


def voice_sources(symbol):
    if symbol == VOICE_IDLE_PUBLIC:
        return (b"C:\\LEAF.C",)
    if symbol == VOICE_PRIORITY:
        return b"C:\\gfslots.h", b"C:\\voiceirq.h", b"C:\\LEAF.C"
    if symbol in VOICE_PORT_MODULES:
        return b"C:\\voiceirq.h", b"C:\\voiceio.h", b"C:\\LEAF.C"
    return b"C:\\voiceirq.h", b"C:\\LEAF.C"


def framed_external_records(symbol, code, bindings, tail, sources, cuts, *, attributes=0x69,
                            entry_offset=0, internal=(),
                            exports=(), bss_size=0, bss_attributes=0xa9, public_split=None):
    """Watcom flat CODE. Require the exact LEDATA partition and file-wide external ordinals."""
    module = code + (bytes.fromhex("5589e589ec5dc3") if tail else b"")
    publics = b"\2\1" + named_record(symbol) + entry_offset.to_bytes(4, "little") + b"\0"
    for index, (name, position) in enumerate(exports, 1):
        if public_split and index == public_split[1]:
            first_publics = publics
            publics = b"\2\1"
        publics += named_record(name) + position.to_bytes(4, "little") + b"\0"
    if tail:
        publics += named_record(tail) + len(code).to_bytes(4, "little") + b"\0"

    if public_split and (public_split[0] not in cuts or not 1 <= public_split[1] <= len(exports)):
        raise ValueError("Invalid Watcom public split")
    body = []
    ordinals = {}
    operands = [(b.offset, b) for b in bindings]
    if internal:
        for site, target in internal:
            if code[site:site+4] != target.to_bytes(4, "little"):
                raise ValueError("Wrong internal CODE target")
            operands.append((site, None))
        operands.sort(key=lambda item: item[0])
    begin = 0
    for end in (*cuts, len(module)):
        if public_split and begin == public_split[0]:
            body.append((0x91, first_publics))
        names = bytearray()
        fixups = bytearray()
        for site, b in operands:
            if not begin <= site < end:
                continue
            if site + 4 > end:
                raise ValueError("OMF operand split between CODE records")
            if b is None:
                # FIXUPP32 segment-relative, FLAT group frame, target _TEXT.
                fixups.extend((0xe4, site - begin, 0x14, 2, 1))
                continue
            if b.symbol not in ordinals:
                names.extend(named_record(b.symbol) + b"\0")
                ordinals[b.symbol] = len(ordinals) + 1
            absolute = isinstance(b, Abs32Binding) or (isinstance(b, Mixed32Binding) and b.kind == "abs32")
            fixups.extend((0xe4 if absolute else 0xa4, b.offset-begin, 0x16, 2, ordinals[b.symbol]))
        if names:
            body.append((0x8c, bytes(names)))
        body.append((0xa1, b"\1" + begin.to_bytes(4, "little") + module[begin:end]))
        if fixups:
            body.append((0x9d, bytes(fixups)))
        begin = end
    return flat_records(len(module), attributes, sources, [*body, (0x91, publics)],
                        bss_size=bss_size, bss_attributes=bss_attributes)


# The engine's NASM units use layout anchors shared by multiple arrays.
# Keep OMF symbols distinct. A field offset is supplied by the compiler.
ENGINE_ARRAYS = {
    "_lot7p_hit_lines": ("SECTOR_QUEUE", 0xe68, "clip_move"),
    "_lot7p_clip_objects": ("SECTOR_QUEUE", -0x2400, "clip_build"),
    "_lot7p_queue_count": ("SECTOR_COUNT", -0x2c, "clip_build"),
    "_lot7p_clip_count": ("SECTOR_COUNT", -0x22, "clip_build"),
    "_lot7p_clip_x1": ("SECTOR_QUEUE", -0x2000, "clip_build"),
    "_lot7p_clip_x2": ("SECTOR_QUEUE", -0x1800, "clip_build"),
    "_lot7p_clip_y1": ("SECTOR_QUEUE", -0x1000, "clip_build"),
    "_lot7p_clip_y2": ("SECTOR_QUEUE", -0x0800, "clip_build"),
    "_lot7p_scan_left": ("MAP_VERSION", -0xb3bdc, "draw_masked_pass"),
    "_lot7p_scan_right": ("MAP_VERSION", -0xafbdc, "draw_masked_pass"),
    "_lot7p_scan_left_x": ("MAP_VERSION", -0x9b3dc, "draw_masked_wall"),
    "_lot7p_scan_right_x": ("MAP_VERSION", -0x973dc, "draw_masked_wall"),
    "_lot7p_scan_left_z": ("MAP_VERSION", -0x913dc, "draw_masked_wall"),
    "_lot7p_scan_right_z": ("MAP_VERSION", -0x8d3dc, "draw_masked_wall"),
    "_lot7p_scan_left_depth": ("MAP_VERSION", -0xa7bdc, "draw_masked_wall"),
    "_lot7p_scan_right_depth": ("MAP_VERSION", -0xa3bdc, "draw_masked_wall"),
    "_lot7p_scan_sector": ("MAP_VERSION", -0x933dc, "draw_masked_wall"),
    "_lot7p_sector_stack": ("MAP_VERSION", -0xd3edc, "wall_visibility"),
    "_lot7p_sector_stack_count": ("MAP_VERSION", 0x10d8, "wall_visibility"),
    "_lot7p_view_x": ("MAP_VERSION", -0x52c, "draw_flat_planes"),
    "_lot7p_view_y": ("MAP_VERSION", -0x55c, "draw_flat_planes"),
    "_lot7p_view_angle": ("MAP_VERSION", 0x10da, "draw_wall_group"),
    "_lot7p_view_sector": ("MAP_VERSION", -0x534, "draw_rooms"),
    "_lot7p_view_cos": ("MAP_VERSION", -0x560, "draw_height_column"),
    "_lot7p_view_sin": ("MAP_VERSION", -0x564, "draw_height_column"),
    "_lot7p_unscaled_horizon": ("MAP_VERSION", -0x544, "project_wall_rows"),
    "_lot7p_pan_step": ("MAP_VERSION", -0x59c, "timer"),
    "_lot7p_pan_distance": ("MAP_VERSION", -0x598, "engine_display_init"),
    "_lot7p_visited_sectors": ("MAP_VERSION", -0xc3cdc, "draw_portal_walls"),
    "_lot7p_column_depth": ("MAP_VERSION", -0xb9adc, "draw_masked_wall"),
    "_lot7p_open_columns": ("MAP_VERSION", 0x10c2, "draw_portal_walls"),
    "_lot7p_scan_count": ("MAP_VERSION", 0x10b6, "project_wall_span"),
    "_lot7p_wall_group_count": ("MAP_VERSION", 0x10c4, "wall_visibility"),
    "_lot7p_masked_scan_count": ("MAP_VERSION", 0x10e0, "draw_masked_pass"),
    "_lot7p_occlusion_count": ("MAP_VERSION", 0x10e2, "draw_masked_wall"),
    "_lot7p_saved_clip_count": ("MAP_VERSION", 0x10e4, "draw_portal_walls"),
    "_lot7p_visible_sprite_count": ("MAP_VERSION", 0x24, "draw_masked_pass"),
    "_lot7p_record_walls": ("MAP_VERSION", 0x1113, "engine_display_init"),
    "_lot7p_group_first": ("MAP_VERSION", -0x9f3dc, "draw_portal_walls"),
    "_lot7p_scan_wall": ("MAP_VERSION", -0x853dc, "draw_masked_pass"),
    "_lot7p_next_scan": ("MAP_VERSION", -0x9d3dc, "draw_portal_walls"),
    "_lot7p_group_last": ("MAP_VERSION", -0xa9bdc, "draw_wall_group"),
    "_lot7p_requested_mode": ("MAP_VERSION", -0x594, "engine_display_init"),
    "_lot7p_copy_flags": ("MAP_VERSION", -0x580, "timer"),
    "_lot7p_copy_phase": ("MAP_VERSION", -0x584, "present_frame"),
    "_lot7p_copy_page": ("MAP_VERSION", -0x588, "draw_rooms"),
    "_lot7p_current_bank": ("MODE_HEIGHT", -7, "engine_data"),
    "_lot7p_input_state": ("MAP_VERSION", -0x507d4, "interrupts"),
    "_lot7p_turn_axis": ("MAP_VERSION", 0x34, "keyboard_axes"),
    "_lot7p_strafe_axis": ("MAP_VERSION", 0x38, "keyboard_axes"),
    "_lot7p_forward_axis": ("MAP_VERSION", 0x3c, "keyboard_axes"),
    "_lot7p_planar_height": ("MAP_VERSION", -0x5a4, "draw_automap"),
    "_lot7p_mode_change": ("MODE_HEIGHT", -0x5, "engine_data"),
    "_lot7p_view_angles": ("MAP_VERSION", -0x7315c, "draw_wall_group"),
    "_lot7p_view_left": ("MAP_VERSION", -0x520, "engine_display_init"),
    "_lot7p_view_top": ("MAP_VERSION", -0x50c, "engine_display_init"),
    "_lot7p_view_right": ("MAP_VERSION", -0x51c, "engine_display_init"),
    "_lot7p_view_bottom": ("MAP_VERSION", -0x508, "engine_display_init"),
    "_lot7p_width_ratio": ("MAP_VERSION", -0x510, "draw_wall_group"),
    "_lot7p_inverse_width_ratio": ("MAP_VERSION", -0x514, "draw_wall_group"),
    "_lot7p_view_left_copy": ("MAP_VERSION", -0x524, "engine_display_init"),
    "_lot7p_initial_upper": ("MAP_VERSION", -0x51cd4, "draw_rooms"),
    "_lot7p_initial_lower": ("MAP_VERSION", -0x521d4, "draw_rooms"),
    "_lot7p_projected_depth": ("MAP_VERSION", -0xbeedc, "wall_visibility"),
    "_lot7p_projected_x": ("MAP_VERSION", -0xc2edc, "wall_visibility"),
    "_lot7p_projected_sprite": ("MAP_VERSION", -0x571d4, "wall_visibility"),
    "_lot7p_projected_tile": ("MAP_VERSION", -0x541d4, "wall_visibility"),
    "_lot7p_view_z": ("MAP_VERSION", -0x558, "draw_rooms"),
    "_lot7p_view_center_y": ("MAP_VERSION", -0x530, "draw_rooms"),
    "_lot7p_engine_seed": ("MAP_VERSION", 0x30, "screen_text_and_projection"),
    "_lot7p_sector_queue": ("SECTOR_QUEUE", 0, "hit_scan"),
    "_lot7p_video_offset": ("MAP_VERSION", -0x5a0, "present_frame"),
    "_lot7p_video_page": ("MAP_VERSION", -0x57c, "draw_wall_columns"),
    "_lot7p_linear_framebuffer": ("MAP_VERSION", -0x5a8, "draw_wall_columns"),
    "_lot7p_mode_height": ("MODE_HEIGHT", 0, "engine_data"),
    "_lot7p_capture_number": ("MAP_VERSION", 0x10c8, "engine_display_init"),
    "_lot7p_capture_name": ("CAPTURE_NAME", 0, "shared_data"),
    "_lot7p_pcx_header": ("MODE_HEIGHT", 0x9, "engine_data"),
    "_lot7p_planar_palette": ("MODE_HEIGHT", 0x89, "engine_data"),
    "_lot7p_receive_length": ("MAP_VERSION", -0x658, "engine_display_init"),
    "_lot7p_uart_reason": ("MAP_VERSION", -0x664, "communications_interrupts"),
    "_lot7p_receive_copy_index": ("MAP_VERSION", -0x6c0, "communications_interrupts"),
    "_lot7p_transmit_budget": ("MAP_VERSION", -0x684, "communications_interrupts"),
    "_lot7p_profile_counts": ("MAP_VERSION", -0xd7174, "timer"),
    "_lot7p_frame_count": ("MAP_VERSION", 0x40, "present_frame"),
    "_lot7p_profile_format": ("ROW_FORMAT", 0, "shared_data"),
    "_lot7p_profile_labels": ("ENGINE_LABELS", 0, "engine_data"),
    "_lot7p_serial_stop": ("MAP_VERSION", -0x507b8, "serial_shutdown"),
    "_lot7p_ipx_allocation_error": ("ALLOC_FAILURE", 0, "shared_data"),
    "_lot7p_packet_sequence": ("MAP_VERSION", -0x64c, "engine_display_init"),
    "_lot7p_send_payload": ("MAP_VERSION", -0x6cc, "ipx_init"),
    "_lot7p_send_descriptor": ("MAP_VERSION", -0x6bc, "ipx_init"),
    "_lot7p_packet_offsets": ("MAP_VERSION", -0xe244c, "receive_game_packet"),
    "_lot7p_send_header": ("MAP_VERSION", -0x6c8, "ipx_init"),
    "_lot7p_receive_descriptor": ("MAP_VERSION", -0x6b8, "ipx_init"),
    "_lot7p_receive_payload": ("MAP_VERSION", -0x6d4, "communications_interrupts"),
    "_lot7p_timer_stub": ("MAP_VERSION", -0x6c4, "ipx_init"),
    "_lot7p_receive_header": ("MAP_VERSION", -0x6d0, "communications_interrupts"),
    "_lot7p_no_conventional_memory": ("ALLOCATION_ERROR", 0, "shared_data"),
    "_lot7p_serial_template": ("SERIAL_TEMPLATE", 0, "engine_data"),
    "_lot7p_receive_buffer": ("MAP_VERSION", -0x674, "receive_game_packet"),
    "_lot7p_send_buffer": ("MAP_VERSION", -0x678, "receive_game_packet"),
    "_lot7p_receive_head": ("MAP_VERSION", -0x67c, "receive_game_packet"),
    "_lot7p_receive_tail": ("MAP_VERSION", -0x65c, "receive_game_packet"),
    "_lot7p_send_head": ("MAP_VERSION", -0x680, "receive_game_packet"),
    "_lot7p_send_tail": ("MAP_VERSION", -0x660, "send_game_packet"),
    "_lot7p_uart": ("MAP_VERSION", -0x650, "receive_game_packet"),
    "_lot7p_fifo_depth": ("MAP_VERSION", -0x68c, "communications_interrupts"),
    "_lot7p_serial_status": ("MAP_VERSION", -0x690, "receive_game_packet"),
    "_lot7p_control_byte": ("MAP_VERSION", -0x688, "receive_game_packet"),
    "_lot7p_last_receive": ("MAP_VERSION", 0x14, "communications_interrupts"),
    "_lot7p_serial_tick": ("MAP_VERSION", 0x18, "communications_interrupts"),
    "_lot7p_tick": ("MAP_VERSION", 0x44, "communications_interrupts"),
    "_lot7p_dos_buffer": ("MAP_VERSION", -0x6a8, "ipx_init"),
    "_lot7p_buffer_segment": ("MAP_VERSION", -0x6ac, "ipx_init"),
    "_lot7p_network_regs": ("MAP_VERSION", 0x1116, "dos_memory_and_interrupt"),
    "_lot7p_com": ("MAP_VERSION", -0x654, "engine_display_init"),
    "_lot7p_baud": ("MAP_VERSION", -0x694, "engine_display_init"),
    "_lot7p_serial_state": ("MAP_VERSION", -0x698, "receive_game_packet"),
    "_lot7p_receive_state": ("MAP_VERSION", -0x668, "receive_game_packet"),
    "_lot7p_ipx_timer": ("MAP_VERSION", 0x60, "ipx_init"),
    "_lot7p_local_slot": ("MAP_VERSION", 0x10e6, "ipx_init"),
    "_lot7p_local_node": ("MAP_VERSION", 0x10ec, "ipx_init"),
    "_lot7p_first_node": ("MAP_VERSION", 0x10ee, "ipx_nodes"),
    "_lot7p_node_head": ("MAP_VERSION", 0x10ea, "engine_display_init"),
    "_lot7p_slot_to_node": ("MAP_VERSION", -0x689f4, "engine_display_init"),
    "_lot7p_next_slot": ("MAP_VERSION", -0x68e14, "engine_display_init"),
    "_lot7p_node_to_slot": ("MAP_VERSION", -0x68edc, "engine_display_init"),
    "_lot7p_node_request": ("MAP_VERSION", -0x6b0, "ipx_init"),
    "_lot7p_node_reply": ("MAP_VERSION", -0x6b4, "ipx_init"),
    "_lot7p_node_addresses": ("MAP_VERSION", -0xe256c, "ipx_and_serial_send"),
    "_lot7p_network_addresses": ("MAP_VERSION", -0xe250c, "ipx_and_serial_send"),
    "_lot7p_node_names": ("MAP_VERSION", -0xe288c, "ipx_and_serial_send"),
    "_lot7p_map_version": ("MAP_VERSION", 0, "load_map"),
    "_lot7p_wall_count": ("MAP_VERSION", 0x10f4, "load_map"),
    "_lot7p_sprite_visibility": ("MAP_VERSION", -0x68df4, "load_map"),
    "_lot7p_wall_visibility": ("MAP_VERSION", -0x68bf4, "load_map"),
    "_lot7p_map_file": ("MAP_FILE", 0, "main_resources"),
    "_lot7p_map_offsets": ("MAP_OFFSETS", 0, "main_resources"),
    "_lot7p_real_mode_registers": ("MAP_VERSION", 0x1148, "set_vesa_mode"),
    "_lot7p_vesa_bank_shift": ("MAP_VERSION", 0x110d, "copy_display_buffer"),
    "_lot7p_video_mode_error": ("VIDEO_MODE_ERROR", 0, "shared_data"),
    "_lot7p_network_ready": ("MAP_VERSION", 0x10e8, "engine_display_init"),
    "_lot7p_network_mode": ("MAP_VERSION", 0x1092, "engine_display_init"),
    "_lot7p_input_device": ("MAP_VERSION", 0x1091, "engine_display_init"),
    "_lot7p_input_ready": ("MAP_VERSION", 0x10f2, "engine_display_init"),
    "_lot7p_saved_divide": ("MAP_VERSION", 0x4e, "engine_display_init"),
    "_lot7p_saved_keyboard": ("MAP_VERSION", 0x54, "engine_display_init"),
    "_lot7p_saved_timer": ("MAP_VERSION", 0x5a, "engine_display_init"),
    "_lot7p_radar_angle": ("MAP_VERSION", -0x833dc, "initialize_engine_tables"),
    "_lot7p_sqrt_table": ("MAP_VERSION", -0x8315c, "project_wall_span"),
    "_lot7p_tables_ready": ("CACHE_BASE", 18, "initialize_engine_tables"),
    "_lot7p_tables_filename": ("TABLES_FILE", 0, "shared_data"),
    "_lot7p_setup_filename": ("TABLES_FILE", 11, "shared_data"),
    "_lot7p_table_block": ("MAP_VERSION", -0x8115c, "initialize_engine_tables"),
    "_lot7p_font": ("MAP_VERSION", -0x9f7dc, "draw_planar_text"),
    "_lot7p_small_font": ("MAP_VERSION", -0x9fbdc, "draw_planar_text"),
    "_lot7p_setup": ("MAP_VERSION", 0x108e, "draw_flat_planes"),
    "_lot7p_setup_extra": ("MAP_VERSION", 0x10f8, "keyboard_axes"),
    "_lot7p_view_width": ("MAP_VERSION", -0x528, "draw_wall_group"),
    "_lot7p_texture_tile": ("MAP_VERSION", 0x10de, "draw_portal_walls"),
    "_lot7p_view_frame_offset": ("MAP_VERSION", -0x518, "draw_wall_columns"),
    "_lot7p_clip_upper": ("MAP_VERSION", -0xc33dc, "draw_rooms"),
    "_lot7p_clip_lower": ("MAP_VERSION", -0xc38dc, "draw_rooms"),
    "_lot7p_palette_filename": ("PALETTE_FILENAME", 0, "shared_data"),
    "_lot7p_palette_loaded": ("MAP_VERSION", 0x110c, "engine_display_init"),
    "_lot7p_shade_count": ("MAP_VERSION", 0x10f0, "draw_wall_columns"),
    "_lot7p_shade_tables": ("MAP_VERSION", -0xd4324, "draw_wall_columns"),
    "_lot7p_rgb_palette": ("MAP_VERSION", -0xd4624, "setup_display"),
    "_lot7p_effect_remap": ("MAP_VERSION", -0x6eedc, "draw_rooms"),
    "_lot7p_current_palette": ("MAP_VERSION", -0x538, "draw_rooms"),
    "_lot7p_translucency": ("CACHE_BASE", 0x17, "engine_shutdown"),
    "_lot7p_translucency_enabled": ("CACHE_BASE", 0x1b, "draw_translucent_column"),
    "_lot7p_serial_irq": ("MAP_VERSION", -0x69c, "serial_init_and_ipx_shutdown"),
    "_lot7p_dos_segment": ("MAP_VERSION", -0x66c, "restore_serial_vectors"),
    "_lot7p_dos_offset": ("MAP_VERSION", -0x6a4, "restore_serial_vectors"),
    "_lot7p_dpmi_segment": ("MAP_VERSION", -0x670, "restore_serial_vectors"),
    "_lot7p_dpmi_offset": ("MAP_VERSION", -0x6a0, "restore_serial_vectors"),
    "_lot7p_total_tile_bytes": ("CACHE_BASE", 8, "initialize_art"),
    "_lot7p_archive_number": ("MAP_VERSION", -0x61c, "initialize_art"),
    "_lot7p_art_version": ("MAP_VERSION", 4, "initialize_art"),
    "_lot7p_tile_count": ("MAP_VERSION", 0x1c, "initialize_art"),
    "_lot7p_first_tile": ("MAP_VERSION", -0xd7994, "initialize_art"),
    "_lot7p_last_tile": ("MAP_VERSION", -0xd7584, "initialize_art"),
    "_lot7p_cache_base": ("CACHE_BASE", 0, "load_palette"),
    "_lot7p_cache_size": ("CACHE_BASE", 4, "load_palette"),
    "_lot7p_cache_cursor": ("MAP_VERSION", 8, "tile_cache"),
    "_lot7p_fifo_head": ("MAP_VERSION", 12, "tile_cache"),
    "_lot7p_fifo_tail": ("MAP_VERSION", 16, "tile_cache"),
    "_lot7p_fifo_offset": ("MAP_VERSION", -0x7b15c, "tile_cache"),
    "_lot7p_fifo_tile": ("MAP_VERSION", -0x72edc, "tile_cache"),
    "_lot7p_tile_log_size": ("MAP_VERSION", -0x7c15c, "initialize_art"),
    "_lot7p_tile_length": ("MAP_VERSION", -0x8015c, "initialize_art"),
    "_lot7p_diagnostic_stage": ("MAP_VERSION", -0x5c4, "timer"),
    "_lot7p_tile_archive": ("MAP_VERSION", -0x6dedc, "initialize_art"),
    "_lot7p_open_archive": ("MAP_VERSION", -0x5c0, "initialize_art"),
    "_lot7p_archive_handle": ("MAP_VERSION", -0x614, "initialize_art"),
    "_lot7p_archive_name": ("MAP_VERSION", -0x5d8, "initialize_art"),
    "_lot7p_tile_file_offset": ("MAP_VERSION", -0x7715c, "initialize_art"),
    "_lot7p_sine": ("SPRITES", -0x1100, "draw_rooms"),
    "_lot7p_tile_widths": ("MAP_VERSION", -0x609d4, "initialize_art"),
    "_lot7p_tile_heights": ("MAP_VERSION", -0x5e9d4, "initialize_art"),
    "_lot7p_tile_cache": ("MAP_VERSION", -0x6cedc, "load_tile"),
    "_lot7p_sprites": ("SPRITES", 0, "load_map"),
    "_lot7p_sector_heads": ("MAP_VERSION", 0x8a, "wall_visibility"),
    "_lot7p_status_heads": ("MAP_VERSION", 0x88c, "save_map_file"),
    "_lot7p_next_sector": ("SPRITES", -0x14300, "wall_visibility"),
    "_lot7p_prev_sector": ("SPRITES", -0x12300, "sprite_lists"),
    "_lot7p_next_status": ("SPRITES", -0xab00, "save_map_file"),
    "_lot7p_prev_status": ("SPRITES", -0x8b00, "sprite_lists"),
    "_lot7p_animation_count": ("MAP_VERSION", 0x20, "animation_advance"),
    "_lot7p_animation_pointers": ("SPRITES", -0xc300, "animation_advance"),
    "_lot7p_animation_goals": ("SPRITES", -0xb300, "animation_advance"),
    "_lot7p_animation_speeds": ("SPRITES", -0xbb00, "animation_advance"),
    "_lot7p_sector_count": ("SECTOR_COUNT", 0, "load_map"),
    "_lot7p_sectors": ("SECTORS", 0, "load_map_file"),
    "_lot7p_walls": ("SECTORS", 0x8000, "load_map_file"),
    # C external, anchor, array offset from anchor, other user of this symbol
    "_lot7p_tile_flags": ("MAP_VERSION", -0x689d4, "initialize_art"),
    "_lot7p_animation_tick": ("MAP_VERSION", -0x610, "draw_rooms"),
    "_lot7p_packet_checksum_table": ("MAP_VERSION", -0xe234c, "init_packet_checksum"),
}


def engine_operands(*sites):
    result = []
    for offset, name in sites:
        symbol = "_lot7p_" + name
        anchor, _, witness = ENGINE_ARRAYS[symbol]
        result.append(Abs32Binding(offset, symbol, anchor, f"src/game/{witness}.asm"))
    return tuple(result)


def animation_operands(counts, pointers, goals, speeds):
    groups = (counts, pointers, goals, speeds)
    names = ("animation_count", "animation_pointers", "animation_goals", "animation_speeds")
    return engine_operands(*sorted((off, name) for group, name in zip(groups, names) for off in group))


def shared_exit(operands, offset, symbol, owner, witness):
    data = tuple(Mixed32Binding("abs32", b.offset, b.symbol, b.define,
                                f"src/game/{witness}.asm") for b in operands)
    return (*data, Mixed32Binding("rel32", offset, symbol, "RETURN_SAVED", f"src/game/{owner}.asm"))


# Distance from the start of the calling routine to the shared restore sequence.
ENGINE_EXITS = {"clip_trace": -0x9556, "project_wall_span": -0x1c6b,
                "keyboard_axes": 0x7176,
                "draw_vga_line": -0x6336, "draw_map_grid": -0x6b25, "view_window": -0xa1ab,
                "draw_planar_text": -0xa699, "screen_text_and_projection": -0xa9c0,
                "can_see": -0x3853, "draw_atlas_text": -0x875, "draw_number": -0xad7,
                "screen_capture": 0x96d5, "communications_interrupts": 596, "report_profile": -6,
                "ipx_nodes": -0x8f29, "prepare_serial_buffers": -0x5814,
                "load_map_file": -2875, "save_map_file": -3303,
                "set_vesa_mode": -0x175e, "setup_copy_display": -0xbde8,
                "setup_display": 45577, "copy_display_buffer": -69803,
                "load_palette": 0xb3dc, "remap_palette": -0x10dc0,
                "init_packet_checksum": 0x194, "animation_advance": 0x61f9, "sprite_lists": 0x5c59,
                "drag_point": -0x49a0, "load_tile": 0x9e35, "tile_cache": 0x6a6, "initialize_art": 0x9d1d}
# Distances to the runtime vary by edition. Calls in a single family
# move together relative to its base procedure.
ENGINE_RUNTIME_CALLS = {
    "WRITE_PORT_WORD": ("WRITE_PORT_WORD", 0),
    "STRING_LENGTH": ("STRING_LENGTH", 0),
    "RESTORE_DS": ("RESTORE_DS", 0), "PRINT_FORMATTED": ("PRINT_FORMATTED", 0),
    "GET_INTERRUPT_VECTOR": ("GET_INTERRUPT_VECTOR", 0), "READ_PORT": ("READ_PORT", 0),
    "PRINT_ERROR": ("PRINT_ERROR", 0), "COPY_BYTES": ("COPY_BYTES", 0),
    "WRITE_FILE": ("OPEN_FILE", 0x36c),
    "SEEK_STREAM": ("SEEK_STREAM", 0), "READ_ITEMS": ("SEEK_STREAM", 385),
    "FILL_PATTERN": ("SEEK_STREAM", 847),
    "RESET_SPRITES": ("RESET_SPRITES", 0), "LINK_SPRITE": ("RESET_SPRITES", 216),
    "FILL_BYTES": ("ALLOCATE_BYTES", 0x6b), "FREE_MEMORY": ("ALLOCATE_BYTES", 0x3b0),
    "DISABLE_INTERRUPTS": ("INTERRUPT_GUARD", 0), "SET_INTERRUPT_VECTOR": ("INTERRUPT_GUARD", 2),
    "ENABLE_INTERRUPTS": ("INTERRUPT_GUARD", 47),
    "FILE_LENGTH": ("OPEN_FILE", 0x53f), "SET_SHADE_TABLE": ("SET_SHADE_TABLE", 0),
    "SET_TRANSLUCENCY_TABLE": ("SET_SHADE_TABLE", 0x54d),
    "OPEN_FILE": ("OPEN_FILE", 0), "CLOSE_FILE": ("OPEN_FILE", 0x339),
    "SEEK_FILE": ("OPEN_FILE", 0x5b3), "READ_FILE": ("OPEN_FILE", 0x269),
    "NORMALIZE_PATH": ("NORMALIZE_PATH", 0), "ALLOCATE_BYTES": ("ALLOCATE_BYTES", 0),
    "DPMI_REGISTERS": ("DPMI_REGISTERS", 0), "SIMULATE_INTERRUPT": ("DPMI_REGISTERS", 30),
}
MAP_FILE_ARGUMENTS = {"OPEN_FILE", "CLOSE_HANDLE", "RESTORE_MAP_REGISTERS", "CODE_BASE", "MAP_VERSION",
                      "SECTOR_COUNT", "WALL_COUNT", "SECTORS", "WALLS", "SPRITES"}
# The assembly names six individual members in the keyboard and shade tables.
ROOM_FIELDS = {
    "PROFILE_INDEX": ("diagnostic_stage", 0), "VIEW_X": ("view_x", 0), "VIEW_Y": ("view_y", 0),
    "VIEW_Z": ("view_z", 0), "VIEW_HORIZON": ("view_center_y", 0), "VIEW_ANGLE": ("view_angle", 0),
    "VIEW_SECTOR_PTR": ("view_sector", 0), "TICK_COUNT": ("tick", 0), "ANIMATION_TICK": ("animation_tick", 0),
    "SINE_TABLE": ("sine", 0), "VIEW_COS": ("view_cos", 0), "VIEW_SIN": ("view_sin", 0),
    "UNSCALED_HORIZON": ("unscaled_horizon", 0), "VIEW_WIDTH": ("view_width", 0),
    "HORIZON_SCALE": ("width_ratio", 0), "VIDEO_GATE": ("mode_change", 0),
    "LEFT_SHIFT_KEY": ("input_state", 42), "RIGHT_SHIFT_KEY": ("input_state", 54),
    "LEFT_BRACKET_KEY": ("input_state", 26), "PAN_STEP": ("pan_step", 0),
    "RIGHT_BRACKET_KEY": ("input_state", 27), "PAN_DISTANCE": ("pan_distance", 0),
    "PAN_REVERSED": ("copy_page", 0), "VIDEO_MODE": ("requested_mode", 0), "BASE_SHADE": ("current_palette", 0),
    "FORWARD_DRAW_TABLE": ("shade_tables", 56), "BACKWARD_DRAW_TABLE": ("shade_tables", 60),
    "SECTOR_COUNT": ("sector_count", 0), "VISITED_SECTORS": ("visited_sectors", 0),
    "INITIAL_UPPER_Y": ("initial_upper", 0), "CLIP_UPPER_Y": ("clip_upper", 0),
    "INITIAL_LOWER_Y": ("initial_lower", 0), "CLIP_LOWER_Y": ("clip_lower", 0),
    "COLUMN_DEPTH": ("column_depth", 0), "OPEN_COLUMNS": ("open_columns", 0), "SCAN_COUNT": ("scan_count", 0),
    "WALL_GROUP_COUNT": ("wall_group_count", 0), "MASKED_SCAN_COUNT": ("masked_scan_count", 0),
    "OCCLUSION_COUNT": ("occlusion_count", 0), "SAVED_CLIP_COUNT": ("saved_clip_count", 0),
    "VISIBLE_SPRITE_COUNT": ("visible_sprite_count", 0), "GROUP_COMPARED": ("effect_remap", 0),
    "RECORD_VISIBLE_WALLS": ("record_walls", 0), "GROUP_FIRST_SCAN": ("group_first", 0),
    "SCAN_WALL": ("scan_wall", 0), "VISIBLE_WALLS": ("wall_visibility", 0), "NEXT_SCAN": ("next_scan", 0),
    "GROUP_LAST_SCAN": ("group_last", 0),
}


PROJECT_FIELDS = {
    "WALL_X": ("walls", 0), "VIEW_X": ("view_x", 0), "WALL_Y": ("walls", 4), "VIEW_Y": ("view_y", 0),
    "WALL_POINT2": ("walls", 8), "WALL_NEXT_SECTOR": ("walls", 20), "WALL_FLAGS": ("walls", 10),
    "VISITED_SECTORS": ("visited_sectors", 0), "SQRT_TABLE": ("sqrt_table", 0),
    "SECTOR_STACK_COUNT": ("sector_stack_count", 0), "SECTOR_STACK": ("sector_stack", 0),
    "VIEW_SIN": ("view_sin", 0), "VIEW_COS": ("view_cos", 0), "VIEW_WIDTH": ("view_width", 0),
    "SCAN_COUNT": ("scan_count", 0), "SCAN_LEFT": ("scan_left", 0), "SCAN_LEFT_DEPTH": ("scan_left_depth", 0),
    "SCAN_RIGHT": ("scan_right", 0), "SCAN_RIGHT_DEPTH": ("scan_right_depth", 0),
    "SCAN_SECTOR": ("scan_sector", 0), "SCAN_WALL": ("scan_wall", 0), "SCAN_LEFT_VIEW_X": ("scan_left_x", 0),
    "SCAN_LEFT_VIEW_DEPTH": ("scan_left_z", 0), "SCAN_RIGHT_VIEW_X": ("scan_right_x", 0),
    "SCAN_RIGHT_VIEW_DEPTH": ("scan_right_z", 0),
}


ENGINE_ARGUMENTS = {
    "intersect_segments": set(),
    "clip_move": {"SECTOR_QUEUE", "SECTOR_COUNT"},
    "clip_trace": {"SECTOR_QUEUE", "SECTOR_COUNT"},
    "project_wall_span": set(PROJECT_FIELDS) | {"PROJECT_WALL_RETURN"},
    "draw_rooms": set(ROOM_FIELDS) | {"PATCH_DRAW_TABLE", "UPDATE_SECTOR", "SCAN_VISIBLE_SECTORS",
                                      "COMPARE_WALL_GROUPS", "DRAW_WALL_GROUP", "DRAW_PORTAL_WALLS"},
    "setup_display": {"FUNCTION_21AAF", "FUNCTION_21C7C", "FUNCTION_21D00", "RESTORE_REGISTERS",
                      "CODE_BASE", "DISPLAY_HEIGHT", "REQUESTED_DISPLAY_MODE", "DISPLAY_COPY_MODE",
                      "COPY_FLAGS", "COPY_PHASE", "COPY_PAGE", "RGB_PALETTE", "DRAW_MODE"},
    "copy_display_buffer": {"WRITE_PORT_WORD", "RETURN_FIVE_REGISTERS", "CODE_BASE", "COPY_PHASE",
                            "VESA_BANK_SHIFT", "CURRENT_VESA_BANK"},
    "measure_retrace": {"CODE_BASE"},
    "keyboard_axes": {"INPUT_TICK_EPILOGUE", "STRAFE_MODIFIER_KEY", "KEY_STATE", "LEFT_KEY", "RIGHT_KEY",
                      "FORWARD_KEY", "BACKWARD_KEY", "TURN_AXIS", "STRAFE_AXIS", "FORWARD_AXIS"},
    "view_window": {"MAP_VERSION", "SECTORS", "SPRITES", "SECTOR_COUNT"},
    "draw_vga_line": {"SCREEN_HEIGHT", "VIDEO_OFFSET"}, "draw_map_grid": {"SCREEN_HEIGHT"},
    "vga_modes": {"SCREEN_HEIGHT", "SAVED_MODE_HEIGHT"},
    "draw_planar_text": {"SPRITES"},
    "screen_text_and_projection": {"MAP_VERSION", "SPRITES", "SECTOR_COUNT", "STRING_LENGTH"},
    "draw_atlas_text": {"LOAD_TILE", "RESTORE_REGISTERS", "TILE_CACHE_OFFSETS", "DRAW_MODE",
                        "FRAMEBUFFER", "DISPLAY_BANK"},
    "draw_number": {"DRAW_ATLAS_TEXT", "RESTORE_REGISTERS"},
    "screen_capture": {"MAP_VERSION", "MODE_HEIGHT", "OPEN_FILE", "CAPTURE_NAME"},
    "can_see": {"SECTORS", "SECTOR_QUEUE"},
    "communications_interrupts": {"MAP_VERSION", "RESTORE_DS", "READ_PORT"},
    "timing_and_box_test": {"MAP_VERSION"},
    "report_profile": {"MAP_VERSION", "ENGINE_LABELS", "PRINT_FORMATTED", "ROW_FORMAT"},
    "ipx_init": {"MAP_VERSION", "ALLOC_FAILURE", "PRINT_ERROR", "GET_INTERRUPT_VECTOR",
                 "SET_INTERRUPT_VECTOR", "TIMER_HANDLER"},
    "serial_shutdown": {"MAP_VERSION", "SET_INTERRUPT_VECTOR", "READ_PORT"},
    "ipx_and_serial_send": {"MAP_VERSION", "COPY_BYTES"},
    "send_game_packet": {"MAP_VERSION", "DISABLE_INTERRUPTS", "READ_PORT"},
    "prepare_serial_buffers": {"MAP_VERSION", "ALLOCATION_ERROR", "PRINT_ERROR", "SERIAL_TEMPLATE", "COPY_BYTES"},
    "dos_memory_and_interrupt": {"MAP_VERSION", "DPMI_REGISTERS", "FILL_BYTES"},
    "serial_init_and_ipx_shutdown": {"MAP_VERSION", "SET_INTERRUPT_VECTOR"},
    "control_packets": {"MAP_VERSION"},
    "ipx_nodes": {"MAP_VERSION", "COPY_BYTES"},
    "load_map_file": MAP_FILE_ARGUMENTS | {"READ_FILE", "INITIALIZE_SPRITE_LISTS", "INSERT_SPRITE",
                                           "SPRITE_VISIBILITY", "WALL_VISIBILITY", "SPRITE_STATUS", "SPRITE_SECTOR"},
    "save_map_file": MAP_FILE_ARGUMENTS | {"WRITE_FILE", "STATUS_SPRITE_HEADS", "NEXT_STATUS_SPRITE"},
    "load_map": {"MAP_FILE", "MAP_OFFSETS", "SEEK_FILE", "READ_ITEMS", "RESET_SPRITES", "CLEAR_DWORDS",
                 "LINK_SPRITE", "MAP_VERSION", "SPRITE_LISTS", "SECTOR_COUNT", "SECTORS", "SPRITES"},
    "set_vesa_mode": {"FILL_BYTES", "INT386X", "RETURN_FIVE_REGISTERS_WITH_LOCALS", "CODE_BASE",
                      "REAL_MODE_REGISTERS", "REAL_MODE_EAX", "REAL_MODE_ECX", "REAL_MODE_ES", "VESA_BANK_SHIFT"},
    "setup_copy_display": {"SET_VESA_MODE", "REPORT_MODE_ERROR", "CODE_BASE", "VIDEO_MODE_ERROR"},
    "engine_shutdown": {"FUNCTION_1F0CD", "FUNCTION_1F095", "FUNCTION_22A60", "SET_INTERRUPT_VECTOR",
                        "DISABLE_INTERRUPTS", "ENABLE_INTERRUPTS", "CLOSE_HANDLE", "FREE_MEMORY", "CODE_BASE",
                        "VIDEO_READY", "VIDEO_DRIVER", "INPUT_DEVICE", "INPUT_DEVICE_READY", "SAVED_TIMER_SELECTOR",
                        "SAVED_TIMER_OFFSET", "SAVED_KEYBOARD_SELECTOR", "SAVED_KEYBOARD_OFFSET",
                        "SAVED_DIVIDE_SELECTOR", "SAVED_DIVIDE_OFFSET", "RESOURCE_HANDLE", "PALETTE_ALLOCATION",
                        "FRAMEBUFFER_ALLOCATION"},
    "draw_translucent_pass": {"DRAW_TRANSLUCENT_COLUMN", "CLIP_LOWER_Y", "CLIP_UPPER_Y", "TILE_WIDTHS",
                              "TILE_HEIGHTS", "VIEW_LEFT", "DRAW_MODE", "TEXTURE_TILE"},
    "initialize_engine_tables": {"INTEGER_SQUARE_ROOT", "OPEN_HANDLE", "READ_HANDLE", "CLOSE_HANDLE",
                                 "INITIALIZE_VIEW_TABLE", "CODE_BASE", "TABLES_READY", "SQUARE_ROOT_TABLE",
                                 "TABLES_FILE", "SINE_TABLE", "TABLE_BLOCK_1", "TABLE_BLOCK_2", "TABLE_BLOCK_3",
                                 "TABLE_BLOCK_4", "SETUP_FILE", "SETUP_BYTES", "SETUP_EXTRA_BYTES",
                                 "SETUP_PARAMETER"},
    "load_palette": {"OPEN_FILE", "FILE_LENGTH", "ALLOCATE_MEMORY", "SET_TRANSLUCENCY_TABLE",
                     "RESET_TILE_CACHE", "READ_FILE", "SET_SHADE_TABLE", "CLOSE_HANDLE",
                     "RESTORE_REGISTERS", "CODE_BASE", "PALETTE_LOADED", "PALETTE_FILENAME",
                     "SHADE_COUNT", "TRANSLUCENCY_ENABLED", "TRANSLUCENCY_TABLE", "CACHE_AVAILABLE",
                     "CACHE_MEMORY", "RGB_PALETTE", "SHADE_TABLES", "CURRENT_PALETTE"},
    "remap_palette": {"ALLOCATE_MEMORY", "RESET_TILE_CACHE", "RETURN_FIVE_REGISTERS", "CODE_BASE",
                      "PALETTE_LOADED", "SHADE_TABLES", "SHADE_COUNT", "CACHE_AVAILABLE", "CACHE_MEMORY"},
    "setup_effect_palette": {"REMAP_PALETTE", "CODE_BASE", "EFFECT_REMAP", "BASE_PALETTE",
                             "BASE_PALETTE_GREEN", "BASE_PALETTE_BLUE", "RED_SHADE_TABLE", "BLUE_SHADE_TABLE"},
    "load_tile": {"MAP_VERSION", "OPEN_FILE"},
    "initialize_art": {"MAP_VERSION", "CACHE_BASE", "OPEN_FILE", "NORMALIZE_PATH", "ALLOCATE_BYTES"},
    "install_serial_vectors": {"MAP_VERSION", "DPMI_REGISTERS", "SERIAL_HANDLER"},
    "restore_serial_vectors": {"MAP_VERSION", "SIMULATE_INTERRUPT", "INTERRUPT_REGISTERS"},
}
SERIAL_HANDLER = Mixed32Binding("abs32", 153, "lot7p_serial_handler_", "SERIAL_HANDLER",
                                "src/game/communications_interrupts.asm")
IPX_HANDLER = Mixed32Binding("abs32", 432, "lot7p_ipx_receive_interrupt_", "TIMER_HANDLER",
                             "src/game/communications_interrupts.asm")
ENGINE_CALLS = {
    "clip_move": {"BUILD_CLIP_LINES": 0x349, "TRACE_CLIP_LINES": 0xd8a,
                  "NUDGE_FROM_CLIP_LINE": 0xc2b, "POINT_IN_SECTOR": -0x4cc3, "MOVE_RETURN": -0x323},
    "clip_trace": {"TRACE_RETURN": -0x8a63},
    "draw_rooms": {"UPDATE_SECTOR": 0xca94, "SCAN_VISIBLE_SECTORS": 0x461, "COMPARE_WALL_GROUPS": 0x935,
                   "DRAW_WALL_GROUP": 0xa2a, "DRAW_PORTAL_WALLS": 0x187a},
    "setup_display": {"FUNCTION_21AAF": 51828, "FUNCTION_21C7C": 52289, "FUNCTION_21D00": 52421},
    "view_window": {"LOAD_TILE": -0xa5a4},
    "draw_map_grid": {"DRAW_VGA_LINE": -0x7ef},
    "draw_atlas_text": {"LOAD_TILE": -0xfcf},
    "draw_number": {"DRAW_ATLAS_TEXT": -0x262},
    "screen_capture": {"CAPTURE_RETURN": -0x367},
    "can_see": {"INTERSECT_SEGMENTS": 0xddb},
    "ipx_init": {"INITIALIZE_NETWORK_STATE": 0x1802, "ALLOCATE_DOS_MEMORY": 0xf3f,
                 "INITIALIZE_NODE": 0xc6c, "CALL_REAL_MODE_INTERRUPT": 0xf7f},
    "serial_shutdown": {"RESTORE_SERIAL_STATE": 0x117d},
    "ipx_and_serial_send": {"CALL_REAL_MODE_INTERRUPT": 0x865},
    "send_game_packet": {"QUEUE_SERIAL_BYTE": -0x6c7, "PACKET_CHECKSUM": 0x5fb, "SEND_IPX": -0x930},
    "prepare_serial_buffers": {"ALLOCATE_DOS_MEMORY": -0x8c3},
    "dos_memory_and_interrupt": {},
    "ipx_nodes": {"CALL_REAL_MODE_INTERRUPT": 0x313},
    "control_packets": {"SEND_GAME_PACKET": -0x869, "REGISTER_NODE": -0xc47, "UNREGISTER_NODE": -0xa06},
    "serial_init_and_ipx_shutdown": {"INSTALL_SERIAL": 0x12c1},
    "load_map": {},
    "load_map_file": {"INITIALIZE_SPRITE_LISTS": 0x5bc5, "INSERT_SPRITE": 0x5c9d},
    "setup_copy_display": {"SET_VESA_MODE": -272},
    "engine_shutdown": {"FUNCTION_1F0CD": 37650, "FUNCTION_1F095": 37594, "FUNCTION_22A60": 52389},
    "draw_translucent_pass": {"DRAW_TRANSLUCENT_COLUMN": 0xd03},
    "initialize_engine_tables": {"INTEGER_SQUARE_ROOT": 0x24f8, "INITIALIZE_VIEW_TABLE": 0xbc49},
    "load_palette": {"RESET_TILE_CACHE": 0x12fa},
    "remap_palette": {"RESET_TILE_CACHE": -0xb78e},
    "setup_effect_palette": {"REMAP_PALETTE": -0x410},
    "initialize_art": {"RESET_TILE_CACHE": -0x3c5},
    "install_serial_vectors": {"PREPARE_SERIAL_BUFFERS": 0x179},
    "restore_serial_vectors": {},
    "load_tile": {"ALLOCATE_TILE": -0x25d},
    "sector_and_input": {"POINT_IN_SECTOR": -0x5c98},
    "tile_copy": {"LOAD_TILE": -0xe91},
    "sprite_movement": {"UPDATE_SECTOR": 0x2911, "CHANGE_SPRITE_SECTOR": 0x603, "CLIP_MOVE": 0x193c},
}
ENGINE_MIXED = ENGINE_EXITS.keys() | ENGINE_CALLS.keys()


def engine_calls(arrays, *transfers, witnesses=None, pointers=()):
    sites = engine_operands(*((off, name) for name, offsets in arrays.items() for off in offsets))
    # When the usual witness is the routine being compiled, use another
    # independent reference to that same array.
    witnesses = witnesses or {}
    result = list(pointers)
    for b in sites:
        owner = witnesses.get(b.symbol.removeprefix("_lot7p_"))
        target = f"src/game/{owner}.asm" if owner else b.target_source
        result.append(Mixed32Binding("abs32", b.offset, b.symbol, b.define, target))
    for name, define, owner, offsets in transfers:
        for site in offsets:
            symbol = name if name == "__GETDS" else f"lot7p_{name}_"
            result.append(Mixed32Binding("rel32", site, symbol, define, f"src/game/{owner}.asm"))
    return tuple(sorted(result, key=lambda b: b.offset))


def sprite_operands():
    # The two list families have identical loops. Group sites by symbol
    # inside reset, insertion, removal and change. Offsets in fields of the
    # array records stay in LEDATA and are checked separately.
    result = []
    for index, name in enumerate(("sector", "status")):
        for stride, heads, prev, after, sprites in (
            (0x67, [0x10, 0x21], [0x35, 0x61], [0x40, 0x68], [0x4d]),
            (0x9f, [0xfc, 0x112, 0x123, 0x14c, 0x16f], [0x131, 0x13e, 0x164],
             [0x11d, 0x154], [0x181]),
            (0xe0, [0x272, 0x283, 0x2d0, 0x2f6, 0x305], [0x28f, 0x2c1, 0x2c9, 0x2e0, 0x2ed],
             [0x27c, 0x29e, 0x2a6, 0x2b2, 0x2fe], [0x255, 0x312]),
            (0x50, [], [], [], [0x427]),
        ):
            for group, field in ((heads, name + "_heads"), (prev, "prev_" + name),
                                 (after, "next_" + name), (sprites, "sprites")):
                for offset in group:
                    binding, = engine_operands((offset + stride * index, field))
                    result.append(Mixed32Binding("abs32", **vars(binding)))
    result.append(Mixed32Binding("rel32", 0xd4, "lot7p_return_five_", "RETURN_SAVED",
                                 "src/game/install_serial_vectors.asm"))
    for proc, sites in (("insert_sector", (0xe7, 0x446)), ("insert_status", (0xdf, 0x496)),
                        ("remove_sector", (0x239, 0x43a)), ("remove_status", (0x232, 0x48a))):
        for site in sites:
            result.append(Mixed32Binding("rel32", site, f"lot7p_{proc}_", "LOCAL_PUBLIC",
                                         "src/game/sprite_lists.asm"))
    return tuple(sorted(result, key=lambda item: item.offset))


ENGINE_MODULES = {
    "clip_move": (
        bytes.fromhex("56575583ec2850525131d2895424248b4424448b4c244809c80f84220300008b74244489cf89f0c1f80e8b"
                      "5424088b1201c28954241c89c8c1f80e8b5424048b1201c28954241831c08a442458508b6c2458558b4424"
                      "58508b542458528b4424100fbf00508b4c242c518b1b8b54241c8b128b4424208b008b4c2434e800000000"
                      "31d28954242cc7442430030000008b4424448b6c244809e80f841502000066837c242c000f8c0902000066"
                      "837c2430000f8efd0100008d442410508d442418508b54240c8b128b4424108b008b5c244c89e9e8000000"
                      "008944242c6685c00f8cb2010000988b2c85000000002b2c85000000008b1485000000008b1c8500000000"
                      "29da8954240c89ea0fafd58b44240c0fafc001d009c074317902f7d80fbdc883f90b7d0f8b048500000000"
                      "c1e80ae91600000080e90980e1fed3e88b048500000000d0e9d3e0c1e80a89c189eac1e20e89d0c1fa1ff7"
                      "f989c38b54240cc1e20e89d0c1fa1ff7f98b54241c2b5424140fafd3895424208b5424182b5424100fafd0"
                      "03542420c1fa070fafdac1fb07895c24440fafc2c1f8078944244889f0c1f8060fafe889f8c1f8060faf44"
                      "240c01c5896c24280fbf542430eb5b0fbf0455000000008b1c85000000008b0c850000000029cb89d989f3"
                      "c1fb060fafcb8b1c85000000002b1c850000000089f8c1f8060fafc301c1837c2428000f9cc025ff000000"
                      "89c385c90f9cc025ff00000039c30f85250100004283fa037e9f8b442444c1f80e8b54241401c28954241c"
                      "8b442448c1f80e8b54241001c2895424180fbf4c242c8d44241c8d54241889cbe8000000008b44241c2b44"
                      "2414c1e00e894424448b4424182b442410c1e00e8944244866837c243003750c0fbf044d00000000894424"
                      "240fbf4424308b54242c66891445000000008b4424148b54240889028b4424108b5424048902ff4c2430e9"
                      "dbfdffffbf0100000031c9eb308d34090fbf9e000000008b5424048b128b4424088b00e80000000083f801"
                      "750f668b86000000008b1424668902eb51410fbf050000000039c17cc56683ff01753131c9eb220fbfd98b"
                      "5424048b128b4424088b00e80000000083f80175088b0424668908eb1a410fbf050000000039c17cd36683"
                      "ff0175088b042466c700ffff8b44242483c434e900000000"),
        engine_calls({"clip_x2": (233, 456), "clip_x1": (240, 463), "clip_y2": (247, 482),
                      "clip_y1": (254, 489), "sqrt_table": (297, 320), "hit_lines": (449, 659),
                      "clip_objects": (638,), "sector_queue": (707, 736), "queue_count": (752,),
                      "sector_count": (807,)},
                     ("build_clip_lines", "BUILD_CLIP_LINES", "clip_build", (125,)),
                     ("trace_clip_lines", "TRACE_CLIP_LINES", "clip_trace", (212,)),
                     ("nudge_from_clip_line", "NUDGE_FROM_CLIP_LINE", "clip_trace", (592,)),
                     ("point_in_sector", "POINT_IN_SECTOR", "point_in_sector", (724, 786)),
                     ("return_move", "MOVE_RETURN", "near_tag", (837,)))),
    "clip_trace": (
        bytes.fromhex("5156575583ec1089c1895c240831db895c240431ed0fbf4424088b1c85000000003b1c85000000007e05bd"
                      "010000000fbf4424088b1c85000000003b1c85000000007d05bdffffffff0fbf4424088b1c85000000003b"
                      "1c85000000007e08c7442404ffffffff0fbf4424088b1c85000000003b1c85000000007d08c74424040100"
                      "00000fbf5c24088b049d000000002b049d0000000009c07902f7d889c68b049d000000002b049d00000000"
                      "09c07902f7d839c60f9ec030e4668944240c0fbf4424088b1c85000000008b34850000000029f389de8b1a"
                      "8b3c850000000029fb0faff38934248b34850000000029fe8b192b1c85000000000fafde8b042429d889c3"
                      "85db0f8f0000000066837c240c0075088b4424040101eb02012a8074240c010fbf4424088b3c8500000000"
                      "2b3c85000000008b1a8b34850000000029f30faffb8b1c850000000029f389de8b192b1c85000000000faf"
                      "de29df89fbeba356575583ec348944242489542428c1fb0e01d889442410c1f90e01ca895424148b542444"
                      "89028b4424148b5424488902c744242cffffffff31db895c2430e9ea010000988b14850000000089542420"
                      "8b1485000000008954241c8b148500000000895424088b0485000000008944240c2b5424208b4424288b4c"
                      "241c29c889d60faff08b5c24242b5c24208b44240c29c80fafd829de8b5c241429cb0fafda8b7c24102b7c"
                      "24200faff829fb85f60f8c7501000085db0f8d6d0100008b5c24102b5c24248b7c241c2b7c242889d90faf"
                      "cf894c24048b6c24202b6c24248b7c24142b7c24280fafef8b4c240429e9890c248b6c240c2b6c24280faf"
                      "eb8b5c24088b4c242429cb0fafdf29dd89eb833c24000f8f1201000085ed0f8e0a0100008b5c24282b5c24"
                      "1489d70faffb89cb2b5c24100fafc329c70f84ec000000bd000100008b4424102b44242489f389f9f7ebf7"
                      "f98b54242401c2895424188b4424142b44242889f389f9f7ebf7f98b54242801c28b5c24082b5c242089d0"
                      "8b4c241c29c80fafd8895c24048b5c24182b5c24208b44240c29c80fafc38b5c240429c389d84e4d85ed7d"
                      "1e8b4424248b54244489028b4424288b54244889020fbf442430e97d00000085db0f8e74ffffff8b442424"
                      "2b44241809c07902f7d889c38b44242829d009c07902f7d88d34038b4424248b5c24442b0309c07902f7d8"
                      "89c38b4424288b4c24482b0109c07902f7d801d839c67d148b4424188b5c2444890389118b442430894424"
                      "2cff4424308b442430663b05000000000f8c05feffff0fbf44242c83c434e900000000"),
        engine_calls({"clip_x1": (36, 62, 146, 205, 244, 304, 338, 422),
                      "clip_x2": (29, 55, 139, 198, 297, 444),
                      "clip_y1": (88, 117, 168, 218, 313, 433),
                      "clip_y2": (81, 110, 161, 233, 325, 455),
                      "clip_count": (915,)},
                     ("return_nudge", "RETURN_GREATER", "draw_flat_planes", (262,)),
                     ("return_trace", "TRACE_RETURN", "draw_wall_columns", (934,)))),
    "project_wall_span": (
        bytes.fromhex("535156575583ec1c50520fbfc2c1e0058b88000000008b150000000029d1894c24108ba8040000008b1d"
                      "0000000029dd0fbf8808000000c1e1058bb10000000029d6897424148b890400000029d9894c2418668b"
                      "b0140000006685f60f8cab000000f6800a000000200f859e0000000fbfc680b800000000000f858e0000"
                      "008b4424148b5c241029d889c30fafd889c829e80fafc001d809c074317902f7d80fbdc883f90b7d0f8b"
                      "048500000000c1e80ae91600000080e90980e1fed3e88b048500000000d0e9d3e0c1e80a89c185c07e3b"
                      "8b5c24100faf5c24188b4424140fafc529c389d809c07902f7d8c1e10539c87f1a668b1d000000000fbf"
                      "c366893445000000004366891d000000008b3d000000008b742410f7de8b1d0000000089e8b90e000000"
                      "f7eb9689d3f7ef01f011da0fadd089442408894424208b3d000000008b1d000000008b44241089eeb90e"
                      "000000f7eb9689d3f7ef01f011da0fadd089c58b3d000000008b742414f7de8b1d000000008b442418b9"
                      "0e000000f7eb9689d3f7ef01f011da0fadd08944240c8944241c8b3d000000008b1d000000008b442414"
                      "8b742418b90e000000f7eb9689d3f7ef01f011da0fadd089c189c68b5c24080fafd88b44240c0fafc539"
                      "c37e0731c0e90000000085ed7f0485c97ef189e8f7d88b4c242039c80f8f6f00000039cd7cdd85ed74d9"
                      "8b3d00000000d1ff89c889fb89e9f7ebf7f901c70fbf0500000000c1e00289b800000000837c2420007c"
                      "098d5f018998000000000fbf0500000000c1e0028b98000000008b0d0000000039cb7c098d59ff899800"
                      "0000000fbf0500000000892c8500000000eb4d89f0f7d88b7c241c39f80f8f62ffffff0fbf0500000000"
                      "31d28914850000000089e929f18b5c242001d929f90f8440ffffff01eb89f029e8f7ebf7f98d1c280fbf"
                      "0500000000891c85000000008b7c241c39fe0f8c7e00000089f0f7d839f80f8f0dffffff85f60f8405ff"
                      "ffff8b3d00000000d1ff8b44241c89fb89f1f7ebf7f901c70fbf0500000000c1e0024f89b80000000083"
                      "7c241c007c098d4f018988000000000fbf0500000000c1e0028b98000000008b3d0000000039fb7c098d"
                      "5fff8998000000000fbf050000000089348500000000eb4e3b6c24200f8c91feffff8b1d000000004b0f"
                      "bf0500000000891c850000000089f98b54242029d101e929f10f846afeffff89eb29d389f029e8f7ebf7"
                      "f98d1c280fbf0500000000891c85000000000fbf0d0000000089c8c1e00283b800000000000f8e34feff"
                      "ff83b800000000000f8e27feffff8b98000000003b98000000000f8f15feffff8b5c240466891c4d0000"
                      "00008b1c2466891c4d000000008b5c242089980000000089a8000000008b5c241c89980000000089b000"
                      "000000b80100000066ff0500000000e900000000"),
        engine_calls({
            "walls": (18, 36, 51, 60, 72, 85, 100), "view_x": (24,), "view_y": (42,), "visited_sectors": (116,),
            "sqrt_table": (170, 193), "sector_stack_count": (246, 265), "sector_stack": (257,),
            "view_sin": (271, 318, 357, 406), "view_cos": (283, 324, 369, 412),
            "view_width": (506, 574, 718, 789, 834),
            "scan_count": (527, 559, 594, 626, 673, 741, 774, 809, 842, 889, 903, 1019),
            "scan_left": (536, 552, 568, 587, 635, 940), "scan_left_depth": (601, 680, 914),
            "scan_right": (751, 767, 783, 802, 849, 946), "scan_right_depth": (816, 896, 927),
            "scan_sector": (964,), "scan_wall": (975,), "scan_left_x": (985,), "scan_left_z": (991,),
            "scan_right_x": (1001,), "scan_right_z": (1007,)},
            ("return_span", "RETURN_SAVED", "wall_visibility", (468, 1024)),
            witnesses={"scan_count": "draw_rooms", "sqrt_table": "angle_and_sqrt"})),
    "draw_rooms": (
        bytes.fromhex("56578b74240cc7050000000001000000a300000000891500000000891d0000000089350000000080e507"
                      "66890d000000008b442410a300000000a100000000a3000000000fbfc1050002000025ff0700000fbf04"
                      "4500000000a30000000089c880e407980fbf044500000000a300000000893500000000813d0000000040"
                      "010000741b8b1d000000008d469cb910000000f7eb0fadd083c064a300000000833d00000000000f8407"
                      "01000031d28a152a00000031c0a03600000009d085c07e20803d1a000000007606ff0d00000000803d1b"
                      "00000000762eff0500000000eb26803d1a00000000760a812d0000000000020000803d1b00000000760a"
                      "81050000000000020000833d000000000075508b1d00000000a100000000b918000000f7eb0fadd00105"
                      "000000008b1d00000000a100000000b918000000f7eb0fadd0290500000000833d00000000067564c705"
                      "000000000e000000a138000000eb4e8b1d00000000a100000000b918000000f7eb0fadd0290500000000"
                      "8b1d00000000a100000000b918000000f7eb0fadd0010500000000833d00000000067514c70500000000"
                      "0f000000a13c000000e8000000000fbf0d0000000083c103c1f902bf0000000031c0f3ab8b0d00000000"
                      "be00000000bf00000000f3a58b0d00000000be00000000bf00000000f3a58b0d00000000bf00000000b8"
                      "ffffff7ff3ab8b1d000000008b1500000000a100000000e80000000066a10000000066a30000000031d2"
                      "668915000000006689150000000066891500000000668915000000006689150000000031d28915000000"
                      "00a1000000000fbf00e80000000066a1000000006685c00f8e3501000066833d00000000000f8e270100"
                      "00c70500000000020000000fbfc883c103c1f902bf0000000031c0f3abc605000000000131f6bb010000"
                      "00b501b101eb220fbfd60fbfc3e80000000085c07c06888b0000000039d8750888ae0000000089de430f"
                      "bf050000000039c37cd331dbeb2f80bb000000000075250fbfd60fbfc3e80000000085c07c07c6830000"
                      "00000139d8750bc686000000000189de31db430fbf050000000039c37cc6c70500000000010000000fbf"
                      "d689d0e80000000089d0e800000000803d000000000175310fbf0475000000000fbf1c450000000089da"
                      "c1fa0388d980e107b301d2e3089a000000000fbf04450000000083f8ff75d7668b1d000000004b66891d"
                      "000000000fbfc3668b1445000000006689147500000000668b0445000000006689047500000000e9bcfe"
                      "ffff31f68935000000005f5ec20800"),
        engine_calls({
            "diagnostic_stage": (8, 633, 788, 930), "view_x": (17, 294, 374, 523),
            "view_y": (23, 321, 401, 518), "view_z": (29,), "view_center_y": (35, 154), "view_angle": (45,),
            "view_sector": (54, 512, 590), "tick": (59,), "animation_tick": (64,), "sine": (85, 104),
            "view_cos": (90, 305, 385), "view_sin": (109, 278, 358), "unscaled_horizon": (115,),
            "view_width": (121, 458, 476, 494, 534), "width_ratio": (133,), "mode_change": (160,),
            "input_state": (175, 182, 194, 209, 226, 245), "pan_step": (203, 218),
            "pan_distance": (235, 254, 273, 300, 353, 380), "copy_page": (264,), "requested_mode": (327, 407),
            "current_palette": (336, 416), "shade_tables": (345, 425), "sector_count": (437,),
            "visited_sectors": (448,), "initial_upper": (463,), "clip_upper": (468,), "initial_lower": (481,),
            "clip_lower": (486,), "column_depth": (499,), "open_columns": (540, 620), "scan_count": (549,),
            "wall_group_count": (556, 604, 716, 778, 874, 882), "masked_scan_count": (563,),
            "occlusion_count": (570,), "saved_clip_count": (577,), "visible_sprite_count": (585,),
            "effect_remap": (651, 661, 696, 706, 730, 754, 765), "record_walls": (815,),
            "group_first": (826, 893, 901), "scan_wall": (834,), "wall_visibility": (854,), "next_scan": (862,),
            "group_last": (909, 917)},
            ("set_shade_table", "SET_SHADE_TABLE", "renderer_patch_setup", (430,)),
            ("update_sector", "UPDATE_SECTOR", "sector_and_input", (528,)),
            ("scan_visible_sectors", "SCAN_VISIBLE_SECTORS", "wall_visibility", (598,)),
            ("compare_wall_groups", "COMPARE_WALL_GROUPS", "wall_visibility", (686, 744)),
            ("draw_wall_group", "DRAW_WALL_GROUP", "draw_wall_group", (802,)),
            ("draw_portal_walls", "DRAW_PORTAL_WALLS", "draw_portal_walls", (809,)),
            witnesses={
                "view_z": "draw_flat_planes", "view_center_y": "draw_height_column",
                "animation_tick": "timing_and_box_test", "sine": "draw_automap", "copy_page": "present_frame",
                "current_palette": "draw_clipped_tile", "initial_lower": "draw_masked_wall",
                "initial_upper": "draw_masked_wall", "clip_lower": "draw_flat_planes",
                "clip_upper": "draw_flat_planes", "effect_remap": "screen_capture"})),
    "setup_display": (
        bytes.fromhex("5351525657813d00000000c80000000f8480020000b813000000cd108b1d0000000083fb05740983fb06"
                      "0f85a9000000e800000000ba43000000b834000000eeba40000000b8ff000000eeba40000000b8ff0000"
                      "00eee800000000a300000000ba43000000b834000000eea10000000025ff000000ba40000000eea10000"
                      "0000c1f808ba40000000ee31f6893500000000893500000000893500000000833d0000000006750ae800"
                      "000000e9e5010000bac803000031c0ee31db8a8300000000bac903000025ff000000ee4381fb00030000"
                      "7ce6e9bc010000803d00000000007563bac4030000b804000000eebac5030000b806000000eebad40300"
                      "00b814000000eebad503000031c0eebad4030000b817000000eebad5030000b8e3000000eebac4030000"
                      "b802000000eebac5030000b80f000000eebf00000a00b90040000031c0f3ab803d0000000002751e31db"
                      "bacd03000089d8eebf00000a00b9803e000031c0f3ab4383fb047ce4803d00000000030f8581000000ba"
                      "ce030000b80f000000eebacf030000b805000000eebad4030000b829000000eebad5030000b885000000"
                      "eebac4030000b806000000eebac5030000b848000000eebad4030000b82f000000eebad503000031c0ee"
                      "31dbbace030000b809000000ee89d8c1e004bacf030000eebf00000a00b9803e000031c0f3ab4383fb04"
                      "7cd6803d0000000004756ebad4030000b838000000eebad5030000b848000000eebad4030000b8390000"
                      "00eebad5030000b8a5000000eebad4030000b831000000eebad5030000ec0c09bad5030000ee31dbbad4"
                      "030000b835000000eebad503000089d8eebf00000a00b9803e000031c0f3ab4383fb047cd9bac8030000"
                      "31c0ee31db8a8300000000bac903000025ff000000ee4381fb000300007ce6c70500000000c8000000e9"
                      "00000000"),
        engine_calls(
            {"mode_height": (7, 663), "requested_mode": (30, 159), "mode_change": (92, 108, 124),
             "copy_flags": (141,), "copy_phase": (147,), "copy_page": (153,), "rgb_palette": (188, 637),
             "setup": (219, 327, 366, 508)},
            ("setup_copy_display", "FUNCTION_21AAF", "setup_copy_display", (49,)),
            ("measure_retrace", "FUNCTION_21C7C", "measure_retrace", (87,)),
            ("setup_effect_palette", "FUNCTION_21D00", "setup_effect_palette", (167,)),
            ("return_five", "RETURN_SAVED", "install_serial_vectors", (672,)),
            witnesses={"rgb_palette": "load_palette"})),
    "copy_display_buffer": (
        bytes.fromhex("535156575589d58b150000000001d201c001c28a0d0000000066d3e23a1500000000740f881500000000"
                      "66b8054f6631dbcd10b8c4030000ba02030000e800000000bf00000a0089eeb9401f00008a46048a6606"
                      "c1e0108a068a660283c608890783c7044975e7b8c4030000ba020c0000e8000000008d7501bf00000a00"
                      "b9401f00008a46048a6606c1e0108a068a660283c608890783c7044975e7e900000000"),
        engine_calls(
            {"copy_phase": (9,), "vesa_bank_shift": (21,), "current_bank": (30, 38)},
            ("write_port_word", "WRITE_PORT_WORD", "write_port_word", (62, 114)),
            ("return_palette", "RETURN_SAVED", "wall_visibility", (157,)),
            witnesses={"vesa_bank_shift": "set_vesa_mode"})),
    "measure_retrace": (
        bytes.fromhex("535266bada03eca80875fbeca80874fbb0d2e643e44088c4e44086c425ffff000089c366bada03eca808"
                      "75fbeca80874fb66bada03eca80875fbeca80874fb66bada03eca80875fbeca80874fb66bada03eca808"
                      "75fbeca80874fbb0d2e643e44088c4e44086c425ffff000081c30000010029c389d825ffff000083c002"
                      "c1f8025a5bc3"), ()),
    "keyboard_axes": (
        bytes.fromhex("53515256575531c0a00500000080b80000000000756031c0a00200000080b80000000000761ca1000000"
                      "0083e810a30000000083f8807d0ac7050000000080ffffff31c0a00300000080b800000000000f867c00"
                      "00008b0d0000000083c110890d0000000083f97f7e68c705000000007f000000eb5c31c0a00200000080"
                      "b80000000000761e8b150000000083c20889150000000083fa7f7e0ac705000000007f00000031c0a003"
                      "00000080b80000000000761e8b350000000083ee0889350000000083fe807d0ac7050000000080ffffff"
                      "31c0a00000000080b80000000000761e8b2d0000000083c508892d0000000083fd7f7e0ac70500000000"
                      "7f00000031c0a00100000080b80000000000761e8b1d0000000083eb08891d0000000083fb807d0ac705"
                      "0000000080ffffff8b3d0000000085ff7d178d6f0c892d0000000085ed7e0a31ff893d00000000eb1f8b"
                      "150000000085d27e158d5af4891d0000000085db7d0831f68935000000008b2d0000000085ed7d168d45"
                      "02a30000000085c07e0a31ed892d00000000eb1f8b1d0000000085db7e158d4bfe890d0000000085c97d"
                      "0831ff893d00000000a10000000085c07d198d500289150000000085d27e0c31c0a300000000e9000000"
                      "008b0d0000000085c90f8e000000008d71fe89350000000085f60f8d0000000031ed892d00000000e900"
                      "000000"),
        engine_calls({
            "setup_extra": (9, 25, 69, 121, 167, 213, 259), "input_state": (15, 31, 75, 127, 173, 219, 265),
            "turn_axis": (39, 47, 58, 88, 97, 108, 304, 317, 329, 337, 350, 362),
            "strafe_axis": (136, 145, 156, 182, 191, 202, 368, 380, 392, 400, 413, 425),
            "forward_axis": (228, 237, 248, 274, 283, 294, 430, 443, 454, 465, 482, 498)},
            ("return_six", "RETURN_SAVED", "initialize_art", (459, 503)),
            ("return_six", "RETURN_NONPOSITIVE", "initialize_art", (473,)),
            ("return_six", "RETURN_NONNEGATIVE", "initialize_art", (490,)),
            witnesses={
                "setup_extra": "initialize_engine_tables"})),
    "draw_vga_line": (
        bytes.fromhex("56575583ec145052535185c07d0885db0f8c96050000817c240c800200007c0e817c2404800200000f8d"
                      "7e050000837c2408007d0a833c24000f8c6d0500008b4424088b150000000039d07c093b14240f8e5605"
                      "000031c08a44243466bace0366c1e00866ef8b44240c8b4c240439c80f85930000008b04248b74240839"
                      "f07d0789442408893424837c2408007d0631ed896c24088b04248b150000000039d07c068d42ff890424"
                      "8b04248b5c240829d8408944241489d8c1e30201c3c1e3078b4c240c01cb031d00000000c1fb0381c300"
                      "000a00bace030000b808000000ee83e10780f107b801000000d3e0bacf030000ee89df8b4c241489fea4"
                      "83c74f83c64fe2f7e9a30400008b4424088b342439f00f85060100008b5c240c39d97d08894c240c895c"
                      "2404837c240c007d0631f68974240c817c2404800200007c08c74424047f0200008b4c240c83e107b8ff"
                      "000000d3f88844241c8b4c240483e107b880ff0000d3f8884424208b44240889c3c1e30201c3c1e30703"
                      "5c240c031d00000000c1fb0381c300000a00bace030000b808000000ee8b74240c6683ce078b4c240480"
                      "c90739ce752331c08a44241c31d28a54242021d0bacf030000ee89df31c08a0789df8807e9df030000ba"
                      "cf03000031c08a44241cee89df31c08a0789df880743bacf030000b8ff000000ee29f1c1f90349894c24"
                      "1885c97e1489df89c8c1e902f3ab89c183e103f3aa89f889c3bacf03000031c08a442420eb9f8b7c240c"
                      "85ff7d2039cf741c89f229c20fafd789cb29fb89d0c1fa1ff7fb2944240831ff897c240c8b6c240485ed"
                      "7d268b44240c39e8741e8b14242b54240889eb0fafd529c389d0c1fa1ff7fb29042431ed896c24048b44"
                      "240885c07d263b042474218b5424042b54240c0fafd08b1c2429c389d0c1fa1ff7fb2944240c31ed896c"
                      "2408833c24007d2b8b4424083b042474228b5424042b54240c8b0c240fafd189cb29c389d0c1fa1ff7fb"
                      "2944240431ed892c248b44240c3d800200007c343b442404742e8b14242b542408b87f0200008b4c240c"
                      "29c80fafd08b5c240429cb89d0c1fa1ff7fb01442408c744240c7f020000817c2404800200007c378b44"
                      "240c3b442404742d8b04242b442408ba7f0200008b4c240429ca0fafd089cb2b5c240c89d0c1fa1ff7fb"
                      "010424c74424047f0200008b4424088b150000000039d07c343b0424742f8d5aff89d82b4424088b5424"
                      "048b74240c29f20fafd08b0c242b4c240889d0c1fa1ff7f98d2c06896c240c895c24088b04248b150000"
                      "000039d07c308b4424083b042474278d5aff89da8b0c2429ca8b4424042b44240c0fafd02b4c240889d0"
                      "c1fa1ff7f901442404891c24837c240c007d0b837c2404000f8cc8010000817c240c800200007c0e817c"
                      "2404800200000f8db0010000837c2408007d0a833c24000f8c9f0100008b4424088b2d0000000039e87c"
                      "093b2c240f8e880100008b4424048b5c240c39d87e0429d8eb0689d82b44240440894424188b04248b7c"
                      "240839f87e0429f8eb0589f82b042440894424148b4424183b4424140f8c9b0000008b4424048b4c240c"
                      "39c87d168944240c894c24048b6c24088b042489442408892c248b44240889c3c1e30201c3c1e307035c"
                      "240c031d0000000031f68b04243b4424087e0ac744241080020000eb08c744241080fdffff8b6c2418eb"
                      "3a89df6689f980e10780f107b401d2e466bace03b00866efc1ef038a8700000a00888700000a00037424"
                      "148b44241839c67c0629c6035c2410434d85ed7fc28b4424183b4424140f8d9d0000008b04243b442408"
                      "7d178b6c240c8b4424048944240c896c24048b0424894424088b44240889c3c1e30201c3c1e3078b6c24"
                      "0c01eb031d0000000031f63b6c24047d0ac744241001000000eb08c7442410ffffffff8b6c2414eb3f89"
                      "df6689f980e10780f107b401d2e466bace03b00866efc1ef038a8700000a00888700000a00037424188b"
                      "54241439d67c0629d6035c241081c3800200004d85ed7fbd83c424e900000000"),
        engine_calls({
            "planar_height": (69, 154, 857, 922, 1043), "video_offset": (200, 383, 1180, 1349)},
            ("return_grid", "RETURN_SAVED", "timing_and_box_test", (1456,)))),
    "view_window": (
        bytes.fromhex("53515256575583ec045031ede99900000089eac1e20f89d0c1fa1ff7fb8db00080ffff89f389f00fafc6"
                      "c1f80f8944240489c2f7da89542404b903000000eb1b0faf5c240489cfc1e70f89d889dac1fa1ff7ff01"
                      "c6c1fb0f83c10289e8d1f8c1e002ba0001000029c239d17cd389f2c1e210bbed87640089d0c1fa1ff7fb"
                      "89c28d442d00668990000000008b142429ea81fa400100007d11668b8000000000f7d866890455000000"
                      "00458b1c24d1fb39dd0f8e5affffff83c408e90000000056575589c589d689cfa3000000008915000000"
                      "00891d00000000890d0000000029c343891d0000000089d8bb40010000b91000000089c2c1fa1f0fa5c2"
                      "d3e0f7fba3000000008b1d00000000b840010000b91000000089c2c1fa1f0fa5c2d3e0f7fba300000000"
                      "892d00000000a100000000e80000000031c0eb2189fb29f34389dad1fab96400000029d1890c85000000"
                      "0001cb891c8500000000403b05000000007cd78b1d0000000089f229da89d0c1e00201d0c1e00601e8a3"
                      "000000008b0d0000000081f9400100007d2289c8be01000000eb128934850000000031ff893c85000000"
                      "0001f03d400100007ce75d5f5ec35231d2eb3989d0c1e005668b800c00000098833c8500000000ff7505"
                      "e80000000089d0c1e005668b801800000098833c8500000000ff7505e800000000420fbf050000000039"
                      "c27cbc31d2eb1d89d0c1e005668b801000000098833c8500000000ff7505e800000000420fbf05000000"
                      "0039c27cd831d289d0c1e00201d0c1e0036681b81e00000000047d17668b801000000098833c85000000"
                      "00ff7505e8000000004281fa001000007ccb5ac3"),
        engine_calls({
            "view_angles": (135, 155, 165), "view_left": (201,), "view_top": (207,), "view_right": (213,),
            "view_bottom": (219,), "view_width": (228, 263, 301, 349, 384), "width_ratio": (257,),
            "inverse_width_ratio": (290,), "view_left_copy": (296,), "initial_upper": (333, 357, 408),
            "initial_lower": (342, 417), "view_frame_offset": (378,), "sectors": (447, 475),
            "tile_cache": (455, 483, 527, 585), "sector_count": (499,), "walls": (519,), "wall_count": (543,),
            "sprites": (566, 577)},
            ("return_six", "RETURN_SAVED", "initialize_art", (187,)),
            ("build_view_angles", "LOCAL_PUBLIC", "view_window", (306,)),
            ("load_tile", "LOAD_TILE", "load_tile", (463, 491, 535, 593)))),
    "draw_map_grid": (
        bytes.fromhex("56575583ec1450525166837c2430000f8eb10200008b442404050000010089cbb90e000000f7eb0fadd0"
                      "bfc800000029c785ff7d0231ff8b4424042d000001008b1c24b90e000000f7eb0fadd0bbc800000029c3"
                      "8b150000000039d37c038d5aff3b3d000000000f8db901000085db0f8cb101000039fb0f8ca9010000b8"
                      "0800000066bace0366c1e00866efbace030000b808000000ee89f8c1e00201f8c1e007030500000000c1"
                      "f8030500000a008944240c29fb43895c241030e48864241c8b44240805000001008b1c24b90e000000f7"
                      "eb0fadd0bb4001000029c3895c2418bd0000ffff8b442418894424148b44240829e88b1c24b90e000000"
                      "f7eb0fadd0bb4001000029c3895c241881fb800200000f8d9b00000085db0f8c7900000080cb078b4424"
                      "140c0739c3745abacf03000031c08a44241cee8b4c2414c1f90385c97c3d83f9507d388b7c240c01cf8b"
                      "4c24108a0789c8c1e90288078847508887a00000008887f000000081c740010000e2e789c183e1037407"
                      "880783c750e2f930d28854241c8a4c241880e10780f107b001d2e00844241c0fbf4c2430b800080000d3"
                      "f801c581fd000001000f8e33ffffff81fd000001007c108b54241881fa800200007d0489542414807c24"
                      "1c0074548b5c2414c1fb0385db7c4983fb507d44bacf03000031c08a44241cee8b7c240c01df8b4c2410"
                      "8a0789c8c1e90288078847508887a00000008887f000000081c740010000e2e789c183e1037407880783"
                      "c750e2f98b44240805000001008b1c24b90e000000f7eb0fadd0894424188b4424082d000001008b1c24"
                      "b90e000000f7eb0fadd089442414c744241000000080bd0000ffff8b7c240429ef0faf3c24c1ff0e3b7c"
                      "2410743681ff38ffffff7e2e81ffc80000007f266a08b9c800000029f9bb400100002b5c2418b8400100"
                      "002b44241c89cae800000000897c24100fbf4c2430b800080000d3f801c581fd000001007ea183c420e9"
                      "00000000"),
        engine_calls({
            "planar_height": (86, 99), "video_offset": (163,)},
            ("draw_vga_line", "DRAW_VGA_LINE", "draw_vga_line", (680,)),
            ("return_grid", "RETURN_SAVED", "timing_and_box_test", (714,)))),
    "vga_modes": (
        bytes.fromhex("51525657813d000000005e0100000f8492000000833d0000000000740ac7050000000001000000b81000"
                      "0000cd1031f6893500000000c705000000005e010000bad4030000b80c000000eea100000000c1f80bba"
                      "d5030000eebace03000031c0eebacf030000b80f000000eebace030000b801000000eebacf030000b80f"
                      "000000ee31ff31c0b9006b030066bace0366c1e00866ef66b808ff66efc1e90581c700000a00f3abc705"
                      "000000005e0100005f5e5a59c351525657813d00000000e00100000f8412010000833d0000000000740a"
                      "c7050000000001000000b812000000cd10bad4030000b818000000eebad5030000b84f000000eebad403"
                      "0000b807000000eebad5030000ec25ef0000000c10bad5030000eebad4030000b809000000eebad50300"
                      "00ec25bf000000bad5030000eebe00680100893500000000bad4030000b80c000000eea100000000c1f8"
                      "0bbad5030000eebace03000031c0eebacf030000b80f000000eebace030000b801000000eebacf030000"
                      "b80f000000ee31ffb80800000089f166bace0366c1e00866ef66b808ff66efc1e90581c700000a00f3ab"
                      "bf002d000031c0b90048030066bace0366c1e00866ef66b808ff66efc1e90581c700000a00f3ab893500"
                      "000000c7050000000050010000c70500000000e00100005f5e5a59c35152578b3d00000000c1ff038b15"
                      "0000000081fa5e010000750931c0b9006b0300eb0f81fae0010000752231c0b90048030066bace0366c1"
                      "e00866ef66b808ff66efc1e90581c700000a00f3ab5f5a59c3"),
        engine_operands(
            (6, "mode_height"), (22, "mode_change"), (31, "mode_change"), (50, "video_offset"),
            (56, "planar_height"), (76, "video_offset"), (168, "mode_height"), (187, "mode_height"),
            (203, "mode_change"), (212, "mode_change"), (314, "video_offset"), (330, "video_offset"),
            (461, "video_offset"), (467, "planar_height"), (477, "mode_height"), (495, "video_offset"),
            (504, "mode_height"))),
    "draw_planar_text": (
        bytes.fromhex("56575583ec2452535189442420bace030000b805000000eebacf030000ec25fc00000083c002bacf0300"
                      "00eebace030000b808000000ee807c2444017512c744241c00000000c744240c04000000eb10c744241c"
                      "00000000c744240c0800000031ff897c24188b4424408b6c241801e88a1084d20f84340200008854242c"
                      "8b4c242030ed80e1078d450189442418b80800000029c889c1b801000000d3e048894424288b442408c1"
                      "e0048d04808b5c2420c1fb0301c381c300000a00f6442420070f858600000031ed8b0c246685c97c2bba"
                      "cf030000b8ff000000ee837c240c04750bbacf030000b87c000000ee89df31c08a070fbf042489df8807"
                      "31c08a44242cc1e00301e88b74241c01c68a06bacf03000025ff000000ee837c240c04750f8a06247c25"
                      "ff000000bacf030000ee89df31c08a0789df0fbf442404880783c3504583fd087c84e95401000031ed66"
                      "833c24000f8c810000008d7301837c240c087529bacf0300000fbf442428ee89df31c08a0789df0fbf04"
                      "2488070fbf442428b9ff00000029c189c8eb3a8b44242083e007894424108a4c2410b87c000000d3f8ba"
                      "cf030000ee89df31c08a0789df0fbf04248807b9080000002b4c2410b87c000000d3e0bacf030000ee89"
                      "f731c08a0789f70fbf0424880731c08a44242cc1e00301e80344241c8a088d73018b44242083e007ba08"
                      "00000029c289542424837c240c08754531d288ca8954241088c189d0d3f80fbf5424288954241421d0ba"
                      "cf030000ee89df31c08a0789df0fbf44240488078a4c24248b442410d3e0b9ff0000002b4c241421c8eb"
                      "3288cc80e47c31d288e28954241488c189d0d3f8bacf030000ee89df31c08a0789df0fbf44240488078a"
                      "4c24248b442414d3e0bacf030000ee89f731c08a0789f70fbf442404880783c3504583fd080f8caefeff"
                      "ff8b44240c01442420e9b8fdffffbace030000b805000000eebacf030000ec25fc000000bacf030000ee"
                      "83c430e90000000053515283ec3c89c331c08d14038a0a84c9740b83f8387d06880c0440ebecb52083f8"
                      "387d06882c0440ebf530c0884424386a008d44240450b8b8000000ba0800000031dbb906000000e80000"
                      "000083c43c5a595bc3"),
        engine_calls({
            "small_font": (66,), "font": (84,)},
            ("return_screen_text", "RETURN_SAVED", "draw_wall_columns", (718,)),
            ("draw_planar_text", "LOCAL_PUBLIC", "draw_planar_text", (796,)),
            witnesses={
                "small_font": "screen_text_and_projection", "font": "screen_text_and_projection"})),
    "screen_text_and_projection": (
        bytes.fromhex("5156575589d589de9889c78b1c8500000000b800000200b91200000089c2c1fa1f0fa5c2d3e0f7fb89c3"
                      "8b04bd00000000c1f80889450089fa0fbf3c550000000089f8c1e00201f88b04c5080000008b0d000000"
                      "0029c889060fbf3c550000000089f8c1e00201f80fb63cc50f0000000fbf0455000000000fbf04450000"
                      "00000fafc701c08b3e29c7893e89d889fbb918000000f7eb0fadd089c2a10000000001d089065d5f5e59"
                      "c356575583ec1852535189442418807c2438017512c744241000000000c744241404000000eb10c74424"
                      "1000000000c74424140800000031ff897c240ce9f00000008b44243401e88a0030e48944241c31ed31db"
                      "e9bb0000000fbf44241cc1e00301e80344241031d28a10b90700000029d9b801000000d3e021d085c07e"
                      "0a8b44240489442420eb108b14246685d20f8c7e000000895424208b4c24206685c97c718b74240801ee"
                      "8b7c241801df803d00000000007543bac4030000b802000000ee89f983e103b801000000d3e0bac50300"
                      "00ee0fbf54242089f0c1e00201f0c1e004c1ff0201c7a100000000c1e00e01c781c700000a00eb150fbf"
                      "d189f0c1e00201f0c1e00601c7033d0000000089d08807438b4c241439cb0f8c39ffffff4583fd080f8c"
                      "28ffffff014c2418ff44240c8b442434e8000000008b6c240c39e80f87fbfeffff83c424e90000000052"
                      "8b150000000089d0c1e00201d0c1e00201d04025ffff0000a3000000005ac3"),
        engine_calls({
            "projected_depth": (14,), "projected_x": (45,), "projected_sprite": (61, 93), "sprites": (75, 108),
            "view_z": (81,), "projected_tile": (116,), "tile_heights": (124,), "view_center_y": (156,),
            "small_font": (193,), "font": (211,), "setup": (344,), "video_page": (401,),
            "linear_framebuffer": (435,), "engine_seed": (506, 529)},
            ("strlen", "STRING_LENGTH", "string_tail", (479,)),
            ("return_screen_text", "RETURN_SAVED", "draw_wall_columns", (499,)))),
    "can_see": (
        bytes.fromhex("56575583ec245089d5895c24143b442438750a3b6c243c0f845201000066890d000000008b44244466a3"
                      "0200000031d289542418bf020000008b5c24186639df0f8e290100000fbfc3668b044500000000894424"
                      "2098c1e005668b9000000000668b800200000001d0488944241c89542424e9e00000000fbff0c1e6058b"
                      "8600000000894424108b9e040000000fbf8608000000c1e0058b90000000008b88040000006a008d4424"
                      "08508d442410508d442418505152538b4c242c518b442460508b542460528b44242889ea8b5c243c8b4c"
                      "2460e80000000083f8010f8571000000668bb6140000000fbfde83fbff750731c0e97c0000000fbf5424"
                      "20c1e2058b4424043b82080000007ee53b82140000007ddd89dac1e2053b82080000007ed03b82140000"
                      "007dc831db31d2eb0e0fbfc2663b3445000000007417426639fa7ced6685db750c0fbfc7668934450000"
                      "000047ff4424248b442424663b44241c0f8e11ffffffff442418e9cafeffffb80100000083c428e90000"
                      "0000"),
        engine_calls({
            "sector_queue": (32, 42, 77, 310, 334), "walls": (127, 137, 144, 153, 159, 229),
            "sectors": (92, 99, 262, 270, 283, 291)},
            ("intersect_segments", "INTERSECT_SEGMENTS", "intersect_segments", (213,)),
            ("return_visibility", "RETURN_SAVED", "tile_copy", (376,)))),
    "draw_number": (
        bytes.fromhex("56575583ec1089c789d5894c240c85db7506c6042430eb0e7d08c604242df7dbeb04c604242bb900ca9a"
                      "3b89d889dac1fa1ff7f989c2b90a000000c1fa1ff7f988d025ff00000083c03088442401b900e1f50589"
                      "d889dac1fa1ff7f989c2b90a000000c1fa1ff7f931c088d083c03088442402b98096980089d889dac1fa"
                      "1ff7f989c2b90a000000c1fa1ff7f931c088d083c03088442403b940420f0089d889dac1fa1ff7f989c2"
                      "b90a000000c1fa1ff7f988d025ff00000083c03088442404b9a086010089d889dac1fa1ff7f989c2b90a"
                      "000000c1fa1ff7f931c088d083c03088442405b91027000089d889dac1fa1ff7f989c2b90a000000c1fa"
                      "1ff7f931c088d083c03088442406b9e803000089d889dac1fa1ff7f989c2b90a000000c1fa1ff7f931c0"
                      "88d083c03088442407b96400000089d889dac1fa1ff7f989c2b90a000000c1fa1ff7f931c088d083c030"
                      "8844240889d889dac1fa1ff7f989c2c1fa1ff7f931c088d083c0308844240989d889dac1fa1ff7f931c0"
                      "88d083c0308844240a30db885c240bba010000000fbfda803c1c30750342ebf489d6eb120fbfde0fbfc2"
                      "89d929c18a1c1c885c0c01466683fe0c7ce831c08a442420500fbf4c241089f889ea8d5c2404e8000000"
                      "0083c410e900000000"),
        engine_calls({},
            ("draw_atlas_text", "DRAW_ATLAS_TEXT", "draw_atlas_text", (459,)),
            ("return_text", "RETURN_SAVED", "timing_and_box_test", (467,)))),
    "screen_capture": (
        bytes.fromhex("535152565789c389c183e10780f107be01000000d3e6a10000000001d8813d00000000e0010000751081"
                      "fb004803007c0881eb00480300eb0289c3c1fb03bace030000b804000000eebacf03000031c0ee8dbb00"
                      "000a0031c08a0721f085c00f9fc089c181e1ff000000bacf030000b801000000ee8dbb00000a0031c08a"
                      "0721f085c00f9fc025ff00000001c001c1bacf030000b802000000ee8dbb00000a0031c08a0721f085c0"
                      "0f9fc025ff000000c1e00201c1bacf030000b803000000ee8dbb00000a0031c08a0721f085c00f9fc025"
                      "ff000000c1e00301c8e90000000053515256575583ec2089e7be00000000a5a5a5a40fbf1d00000000b9"
                      "0a00000089d889dac1fa1ff7f983c0308844240689d889dac1fa1ff7f983c23088542407688000000068"
                      "610200008d4424085066ff0500000000e80000000083c40c89c783f8ff750789c2e97f020000813d0000"
                      "0000c80000007544c605080000003fb001a209000000c6050a000000c730d288150b000000b64088350c"
                      "000000a20d000000c6050e000000c888150f000000883542000000a243000000eb64c605080000007fb2"
                      "02881509000000a000000000fec8a20a000000a10000000048c1f80825ff000000a20b000000b6808835"
                      "0c00000088150d000000a000000000a20e000000a100000000c1f80825ff000000a20f00000088354200"
                      "000088154300000089f8ba00000000bb80000000e8000000008b1d0000000081fbc80000007532803d00"
                      "0000000075118b2d00000000c1e50e81c500000a00eb068b2d00000000c744241c00fa0000c744241040"
                      "010000eb1689d8c1e00201d8c1e0078944241cc74424108002000031f631c93b4c241c0f8d94010000ba"
                      "61000000ec0c03ba61000000ee8d5901813d00000000c800000075498d450189442418803d0000000000"
                      "752cbace030000b804000000ee89c883e003bacf030000ee31c08a45008944241489d9f6c30375208b6c"
                      "2418eb1a31c08a45008944241489d9ebed89c8e8000000008944241489d9bb01000000813d00000000c8"
                      "0000007526803d00000000007516bace030000b804000000ee89c883e003bacf030000ee31c08a4500eb"
                      "0789c8e8000000003b442414754e3b4c241c7d4883fb3f7d4389c889cac1fa1ff77c241085d27434438d"
                      "4101813d00000000c800000075208d5501803d0000000000750a89c1a803759a89d5eb9689c189d531c0"
                      "8a02ebb089c1eba7ba61000000ec25fc000000ba61000000ee83fb017f0a817c2414c00000007c3f88d8"
                      "0cc08886000000004681fe00010000752c89f8ba0000000089f3e80000000039f07d1889f8e800000000"
                      "baffffffff66ff0d00000000e91001000031f68a4424148886000000004681fe000100000f857bfeffff"
                      "89f8ba0000000089f3e80000000039f07cbd31f6e962feffffc686000000000c4681fe00010000751489"
                      "f8ba0000000089f3e80000000039f07c9431f6813d00000000c80000007545bac703000031c0ee31c9ba"
                      "c9030000ecc0e0028886000000004681fe00010000751889f8ba0000000089f3e80000000039f00f8c4e"
                      "ffffff31f64181f9000300007cc7eb4631c9eb0583f9307d0b8a8100000000c0e002eb0230c088860000"
                      "00004681fe00010000751889f8ba0000000089f3e80000000039f00f8c06ffffff31f64181f900030000"
                      "7cbe85f67e1689f8ba0000000089f3e80000000039f00f8ce1feffff89f8e80000000031d289d083c420"
                      "e900000000"),
        engine_calls({
            "video_offset": (23,), "mode_height": (31, 334, 428, 440, 473, 483, 531, 648, 751, 844, 1071),
            "capture_name": (236,), "capture_number": (247, 306, 974),
            "pcx_header": (346, 354, 360, 369, 377, 382, 388, 395, 401, 406, 414, 423, 435, 454, 462, 468, 478, 496, 502, 508, 515),
            "setup": (545, 667, 763, 859), "video_page": (554,), "linear_framebuffer": (571,),
            "effect_remap": (928, 944, 991, 1011, 1035, 1052, 1102, 1118, 1174, 1190, 1227),
            "planar_palette": (1161,)},
            ("return_pixel", "RETURN_SAVED", "install_serial_vectors", (220,)),
            ("open_handle", "OPEN_FILE", "open_handle", (311,)),
            ("write_handle", "WRITE_FILE", "write_handle", (525, 951, 1018, 1059, 1125, 1197, 1234)),
            ("read_planar_pixel", "LOCAL_PUBLIC", "screen_capture", (734, 802)),
            ("close_handle", "CLOSE_FILE", "close_handle", (962, 1249)),
            ("return_capture", "CAPTURE_RETURN", "initialize_art", (1261,)))),
    "draw_atlas_text": (
        bytes.fromhex("56575583ec1c5052530fbfc1833c8500000000ff7505e8000000000fbfc18b04850000000089442414c7"
                      "44240c04000000803d00000000017508c744240c0100000031f689742410e9a1010000803d0000000000"
                      "75388b442404c1e0048d04808b5c2408c1fb0201d88b6c2410c1e50e0500000a0001c58a442408240388"
                      "442424c744241850000000e9770000008b442404c1e0068d0480034424088b2d0000000001c5c7442418"
                      "40010000803d000000000275118b442410c1e00403442410bacd030000ee803d00000000037518bace03"
                      "0000b809000000ee8b442410c1e004bacf030000ee803d00000000047515bad4030000b835000000eeba"
                      "d50300008b442410ee31c9894c24200fbf4424200304248a1084d20f84cd00000088d025ff00000089c3"
                      "83e30fc1e309035c2414c1f804c1e00301c331f68974241c89ee803d000000000075188a4c242480e103"
                      "b800010000d3e083c002bac403000066ef807c2438ff752231d28a033cff740925ff00000089f788070f"
                      "bf44241801c643426683fa087ce2eb2431d28a033cff75048a44243889f725ff00000088070fbf442418"
                      "01c643426683fa087cde8d4501803d0000000000750f8a542424fec288542424f6c203750289c583c338"
                      "8b7c241c47897c241c6683ff080f8c5dffffffff442420e921ffffffff4424108b4424103b44240c0f8c"
                      "51feffff803d00000000027514a100000000c1e004030500000000bacd030000ee803d00000000037519"
                      "bace030000b809000000eea100000000c1e004bacf030000ee803d00000000047516bad4030000b83500"
                      "0000eea100000000bad5030000ee83c428e900000000"),
        engine_calls({
            "tile_cache": (15, 33), "setup": (51, 79, 174, 200, 233, 322, 435, 510, 539, 573),
            "linear_framebuffer": (158,), "video_page": (518, 527, 558, 592)},
            ("load_tile", "LOAD_TILE", "load_tile", (23,)),
            ("return_text", "RETURN_SAVED", "timing_and_box_test", (606,)))),
    "communications_interrupts": (
        bytes.fromhex("601e060fa00fa889e5fce800000000a1000000008b15000000008910a10000000031d28a50020fbfd2c1"
                      "e2088a400330e49801c283ea1e8915000000008a1d000000008b15000000000fbf1281e2ff0f0000a100"
                      "000000881c02a100000000c1f80825ff00000088c38b15000000000fbf124281e2ff0f0000a100000000"
                      "881c0231d2891500000000eb2c8b150000000001c28b1d000000000fbf1b01c383c30281e3ff0f0000a1"
                      "000000008a12881403ff0500000000a1000000003b05000000007cc7a100000000668b10660315000000"
                      "0083c20280e60f668910e900000000601e060fa00fa889e5fce800000000a1000000000fbf1083c202ec"
                      "83e007a30000000083f8020f85bc000000a1000000008a0025ff000000a3000000008b0d0000000085c9"
                      "0f8e13010000a1000000008d71ff89350000000080380076448038027511a100000000668b000fbfd0b8"
                      "81000000eea1000000008038017517a1000000008a18a100000000668b000fbfd031c088d8eea1000000"
                      "008a10feca8810eb9ba1000000008b1500000000668b18663b1a0f84a50000000fbf10a10000000031db"
                      "8a1c02a100000000668b000fbfd089d8eea100000000668b104280e60f668910e955ffffff83f8047571"
                      "a100000000668b000fbfd0ec8b15000000000fbf128b1d0000000088041aa1000000000fbf008b150000"
                      "0000803c027e750fa1000000008b15000000008b008902a100000000668b104280e60f668910a1000000"
                      "008038107517a1000000000fbf0083c005e80000000083e00185c0778ff60500000000010f84a4feffff"
                      "ba2000000089d0ee0fa90fa1071f61cf"),
        engine_calls({
            "tick": (22,), "serial_tick": (513,), "receive_length": (57, 63, 91, 190, 207),
            "control_byte": (352,), "last_receive": (16, 519), "receive_payload": (141,),
            "uart": (241, 325, 359, 424, 463, 553), "send_tail": (394,), "send_head": (388, 438),
            "receive_tail": (69, 107, 149, 197, 476, 493, 528), "fifo_depth": (270, 543),
            "receive_header": (29,), "receive_buffer": (83, 122, 168, 485, 502), "send_buffer": (414,),
            "serial_status": (301, 342, 375), "uart_reason": (256, 577), "receive_copy_index": (133, 179, 184),
            "transmit_budget": (282, 288, 310)},
            ("__GETDS", "RESTORE_DS", "runtime_entry", (11, 236)),
            ("interrupt_return", "RETURN_SAVED", "communications_interrupts", (221,)),
            ("read_port_byte", "READ_PORT", "read_port_byte", (564,)),
            witnesses={
                "tick": "timing_and_box_test", "last_receive": "prepare_serial_buffers",
                "serial_tick": "prepare_serial_buffers", "receive_payload": "ipx_init",
                "receive_header": "ipx_init", "fifo_depth": "serial_init_and_ipx_shutdown"})),
    "report_profile": (
        bytes.fromhex("53515256575531ff31f60fbfc6033c8500000000466683fe0a7cef85ff0f8455010000833d0000000000"
                      "0f844801000031f60fbfce8b048d0000000089c2c1e20201c2c1e20329c2c1e20401c2c1e20489d0c1fa"
                      "1ff7ff89c389c8c1e00201c8c1e002050000000050bd0a00000089d889dac1fa1ff7fd0fbfc25089d889"
                      "dac1fa1ff7fd89c2c1fa1ff7fd0fbfc250bd6400000089d889dac1fa1ff7fd9850516800000000e80000"
                      "000083c418b90c000000a1000000008b1500000000c1fa1ff7f989da0fafd089d0c1fa1f8b0d00000000"
                      "f7f989c1bd0a00000089c2c1fa1ff7fd31c06689d05089c889cac1fa1ff7fd89c2c1fa1ff7fd31c06689"
                      "d050bd6400000089c889cac1fa1ff7fd25ffff0000506817000000e80000000083c4108d533289d0c1fa"
                      "1ff7fd89c131dbeb0e6827000000e80000000083c404430fbfc1d1f80fbfd339c27ce630ed80e1016685"
                      "c97e0d6829000000e80000000083c404682b000000e80000000083c404466683fe0a0f8cbafeffff833d"
                      "00000000000f84000000008b150000000089d0c1e00229d0c1e00429d0c1e00329d0c1e00589c2c1fa1f"
                      "8b3d00000000f7ff89c3b90a00000089c2c1fa1ff7f90fbfc25089d889dac1fa1ff7f989c2c1fa1ff7f9"
                      "0fbfc250b96400000089d889dac1fa1ff7f99850682d000000e80000000083c410e900000000"),
        engine_calls({
            "profile_counts": (16, 56), "tick": (179, 185, 378, 422), "frame_count": (37, 206, 391),
            "profile_format": (161, 275, 304, 340, 353, 483), "profile_labels": (100,)},
            ("print_formatted", "PRINT_FORMATTED", "print_formatted", (166, 280, 309, 345, 358, 488)),
            ("return_six", "RETURN_EQUAL", "initialize_art", (385,)),
            ("return_six", "RETURN_SAVED", "initialize_art", (496,)))),
    "ipx_init": (
        bytes.fromhex("53515257b8007a000031db31c931d2cd2f25ff0000003dff000000740ab8ffffffff5f5a595bc3e80000"
                      "0000b8a0050000e800000000a30000000085c0750d6800000000e80000000083c404a100000000c1f804"
                      "a300000000a100000000a30000000083c030a300000000a10000000083c060a300000000a10000000005"
                      "80000000a300000000a10000000005a0000000a300000000a10000000005d0020000a300000000a10000"
                      "00000500050000a300000000a1000000000510050000a300000000a1000000000560050000a300000000"
                      "c600fba100000000c64001cda100000000c640021ca100000000c64003bba100000000c6400404a10000"
                      "0000c6400500a100000000c64006be8a1500000000a100000000885007a100000000c1f80888c2a10000"
                      "0000885008a100000000c640098ea100000000c6400ac6a100000000c6400bbe8a15000000002a150000"
                      "0000a10000000088500ca1000000002b0500000000c1f80888c2a10000000088500da100000000c6400e"
                      "cda100000000c6400f7aa100000000c64010cbb81c000000e80000000066891504000000a300000000e8"
                      "00000000b81c0000008cc9bb00000000e800000000e800000000b800dc000031db31c931d2cd2130e466"
                      "a30000000031c0bb0100000031c9ba49490000cd7ab8ff00000031db31c9ba49490000cd7aa8ff740ab8"
                      "feffffff5f5a595bc3a100000000c6400801a100000000c6400800a10000000066c7000000a100000000"
                      "66c70000000fbf0500000000e8000000000fbf0500000000668b04450000000066a30000000031c00fbf"
                      "d08b1d00000000c6041a0040663d1e007cec31c00fbfd08b1d00000000c6041a0040663d30007ceca000"
                      "0000008a150000000028d088c2a100000000885004a1000000002b0500000000c1f80888c2a100000000"
                      "8850058a1500000000a100000000885006a100000000c1f80888c2a100000000885007a100000000c640"
                      "0a49a100000000c6400b49a100000000c6402202a100000000c64023008a15000000002a1500000000a1"
                      "00000000885024a1000000002b0500000000c1f80888c2a1000000008850258a1500000000a100000000"
                      "885026a100000000c1f80888c2a100000000885027a100000000c640281ea100000000c64029008a1500"
                      "0000002a1500000000a10000000088502aa1000000002b0500000000c1f80888c2a10000000088502b8a"
                      "1500000000a10000000088502ca100000000c1f80888c2a10000000088502da100000000c6402e22a100"
                      "000000c6402f026a008b3d00000000576a00b87a00000031d2bb0400000031c9e80000000031c05f5a59"
                      "5bc3"),
        engine_calls({
            "local_slot": (580,), "node_to_slot": (574,), "local_node": (463, 554, 566),
            "receive_descriptor": (95, 328, 347, 514, 613, 644, 668, 682, 700, 708, 717, 726, 735, 756, 780, 794, 812, 820, 829, 850, 874, 888, 906, 914, 923, 935),
            "buffer_segment": (85, 269, 282, 677, 690, 789, 802, 883, 896),
            "dos_buffer": (55, 77, 90, 108, 121, 136, 151, 166, 181, 196, 334, 353, 635, 658, 751, 770, 845, 864),
            "receive_payload": (146, 839, 858), "receive_tail": (542,), "receive_head": (532,),
            "timer_stub": (206, 214, 223, 232, 241, 250, 259, 274, 292, 300, 309, 318, 339, 363, 371, 380, 389, 629, 652),
            "node_reply": (191,), "node_request": (176,), "send_payload": (161,), "ipx_timer": (415, 410),
            "receive_header": (116, 591, 745, 764), "send_descriptor": (103, 523), "send_header": (131,),
            "ipx_allocation_error": (64,)},
            ("prepare_serial_buffers", "INITIALIZE_NETWORK_STATE", "prepare_serial_buffers", (40,)),
            ("allocate_dos_memory", "ALLOCATE_DOS_MEMORY", "dos_memory_and_interrupt", (50,)),
            ("print_formatted", "PRINT_ERROR", "print_formatted", (69,)),
            ("get_interrupt_vector", "GET_INTERRUPT_VECTOR", "get_interrupt_vector", (403,)),
            ("disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", (420,)),
            ("runtime_set_interrupt_vector", "SET_INTERRUPT_VECTOR", "runtime_entry", (437,)),
            ("enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", (442,)),
            ("register_node", "INITIALIZE_NODE", "ipx_nodes", (559,)),
            ("call_real_mode_interrupt", "CALL_REAL_MODE_INTERRUPT", "dos_memory_and_interrupt", (957,)),
            witnesses={
                "dos_buffer": "dos_memory_and_interrupt", "buffer_segment": "dos_memory_and_interrupt",
                "ipx_timer": "serial_init_and_ipx_shutdown", "local_node": "engine_display_init",
                "local_slot": "engine_display_init", "node_request": "ipx_nodes", "node_reply": "ipx_nodes",
                "send_descriptor": "ipx_and_serial_send", "send_header": "ipx_and_serial_send",
                "send_payload": "send_game_packet"},
            pointers=(IPX_HANDLER,))),
    "serial_shutdown": (
        bytes.fromhex("5351528b1d00000000a100000000668b1b663b180f84aa000000803d00000000000f859d000000a10000"
                      "00000fbf0083c005e80000000083e04085c076c5a10000000080380076478038027511a100000000668b"
                      "000fbfd0b881000000eea1000000008038017517a1000000008a18a100000000668b000fbfd031c088d8"
                      "eea1000000008a18fecb8818e974ffffffa1000000000fbf18a10000000001d831db8a18a10000000066"
                      "8b000fbfd089d8eea100000000668b184380e70f668918e93fffffffe8000000008b0d0000000083e107"
                      "bb01000000d3e3ba21000000ec09d8ba21000000eea1000000000fbf104231c0eea1000000000fbf1083"
                      "c20431c0eee800000000e8000000005a595bc3"),
        engine_calls({
            "serial_stop": (28,), "control_byte": (105,), "uart": (40, 78, 112, 163, 232, 244),
            "send_tail": (10,), "send_head": (5, 144, 177), "serial_irq": (203,), "send_buffer": (152,),
            "serial_status": (63, 95, 128)},
            ("read_port_byte", "READ_PORT", "read_port_byte", (51,)),
            ("disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", (197,)),
            ("enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", (258,)),
            ("restore_serial_vectors", "RESTORE_SERIAL_STATE", "restore_serial_vectors", (263,)))),
    "ipx_and_serial_send": (
        bytes.fromhex("535183ec0489c166891424b8ff7f00008b1500000000807a080074086685c07e0348ebf231c00fbfd88b"
                      "1500000000c6041a0040663d1e007cec31c00fbfd88b1500000000c6041a0040663d30007ceca1000000"
                      "00c64005040fbfc183f8ff7564a10000000083c006ba00000000bb04000000e800000000a100000000c6"
                      "400affa100000000c6400bff8b1500000000c6420cffa100000000c6400dffa100000000c6400effa100"
                      "000000c6400fff8b1500000000c64210498b1500000000c6421149eb2a0fbf1c450000000089dac1e202"
                      "29dac1e20281c200000000a10000000083c006bb0c000000e800000000a100000000c6400a49a1000000"
                      "00c6400b490fbfd183faff753b8b1500000000c6421cffa100000000c6401dffa100000000c6401effa1"
                      "00000000c6401fff8b1500000000c64220ff8b1500000000c64221ffeb290fbf1c550000000089dac1e2"
                      "0229da01d281c200000000a10000000083c01cbb06000000e800000000a100000000c6402202a1000000"
                      "00c6402300a0000000002a05000000008b1500000000884224a1000000002b0500000000c1f8088b1500"
                      "000000884225a0000000008b1500000000884226a100000000c1f80888c2a1000000008850278b150000"
                      "0000c642281e8b1500000000c6422900a0000000002a05000000008b150000000088422aa1000000002b"
                      "0500000000c1f8088b150000000088422ba0000000008b150000000088422ca100000000c1f80888c2a1"
                      "0000000088502d8a1424a10000000088502e0fbf0424c1f80888c2a10000000088502f6a008b0d000000"
                      "00516a00b87a00000031d2bb0300000031c9e80000000083c404595bc3535288c33c81752ea100000000"
                      "0fbf10a100000000881c02a100000000668b104280e60f6689100fbf008b1500000000c6040240eb433c"
                      "7e752fa1000000000fbf008b1500000000c6040281a100000000668b104280e60f6689100fbf10a10000"
                      "0000c6040241eb10a1000000000fbf10a100000000881c02a100000000668b104280e60f66891031c05a"
                      "5bc3"),
        engine_calls({
            "node_to_slot": (201, 328), "buffer_segment": (427, 441, 522, 536),
            "dos_buffer": (390, 410, 485, 505), "send_tail": (626, 642, 676, 694, 723, 739),
            "send_payload": (479, 499),
            "send_descriptor": (18, 65, 240, 249, 267, 276, 285, 294, 304, 314, 348, 366, 375, 396, 419, 433, 451, 460, 470, 491, 514, 528, 546, 557, 574, 585),
            "send_header": (43, 81, 98, 121, 130, 140, 149, 158, 167, 177, 187, 222, 384, 404),
            "send_buffer": (634, 661, 685, 712, 731), "node_addresses": (343,), "network_addresses": (106, 217)},
            ("copy_bytes", "COPY_BYTES", "copy_bytes", (116, 235, 361)),
            ("call_real_mode_interrupt", "CALL_REAL_MODE_INTERRUPT", "dos_memory_and_interrupt", (607,)),
            witnesses={
                "node_addresses": "ipx_nodes", "network_addresses": "ipx_nodes"})),
    "send_game_packet": (
        bytes.fromhex("515683ec0489c189d666891c24803d00000000000f867c010000803afd7405803efe750831d289150000"
                      "00008a1d0000000080fb050f83ec000000a1000000000fbf10a100000000c1e0028990000000008a0424"
                      "24038a2500000000c0e40200e025ff000000e80000000031db0fbf1424eb108d041e8a0025ff000000e8"
                      "000000004339d37cec89f0e80000000089c231c088d0e800000000c1fa0831c088d0e800000000a10000"
                      "00000fbf008b1500000000c604027ea100000000668b104280e60f668910e800000000a1000000000fbf"
                      "0083c005e80000000083e04085c0763ea1000000008b1500000000668b18663b1a742b0fbf008b150000"
                      "00008a1c02a100000000668b000fbfd031c088d8eea100000000668b104280e60f668910e800000000eb"
                      "61725fbb00000400a100000000eb054b85db7e068078080075f5a1000000008a15000000008810a10000"
                      "00008a150000000088500131dbeb0e8b15000000008a041e88441a02430fbf042439c37cea8b04240502"
                      "0000000fbfd00fbfc1e800000000a1000000004083e03fa30000000083c4045e59c3"),
        engine_calls({
            "network_mode": (15, 46), "local_node": (327,), "packet_sequence": (40, 68, 88, 340, 393, 402),
            "uart": (204, 258), "send_tail": (60, 166, 184, 233), "send_head": (227, 274),
            "send_payload": (321, 334, 353), "send_descriptor": (303,), "packet_offsets": (77,),
            "send_buffer": (175, 250)},
            ("queue_serial_byte", "QUEUE_SERIAL_BYTE", "ipx_and_serial_send", (103, 126, 149, 161)),
            ("packet_checksum", "PACKET_CHECKSUM", "packet_checksum", (138,)),
            ("disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", (199,)),
            ("read_port_byte", "READ_PORT", "read_port_byte", (215,)),
            ("enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", (289,)),
            ("send_ipx", "SEND_IPX", "ipx_and_serial_send", (388,)),
            witnesses={
                "send_tail": "communications_interrupts"})),
    "prepare_serial_buffers": (
        bytes.fromhex("535152b880210000e80000000089c185c0750d6800000000e80000000083c4048d8180010000a3000000"
                      "008d8180110000a300000000890d000000008d4102a3000000008d4104a3000000008d4106a300000000"
                      "8d4108a3000000008d410aa3000000008d410ba3000000008d410ca3000000008d410da3000000008d41"
                      "11a3000000008b150000000089108b1500000000a1000000008b12891089c8ba00000000bb80010000e8"
                      "00000000e900000000"),
        engine_calls({
            "no_conventional_memory": (20,), "receive_buffer": (39,), "send_buffer": (50,),
            "receive_head": (56,), "receive_tail": (64,), "send_head": (72,), "send_tail": (80,), "uart": (88,),
            "fifo_depth": (96,), "serial_status": (104,), "control_byte": (112,), "last_receive": (120, 147),
            "serial_tick": (128, 142), "tick": (134,), "serial_template": (158,)},
            ("allocate_dos_memory", "ALLOCATE_DOS_MEMORY", "dos_memory_and_interrupt", (9,)),
            ("print_formatted", "PRINT_ERROR", "print_formatted", (25,)),
            ("copy_bytes", "COPY_BYTES", "copy_bytes", (168,)),
            ("return_serial", "RETURN_SAVED", "animation_register", (173,)))),
    "dos_memory_and_interrupt": (
        bytes.fromhex("535283ec1cc704240001000083c00fc1f80489442404b83100000089e289e3e800000000837c24180074"
                      "0431c0eb0b8b042425ffff0000c1e00483c41c5a5bc3565783ec2c8844242889d689dfb80000000031d2"
                      "bb32000000e8000000008d44241c31d2bb0c000000e80000000089351c000000893d10000000890d1800"
                      "00008b442438a314000000a1000000008b54243c29c28915040000008b54244029c289150000000066a1"
                      "0000000066a32400000066a32200000066c7042400038a4424288844240430e48864240531db66895c24"
                      "088cdab800000000668954241cc744241400000000b83100000089e289e38d4c241ce800000000fc8cd8"
                      "8ec0a11c00000083c42c5f5ec20c00"),
        engine_calls({
            "network_regs": (78, 112, 118, 124, 133, 150, 162, 174, 180, 214, 227, 255), "dos_buffer": (138,),
            "buffer_segment": (168,)},
            ("dos_interrupt", "DPMI_REGISTERS", "dos_interrupt", (32,)),
            ("fill_bytes", "FILL_BYTES", "fill_bytes", (90, 106)),
            ("dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", (245,)))),
    "control_packets": (
        bytes.fromhex("51565783ec0489c789d6891c248a023cfe72130f86d00000003cff0f841a010000e91d0100003cfd0f85"
                      "150100008a350000000080fe057339c606feb8ffffffff89f2bb01000000e80000000031ff66893d0000"
                      "000066893d0000000066893d0000000066c705000000000200e9d10000000f82cb0000000fbf15000000"
                      "000fbfc3e8000000000fbf050000000039c20f85ad000000c606fe0fbf1500000000bb0100000083faff"
                      "742f8d0412668bb800000000663b3d000000007412663b3c24740c89df438a80000000008804370fbf14"
                      "5500000000ebcc0fbfdb0fbf042489f2e800000000eb5a8a250000000080fc057321ba01000000668915"
                      "000000006689150000000031c966890d00000000e94fffffff722c0fbfc3e800000000ba01000000eb0c"
                      "8a043230e498e800000000420fbfc739c27cedeb080fbfc3e80000000083c4045f5e59c3535283ec04c6"
                      "0424fdb8ffffffff89e2bb01000000e80000000083c4045a5bc3535283ec04c60424ffebde"),
        engine_calls({
            "network_mode": (48, 235), "local_node": (82, 138, 183, 252), "local_slot": (89, 259),
            "first_node": (96, 123, 268), "network_ready": (103,), "node_head": (156,),
            "slot_to_node": (176, 200), "next_slot": (211,)},
            ("send_game_packet", "SEND_GAME_PACKET", "send_game_packet", (73, 227, 352)),
            ("register_node", "REGISTER_NODE", "ipx_nodes", (131, 283, 301)),
            ("unregister_node", "UNREGISTER_NODE", "ipx_nodes", (319,)))),
    "serial_init_and_ipx_shutdown": (
        bytes.fromhex("515257558b150000000083fa017c0583fa047e0ab8ffffffff5d5f5a59c389d083e00183c00ba3000000"
                      "00e800000000a10000000066c7000000a10000000066c7000000a10000000066c7000000a10000000066"
                      "c7000000a1000000004801c005000400008b1500000000668b0066890266833a00749d8b0d0000000085"
                      "c97e9381f900c201007f8be800000000a1000000000fbf1083c203b880000000eeb800c2010089c2c1fa"
                      "1f8b3d00000000f7ff89c125ff0000008b15000000000fbf12eec1f908a1000000000fbf104289c8eea1"
                      "000000000fbf1083c203b803000000eea1000000000fbf1083c202b887000000eea1000000000fbf1083"
                      "c202ec25f80000003dc0000000750aa100000000c60010eb16a100000000c60001a1000000000fbf1083"
                      "c20231c0ee8b0d000000008a0981e1ff000000a1000000000fbf1083c205ec83e00185c07e1385c97e0f"
                      "a100000000668b000fbfd0ec49ebdaa1000000000fbf1083c204b80b000000eea1000000000fbf104231"
                      "c0ee8b0d0000000083e107b801000000d3e089c1b8ff00000029c889c1ba21000000ec21c8ba21000000"
                      "eea1000000000fbf1083c206eca1000000000fbf1083c205eca1000000000fbf10eca1000000000fbf10"
                      "83c202eca1000000000fbf1042b803000000eeba2000000089d0eea100000000c6000031ed892d000000"
                      "00892d00000000e80000000031c05d5f5a59c353515231c0bb0100000031c9ba49490000cd7ae8000000"
                      "00668b0d040000008b1d00000000b81c000000e800000000e8000000005a595bc3"),
        engine_calls({
            "com": (6, 89), "serial_irq": (39, 382), "receive_head": (49,), "receive_tail": (59,),
            "send_head": (69,), "send_tail": (79,),
            "uart": (103, 143, 186, 198, 210, 227, 244, 286, 314, 337, 352, 369, 422, 434, 446, 455, 467),
            "baud": (121, 171), "fifo_depth": (268, 278, 301), "serial_status": (490,), "serial_state": (501,),
            "receive_state": (507,), "ipx_timer": (550, 556)},
            ("install_serial_vectors", "INSTALL_SERIAL", "install_serial_vectors", (44,)),
            ("disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", (138, 543)),
            ("enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", (512, 571)),
            ("runtime_set_interrupt_vector", "SET_INTERRUPT_VECTOR", "runtime_entry", (566,)),
            witnesses={
                "serial_irq": "install_serial_vectors"})),
    "ipx_nodes": (
        bytes.fromhex("535152565755500fbf05000000008b142483f8ff741e01c0663b9000000000750ab8ffffffffe9000000"
                      "000fbf8000000000ebdd31f666833c7500000000007c0883fe107d0346ebed83fe107dd30fbf04246689"
                      "34450000000089f08b1424668914750000000031f031dbbdffffffff66ff05000000000fbf1500000000"
                      "8d4c2d0039d37d398d1400668bba000000006685ff7c1f85db750966893d00000000eb0f0fbf89000000"
                      "0066893c4d0000000089c5434083f8647cbde962ffffff0fbf810000000066c7044500000000ffff0fbf"
                      "0500000000668b04450000000066a300000000a100000000c60002a100000000c6400100a100000000c6"
                      "400216a1000000008a1424885003a100000000c6003fa100000000c64001008b1500000000528b1d0000"
                      "0000536a00b821000000ba00e3000031db31c9e8000000008b150000000083c2086bc6320500000000bb"
                      "30000000e800000000a100000000c60002a100000000c6400100a100000000c6400213a1000000008a14"
                      "24885003a100000000c6000ca100000000c64001008b0d00000000518b3d00000000576a00b821000000"
                      "ba00e3000031db31c9e8000000008b150000000083c20289f1c1e10229f1c1e102bd0000000001cd89e8"
                      "bb0a000000e800000000b44988a10a00000088a10b000000a10000000089eabb0c000000e8000000008b"
                      "2d0000000055a100000000506a00b87a00000031d2bb0200000031c9e8000000008b150000000089f0c1"
                      "e00229f001c00500000000bb06000000e800000000b801000000e9000000005352579801c0668b900000"
                      "00006685d27d09b8ffffffff5f5a5bc366c78000000000ffff0fbfda01db66c78300000000ffff66a100"
                      "00000066ff0d000000006639d0750f668b830000000066a300000000eb2c9883f8ff742601c0668bb800"
                      "0000006639fa75140fbfdf668b1c5d0000000066899800000000eb0489f8ebd40fbfc266c70445000000"
                      "00ffff31c05f5a5bc3"),
        engine_calls({
            "network_ready": (115, 122, 636), "next_slot": (46, 173, 202, 648, 671, 687, 694, 711),
            "node_head": (10, 156, 211, 629, 654), "slot_to_node": (27, 58, 99, 219, 621),
            "node_to_slot": (86, 140, 165, 194, 586, 607),
            "node_reply": (267, 275, 285, 320, 383, 391, 401, 436, 505, 539),
            "node_request": (230, 238, 247, 256, 292, 346, 354, 363, 372, 408, 487, 511),
            "node_addresses": (553,), "network_addresses": (454, 476, 482), "first_node": (225,),
            "node_names": (331,)},
            ("return_node", "RETURN_SAVED", "initialize_art", (39, 573)),
            ("call_real_mode_interrupt", "CALL_REAL_MODE_INTERRUPT", "dos_memory_and_interrupt", (314, 430, 533)),
            ("copy_bytes", "COPY_BYTES", "copy_bytes", (341, 468, 499, 563)),
            witnesses={
                "first_node": "control_packets"})),
    "load_map_file": (
        bytes.fromhex("56575583ec1089d5891c24894c24046800010000680202000050e80000000083c40c8944240c0fbff083"
                      "feff7511c705000000000400000089f0e96501000089f0ba00000000bb04000000e800000000833d0000"
                      "000004740ab8ffffffffe941010000e800000000bf00000000b98000000031c0f3abbf00000000b98000"
                      "000031c0f3ab89f089eabb04000000e80000000089f08b1424bb04000000e80000000089f08b542404bb"
                      "04000000e80000000089f08b542420bb02000000e80000000089f08b542424bb02000000e80000000089"
                      "f0ba00000000bb02000000e80000000089f0ba00000000bb02000000e80000000089f08d542408bb0200"
                      "0000e80000000031c9eb1d0fbfc1c1e005ba0000000001c20fbf44240cbb20000000e80000000041663b"
                      "0d000000007cda31c9eb1c0fbfd1c1e20581c2000000000fbf44240cbb20000000e80000000041663b0d"
                      "000000007cdb31c9eb370fbfd189d6c1e60201d6c1e603ba0000000001f20fbf44240cbb28000000e800"
                      "0000000fbf961e0000000fbf861c000000e80000000041663b4c24087cc20fbf44240ce80000000031c0"
                      "83c410e900000000"),
        engine_calls({
            "map_version": (48, 66, 82), "sprite_visibility": (105,), "wall_visibility": (119,),
            "sector_count": (212, 295), "wall_count": (229, 336), "sectors": (270,), "walls": (313,),
            "sprites": (360, 384, 391)},
            ("open_handle", "OPEN_FILE", "open_handle", (27,)),
            ("read_handle", "READ_FILE", "read_handle", (76, 142, 157, 173, 189, 205, 222, 239, 255, 287, 328, 377)),
            ("reset_sprites", "INITIALIZE_SPRITE_LISTS", "sprite_lists", (100,)),
            ("link_sprite", "INSERT_SPRITE", "sprite_lists", (396,)),
            ("close_handle", "CLOSE_FILE", "close_handle", (414,)),
            ("return_map", "RETURN_SAVED", "draw_wall_columns", (424,)),
            witnesses={
                "sectors": "save_map_file", "walls": "save_map_file"})),
    "save_map_file": (
        bytes.fromhex("56575583ec0889d589df890c246880000000686102000050e80000000083c40c89c60fbfc883f9ff7507"
                      "89c8e95f01000089c8ba00000000bb04000000e80000000089c889eabb04000000e80000000089c889fa"
                      "bb04000000e80000000089c88b1424bb04000000e80000000089c88b542418bb02000000e80000000089"
                      "c88b54241cbb02000000e80000000089c8ba00000000bb02000000e80000000089c8ba00000000bb0200"
                      "0000e80000000031d28954240431ff0fbfcf668b0c4d000000000fbfc183f8ff740e668b0c4500000000"
                      "ff442404ebea476681ff00047cd70fbfc68d542404bb02000000e80000000031c9eb1b0fbfc1c1e005ba"
                      "0000000001c20fbfc6bb20000000e80000000041663b0d000000007cdc31c9eb1b0fbfc1c1e005ba0000"
                      "000001c20fbfc6bb20000000e80000000041663b0d000000007cdc31ff0fbfcf668b0c4d000000000fbf"
                      "c983f9ff742889c8c1e00201c8c1e003ba0000000001c20fbfc6bb28000000e800000000668b0c4d0000"
                      "0000ebd0476681ff00047cbd0fbfc6e80000000031c083c408e900000000"),
        engine_calls({
            "map_version": (52,), "sector_count": (144, 275), "wall_count": (161, 315),
            "status_heads": (190, 330), "next_status": (206, 376), "sectors": (252,), "walls": (292,),
            "sprites": (353,)},
            ("open_handle", "OPEN_FILE", "open_handle", (25,)),
            ("write_handle", "WRITE_FILE", "write_handle", (62, 76, 90, 105, 121, 137, 154, 171, 237, 267, 307, 368)),
            ("close_handle", "CLOSE_FILE", "close_handle", (394,)),
            ("return_map", "RETURN_SAVED", "draw_wall_columns", (404,)),
            witnesses={
                "status_heads": "sprite_lists", "next_status": "sprite_lists"})),
    "load_map": (
        bytes.fromhex("56575583ec0489d589de89cf8b148500000000a10000000031dbe80000000085c07414c7050000000004"
                      "000000b8ffffffffe9aa0100008b0d00000000b800000000ba04000000bb01000000e800000000e80000"
                      "0000b80000000031d2b980000000e800000000b80000000031d2b980000000e8000000008b0d00000000"
                      "89e8ba04000000bb01000000e8000000008b0d0000000089f0ba04000000bb01000000e8000000008b0d"
                      "0000000089f8ba04000000bb01000000e8000000008b0d000000008b442414ba02000000bb01000000e8"
                      "000000008b0d000000008b442418ba02000000bb01000000e8000000008b0d00000000b800000000ba02"
                      "000000bb01000000e8000000008b0d00000000b800000000ba02000000bb01000000e8000000008b0d00"
                      "00000089e0ba02000000bb01000000e80000000031f6eb208b0d0000000089f0c1e0050500000000ba20"
                      "000000bb01000000e800000000460fbf050000000039c67cd531f6eb208b0d0000000089f0c1e0050500"
                      "000000ba20000000bb01000000e800000000460fbf050000000039c67cd531f6eb3b8b0d0000000089f0"
                      "c1e0028d3c06c1e703b80000000001f8ba28000000bb01000000e8000000000fbf971e0000000fbf871c"
                      "000000e800000000460fbf042439c67cbd31c083c4045d5f5ec20800"),
        engine_calls({
            "map_offsets": (15,), "map_file": (20, 57, 122, 145, 168, 191, 216, 241, 267, 293, 320, 367, 414),
            "map_version": (37, 62), "sprite_visibility": (87,), "wall_visibility": (104,),
            "sector_count": (246, 353), "wall_count": (272, 400), "sectors": (330,), "walls": (377,),
            "sprites": (430, 454, 461)},
            ("seek_stream", "SEEK_STREAM", "seek_stream", (27,)),
            ("read_stream_items", "READ_ITEMS", "read_stream_items", (77, 139, 162, 185, 210, 235, 261, 287, 310, 345, 392, 447)),
            ("reset_sprites", "RESET_SPRITES", "sprite_lists", (82,)),
            ("fill_pattern", "FILL_PATTERN", "fill_pattern", (99, 116)),
            ("link_sprite", "LINK_SPRITE", "sprite_lists", (466,)),
            witnesses={
                "map_version": "load_map_file", "sprite_visibility": "load_map_file",
                "wall_visibility": "load_map_file", "wall_count": "load_map_file",
                "sector_count": "load_map_file", "sprites": "load_map_file"})),
    "set_vesa_mode": (
        bytes.fromhex("535152565783ec2889c68d44241c31d2bb0c000000e80000000066c70424000166c74424041000b83100"
                      "000089e289e38d4c241ce8000000008b3c24b80000000031d2bb32000000e800000000c7051c00000001"
                      "4f00000fbfc6a31800000066893d2200000031db891d0000000066c704240003c64424041030d2885424"
                      "0531c066894424088cdab800000000668954241cc744241400000000b83100000089e289e38d4c241ce8"
                      "00000000a11c00000025ffff000083f84f740ab8ffffffffe9000000000fbfc7c1e00483c0040fbf18b8"
                      "4000000089c2c1fa1ff7fb30f6883500000000663d01007e0b66d1f8fe0500000000ebef0fbfde66b802"
                      "4fcd1025ffff000083f84f75b231c0e900000000"),
        engine_calls(
            {"real_mode_registers": (61, 79, 91, 98, 106, 137, 150, 173), "vesa_bank_shift": (225, 240)},
            ("fill_bytes", "FILL_BYTES", "fill_bytes", (22, 73)),
            ("dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", (53, 168)),
            ("return_vesa", "RETURN_SAVED", "install_serial_vectors", (193, 268)))),
    "setup_copy_display": (
        bytes.fromhex("52b813000000cd10b801010000e80000000083f8ff750a6800000000e900000000bad4030000b8110000"
                      "00eebad5030000ec83e07fbad5030000eebad4030000b806000000eebad5030000b8bf000000eebad403"
                      "0000b807000000eebad5030000b81f000000eebad4030000b810000000eebad5030000b89c000000eeba"
                      "d4030000b811000000eebad5030000b80e000000eebad4030000b812000000eebad5030000b88f000000"
                      "eebad4030000b815000000eebad5030000b896000000eebad4030000b816000000eebad5030000b8b900"
                      "0000eebad4030000b809000000eebad5030000b841000000eebac4030000b804000000eebac5030000b8"
                      "06000000eebad4030000b814000000eebad503000031c0eebad4030000b817000000eebad5030000b8e3"
                      "000000ee5ac3"),
        engine_calls(
            {"video_mode_error": (24,)},
            ("set_vesa_mode", "SET_VESA_MODE", "set_vesa_mode", (14,)),
            ("report_mode_error", "RETURN_SAVED", "engine_display_init", (29,)))),
    "engine_shutdown": (
        bytes.fromhex("53515266833d00000000007e238a250000000080fc01720a80fc047705e800000000803d000000000572"
                      "05e800000000803d0000000002750f66833d00000000027505e800000000668b0d040000008b1d000000"
                      "00b808000000e800000000668b0d040000008b1d00000000b809000000e800000000b8170400008020f0"
                      "b8180400008020fce800000000668b0d040000008b1d0000000031c0e800000000e800000000ba430000"
                      "00b836000000eeba40000000b8ff000000eeba40000000b8ff000000ee8b150000000083faff740789d0"
                      "e8000000008b1d0000000085db740789d8e8000000008b0d0000000085c9740789c8e8000000005a595b"
                      "c3"),
        engine_calls(
            {"network_ready": (6,), "network_mode": (15, 36), "input_device": (50,), "input_ready": (60,),
             "saved_timer": (75, 81), "saved_keyboard": (98, 104), "saved_divide": (142, 148),
             "archive_handle": (199,), "translucency": (217,), "cache_base": (234,)},
            ("shutdown_serial", "FUNCTION_1F0CD", "serial_shutdown", (30,)),
            ("shutdown_ipx", "FUNCTION_1F095", "serial_init_and_ipx_shutdown", (44,)),
            ("shutdown_input", "FUNCTION_22A60", "driver_function_1f", (68,)),
            ("runtime_set_interrupt_vector", "SET_INTERRUPT_VECTOR", "runtime_entry", (91, 114, 155)),
            ("disable_interrupts", "DISABLE_INTERRUPTS", "runtime_entry", (135,)),
            ("enable_interrupts", "ENABLE_INTERRUPTS", "runtime_entry", (160,)),
            ("close_handle", "CLOSE_FILE", "close_handle", (211,)),
            ("release_memory", "FREE_MEMORY", "release_memory", (228, 245)),
            witnesses={"translucency": "load_palette"})),
    "angle_and_sqrt": (
        bytes.fromhex("535189c389d109d00f84d500000085db751585d20f9cc025ff000000c1e00a0500020000595bc385d275"
                      "1085db0f9cc025ff000000c1e00a595bc339d3751585d20f9cc025ff000000c1e00a0500010000595bc3"
                      "89d0f7d839c3751585c00f9fc025ff000000c1e00a0500030000595bc389d809c07902f7d889c289c809"
                      "c07902f7d839c27e1d89cac1e20201cac1e20589d0c1fa1ff7fb0fbf14454001000085dbeb2889dac1e2"
                      "0201dac1e20589d0c1fa1ff7f9baa000000029c20fbf0455000000008d900002000085c90f9cc025ff00"
                      "0000c1e00a01d0050008000025ff070000595bc353515209c074317902f7d80fbdc883f90b7d0f8b0485"
                      "00000000c1e80ae91600000080e90980e1fed3e88b048500000000d0e9d3e0c1e80a5a595bc353515256"
                      "89c185c07d0ab8ffffffff5e5a595bc3bb8000000089de89c889cac1fa1ff7fb01c3d1fb89f029d809c0"
                      "7902f7d883f8017fe289d85e5a595bc3"),
        engine_operands((156, "radar_angle"), (192, "radar_angle"), (252, "sqrt_table"), (275, "sqrt_table"))),
    "initialize_engine_tables": (
        bytes.fromhex("535152803d00000000000f85ea00000031d289d0c1e014e800000000890495000000004281fa00080000"
                      "7ce6680001000068020200006800000000e80000000089c183c40c83f8ff745aba00000000bb00100000"
                      "e80000000089c8ba00000000bb00100000e80000000089c8ba00000000bb80020000e80000000089c8ba"
                      "00000000bb00040000e80000000089c8ba00000000bb00040000e80000000089c8e80000000068000100"
                      "0068020200006800000000e80000000089c183c40c83f8ff7427ba00000000bb06000000e80000000089"
                      "c8ba00000000bb11000000e80000000089c8e800000000a100000000e800000000c60500000000015a59"
                      "5bc3"),
        engine_calls(
            {"tables_ready": (5, 245), "sqrt_table": (31,), "tables_filename": (55,), "sine": (75,),
             "table_block": (92,), "radar_angle": (109,), "font": (126,), "small_font": (143,),
             "setup_filename": (175,), "setup": (195,), "setup_extra": (212,), "view_width": (234,)},
            ("iterative_sqrt", "INTEGER_SQUARE_ROOT", "angle_and_sqrt", (24,)),
            ("open_handle", "OPEN_FILE", "open_handle", (60, 180)),
            ("read_handle", "READ_FILE", "read_handle", (85, 102, 119, 136, 153, 205, 222)),
            ("close_handle", "CLOSE_FILE", "close_handle", (160, 229)),
            ("build_view_angles", "INITIALIZE_VIEW_TABLE", "view_window", (239,)),
            witnesses={"radar_angle": "angle_and_sqrt"})),
    "draw_translucent_pass": (
        bytes.fromhex("53515683ec0889d30fbf150000000001d26683ba00000000000f8eb10000006683ba00000000000f8ea3"
                      "000000803d00000000000f859d0000008a150000000000c280e2038854240488142489da29c283fa047d"
                      "1088dafec202150000000080e20388142489c68a4c2404b801000000d3e0c1e00883c002bac403000066"
                      "ef88c830e4240398c1e00883c004bace03000066ef89f28b0c95000000003b0c95000000007e0939da7f"
                      "0583c204ebe739da7f0c89d0e80000000083c204ebf08a442404fec0240388442404463a0424759783c4"
                      "085e595bc389c28b0c95000000003b0c95000000007e0739da7f0342ebe939da7fdc89d0e80000000042"
                      "ebf2"),
        engine_calls(
            {"texture_tile": (11,), "tile_widths": (20,), "tile_heights": (34,), "setup": (47,),
             "view_frame_offset": (60, 91), "clip_upper": (152, 220), "clip_lower": (159, 227)},
            ("draw_translucent_column", "DRAW_TRANSLUCENT_COLUMN", "draw_translucent_column", (181, 247)))),
    "load_palette": (
        bytes.fromhex("5351525657803d00000000000f8500000000680001000068020200006800000000e80000000083c40c89"
                      "c783f8ff0f8493010000e8000000002d00030000c1f80766a30000000030e424016685c00f8e71000000"
                      "0fbf05000000002dff000000d1f866a300000000803d0000000000755bb800000100e80000000089c2a3"
                      "0000000085c0740ee800000000c6050000000001eb38813d00000000000004007c2ce8000000008b1d00"
                      "00000081eb00000100891d00000000a10000000001d8a300000000ebc166d13d0000000089f8ba000000"
                      "00bb00030000e8000000000fbf0500000000c1e008e800000000a30000000085c07529e8000000000fbf"
                      "0500000000c1e0088b350000000029c6893500000000a10000000001f0a30000000031c0a300000000a1"
                      "00000000e8000000000fbf1d00000000c1e308a1000000008b14850000000089f8e800000000803d0000"
                      "000001756b31c9bbff00000029cb89c8c1e00801c88b15000000004001c289f8e8000000008d4101eb1b"
                      "89cac1e20801c28b1d0000000089c6c1e60801ce8a141a88141e403d000100007cde4181f9ff0000007c"
                      "b231c989c8c1e00801c88b1500000000880c024181f9000100007ce789f8e800000000c6050000000001"
                      "e900000000"),
        engine_calls(
            {"palette_loaded": (7, 457), "palette_filename": (29,),
             "shade_count": (67, 87, 100, 200, 224, 253, 306),
             "translucency_enabled": (106, 141, 334), "translucency": (126, 191, 359, 387, 432),
             "cache_size": (150, 167, 179, 262, 270), "cache_base": (184, 275),
             "rgb_palette": (207,), "shade_tables": (237, 282, 294, 321), "current_palette": (289, 314)},
            ("return_five", "RETURN_NOT_EQUAL", "install_serial_vectors", (14,)),
            ("open_handle", "OPEN_FILE", "open_handle", (34,)),
            ("handle_length", "FILE_LENGTH", "handle_length", (53,)),
            ("allocate_memory", "ALLOCATE_BYTES", "allocate_memory", (119, 232)),
            ("set_translucency_table", "SET_TRANSLUCENCY_TABLE", "renderer_columns", (135,)),
            ("reset_tile_cache", "RESET_TILE_CACHE", "tile_cache", (161, 246)),
            ("read_handle", "READ_FILE", "read_handle", (217, 328, 369)),
            ("set_shade_table", "SET_SHADE_TABLE", "renderer_patch_setup", (299,)),
            ("close_handle", "CLOSE_FILE", "close_handle", (451,)),
            ("return_five", "RETURN_SAVED", "install_serial_vectors", (463,)),
            witnesses={"cache_size": "initialize_art", "cache_base": "initialize_art"})),
    "remap_palette": (
        bytes.fromhex("535156575589c789d5803d00000000000f840000000089fac1e20283ba000000000075430fbf05000000"
                      "00c1e008e80000000089820000000085c0752ae8000000000fbf0500000000c1e0088b0d0000000029c1"
                      "890d00000000a10000000001c889820000000031f68d042e8a0025ff0000000305000000008b14bd0000"
                      "000001f231dbeb108a08880a050001000081c200010000430fbf0d0000000039cb7ce54681fe00010000"
                      "7cbfe900000000"),
        engine_calls(
            {"palette_loaded": (11,), "shade_tables": (29, 53, 99, 117, 124),
             "shade_count": (39, 69, 153), "cache_size": (78, 86), "cache_base": (91,)},
            ("return_palette", "RETURN_EQUAL", "wall_visibility", (18,)),
            ("allocate_memory", "ALLOCATE_BYTES", "allocate_memory", (47,)),
            ("reset_tile_cache", "RESET_TILE_CACHE", "tile_cache", (62,)),
            ("return_palette", "RETURN_SAVED", "wall_visibility", (171,)))),
    "setup_effect_palette": (
        bytes.fromhex("53515256bac803000031c0ee31f6bac903000089f0eebac903000031c0eebac903000031c0ee4683fe40"
                      "7ce231f6bac903000031c0eebac903000031c0eebac903000089f0ee4683fe407ce2b80e000000ba0000"
                      "0000e800000000b80f000000ba00000000e80000000031f689f289f0c1e00229f031f28a900100000031"
                      "db8a980000000001da31c98a880200000001d1d1f98b153800000001f231c0bb1f00000029c30fafd9c1"
                      "fb0583fb3f7e05bb3f000000881a81c2000100004083f8207cdb4681fe000100007ca131f689f289f0c1"
                      "e00229f031db8a980100000031f28a900000000001da31c98a880200000001d1d1f98b153c00000001f2"
                      "31c0bb1f00000029c30fafd9c1fb0583fb3f7e05bb3f00000080c340881a81c2000100004083f8207cd8"
                      "4681fe000100007c9e5e5a595bc3"),
        engine_calls(
            {"effect_remap": (82, 97), "rgb_palette": (121, 129, 139, 218, 226, 236),
             "shade_tables": (149, 246)},
            ("remap_palette", "REMAP_PALETTE", "remap_palette", (87, 102)))),
    "initialize_art": (
        bytes.fromhex("53515256575583ec0489c231db0fbfc331c9890c8500000000436681fb00107cece800000000b8000000"
                      "00e80000000031db0fbfd331c966890c550000000066890c550000000031f689349500000000436681fb"
                      "00107cda89350000000089350000000066a100000000668904240fbff0bb0a00000089f089f2c1fa1ff7"
                      "fb83c23088150700000089f089f2c1fa1ff7fb89c2c1fa1ff7fb83c230881506000000bb6400000089f0"
                      "89f2c1fa1ff7fb89c2bb0a000000c1fa1ff7fb83c2308815050000006800010000680002000068000000"
                      "00e80000000083c40c89c70fbfc883f9ff0f843c01000089c8ba00000000bb04000000e800000000833d"
                      "0000000001740abaffffffffe9cf01000089c8ba00000000bb04000000e800000000c1e602ba00000000"
                      "01f289c8bb04000000e800000000ba0000000001f289c8bb04000000e8000000008b9e000000008b9600"
                      "00000029d301db83c30201d281c20000000089c8e8000000008b86000000002b860000000001c08d5802"
                      "8b960000000001d281c20000000089c8e8000000008b9e000000008bae0000000029ebc1e30283c30489"
                      "eac1e20281c20000000089c8e8000000008b86000000002b8600000000c1e0038d4818668b9e00000000"
                      "eb378a042488820000000089d0890c95000000000fbf3455000000000fbf1455000000000fafd6891485"
                      "0000000089d501d1012d00000000430fbf04240fbfd33b1485000000007eb90fbfc7e800000000ff0500"
                      "0000000fbf04243b05000000000f852ffeffffa100000000a300000000a100000000e800000000a30000"
                      "000085c0750c812d0000000000000100ebe131dbb80f000000eb06486685c07e190fbfd30fbf34550000"
                      "00000fbfc8ba01000000d3e239f27fe10fbfd3888200000000b80f000000eb06486685c07e190fbfd30f"
                      "bf3455000000000fbfc8ba01000000d3e239f27fe10fbfd3c0e004008200000000436681fb00107c97be"
                      "ffffffff89350000000089350000000031d289d083c4045de900000000"),
        engine_calls(
            {"tile_length": (21, 504), "archive_name": (39, 132, 157, 192, 207),
             "tile_widths": (59, 350, 486, 628), "tile_heights": (67, 388, 494, 675),
             "tile_flags": (76, 426), "total_tile_bytes": (90, 514, 566),
             "archive_number": (96, 102, 545, 555), "art_version": (236, 252),
             "tile_count": (272,), "first_tile": (290, 335, 369, 380, 407, 445, 458),
             "last_tile": (309, 329, 363, 401, 439, 529), "tile_archive": (469,),
             "tile_file_offset": (478,), "cache_size": (571, 576, 596), "cache_base": (586,),
             "tile_log_size": (651, 701), "archive_handle": (720,), "open_archive": (726,)},
            ("reset_tile_cache", "RESET_TILE_CACHE", "tile_cache", (34,)),
            ("string_copy", "NORMALIZE_PATH", "string_copy", (44,)),
            ("open_handle", "OPEN_FILE", "open_handle", (212,)),
            ("read_handle", "READ_FILE", "read_handle", (246, 282, 304, 323, 357, 395, 433)),
            ("close_handle", "CLOSE_FILE", "close_handle", (539,)),
            ("allocate_memory", "ALLOCATE_BYTES", "allocate_memory", (581,)),
            ("return_five", "RETURN_SAVED", "install_serial_vectors", (739,)),
            witnesses={"tile_widths": "tile_cache", "tile_heights": "tile_cache",
                       "tile_length": "tile_cache", "tile_flags": "tile_cache", "tile_log_size": "tile_cache",
                       "archive_name": "load_tile", "tile_archive": "load_tile", "tile_file_offset": "load_tile",
                       "archive_handle": "load_tile", "open_archive": "load_tile"})),
    "install_serial_vectors": (
        bytes.fromhex("535152565783ec28b8003500008b150000000001d089042431d2668954241c6689542422b82100000089"
                      "e289e38d4c241ce80000000031c0668b44241ca3000000008b442404a300000000c7042400020000a000"
                      "00000088442404b83100000089e289e3e80000000031c0668b442408a30000000031c0668b44240ca300"
                      "000000e80000000089c6b8002500008b0d0000000001c8890424bf00000000897c240c8cca89f8668954"
                      "242231c966894c241cb82100000089e289e38d4c241ce800000000c7042401020000a000000000884424"
                      "04c1fe0481e6ffff000089742408c744240c15000000b83100000089e289e3e80000000083c4285f5e5a"
                      "595bc3"),
        engine_calls(
            {"serial_irq": (15, 83, 143, 203), "dos_segment": (62,), "dos_offset": (71,),
             "dpmi_segment": (113,), "dpmi_offset": (125,)},
            ("dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", (50, 191)),
            ("dos_interrupt", "DPMI_REGISTERS", "dos_interrupt", (101, 242)),
            ("prepare_serial_buffers", "PREPARE_SERIAL_BUFFERS", "prepare_serial_buffers", (130,)),
            pointers=(SERIAL_HANDLER,))),
    "restore_serial_vectors": (
        bytes.fromhex("53515283ec28b8002500008b150000000001d0890424a1000000008944240c66a1000000006689442422"
                      "31d2668954241cb82100000089e289e38d4c241ce800000000c7042401020000a00000000088442404a1"
                      "0000000089442408a1000000008944240cb83100000089e289e3e80000000083c4285a595bc3"),
        engine_calls(
            {"serial_irq": (13, 75), "dos_offset": (23,), "dos_segment": (33,),
             "dpmi_segment": (84,), "dpmi_offset": (93,)},
            ("dos_interrupt_segments", "SIMULATE_INTERRUPT", "dos_interrupt_segments", (63,)),
            ("dos_interrupt", "DPMI_REGISTERS", "dos_interrupt", (111,)),
            witnesses={name: "install_serial_vectors"
                       for name in ("dos_segment", "dos_offset", "dpmi_segment", "dpmi_offset")})),
    "tile_cache": (
        bytes.fromhex("535152575531d2bfffffffff8b0d0000000089d0c1e0028b1d0000000001cb3b9800000000760689b800"
                      "0000004281fa001000007cdc31ed892d00000000892d00000000892d000000005d5f5a595bc353515256"
                      "575589c10fbfd0a100000000030495000000003b05000000000f8ead000000bfffffffff8b3500000000"
                      "8b1d00000000a100000000c1e0023b98000000007f268b150000000039f2741c8b8000000000893c8500"
                      "0000008d420125ff0f0000a300000000ebcabfffffffff0fbfd1a100000000c1e0028b98000000003b1c"
                      "95000000007d2a8b15000000003b1500000000741c8b8000000000893c85000000008d420125ff0f0000"
                      "a300000000ebbc0fbfc131f6893485000000008b048500000000a300000000e97e0000008b3500000000"
                      "8b1d000000000fbfd1a1000000008b3c95000000008d1438a100000000c1e0028ba80000000039ea7e2e"
                      "39dd7c2a8b150000000039f274208b8000000000c7048500000000ffffffff8d420125ff0f0000a30000"
                      "0000ebae0fbfc18b1500000000891485000000008b0485000000008d3c02893d000000000fbfc18b1500"
                      "00000089049500000000c1e0028b9800000000891c95000000004281e2ff0f000089150000000083fbff"
                      "0f84000000008b150000000001d3899800000000e9000000005156575589c789d685d27e0f85db7e0b0f"
                      "bfd0f7c200f0ffff740ab8ffffffff5d5f5e59c389f10fafcba10000000029c83d000004007ce3a30000"
                      "00008b2d0000000001c589d0892c9500000000668934550000000066891c5500000000890c9500000000"
                      "31d289148500000000b80f000000eb054885c07e0d88c1ba01000000d3e239f27fee0fbfd78882000000"
                      "00b80f000000eb054885c07e0d88c1ba01000000d3e239da7fee0fbfd7c0e004008200000000e8000000"
                      "008b0495000000005d5f5e59c3"),
        engine_calls(
            {
                "cache_size": (14, 105, 530, 544), "cache_base": (25, 470, 550),
                "tile_cache": (33, 41, 167, 240, 267, 359, 394, 435, 478, 561, 676),
                "fifo_head": (58, 133, 150, 180, 195, 219, 253, 319, 342, 376),
                "fifo_tail": (64, 122, 225, 290, 419, 455),
                "cache_cursor": (70, 92, 128, 279, 296, 304, 387, 410),
                "tile_length": (99, 211, 274, 311, 401, 584),
                "fifo_offset": (142, 204, 328, 442), "fifo_tile": (160, 233, 352, 426),
                "tile_widths": (569,), "tile_heights": (577,), "tile_flags": (593,),
                "tile_log_size": (627, 664),
            },
            ("return_six", "RETURN_EQUAL", "initialize_art", (464,)),
            ("return_six", "RETURN_SAVED", "initialize_art", (483,)),
            ("reset_tile_cache", "LOCAL_PUBLIC", "tile_cache", (669,)))),
    "load_tile": (
        bytes.fromhex("535152565789c70fbfd889dac1e20283ba00000000000f8e0000000083ba00000000000f8d000000008b"
                      "3500000000c70500000000090000008a9b0000000081e3ff0000003b1d000000000f84870000008b1500"
                      "00000083faff740789d0e800000000891d00000000b90a00000089d889dac1fa1ff7f983c23088150700"
                      "000089d889dac1fa1ff7f989c2c1fa1ff7f983c230881506000000b96400000089d889dac1fa1ff7f989"
                      "c2bb0a000000c1fa1ff7fb83c230881505000000680001000068000200006800000000e80000000083c4"
                      "0ca3000000000fbfcf89c8e8000000008b148d00000000a10000000031dbe8000000008b148d00000000"
                      "8b1c8d00000000a100000000e800000000893500000000e900000000"),
        engine_calls(
            {"tile_length": (17, 255), "tile_cache": (30, 248), "diagnostic_stage": (43, 49, 271),
             "tile_archive": (59,), "open_archive": (71, 101), "archive_handle": (83, 212, 234, 260),
             "archive_name": (124, 149, 184, 199), "tile_file_offset": (229,)},
            ("return_five", "RETURN_NONPOSITIVE", "install_serial_vectors", (24,)),
            ("return_five", "RETURN_NONNEGATIVE", "install_serial_vectors", (37,)),
            ("close_handle", "CLOSE_FILE", "close_handle", (95,)),
            ("open_handle", "OPEN_FILE", "open_handle", (204,)),
            ("allocate_tile", "ALLOCATE_TILE", "tile_cache", (222,)),
            ("seek_handle", "SEEK_FILE", "seek_handle", (241,)),
            ("read_handle", "READ_FILE", "read_handle", (265,)),
            ("return_five", "RETURN_SAVED", "install_serial_vectors", (276,)),
            witnesses={"tile_cache": "tile_cache"})),
    "sector_and_input": (
        bytes.fromhex("5156575583ec0889c689d189dd668b136685d27c1c663b15000000007d130fbf5d0089cae80000000085"
                      "c00f857d0000000fbf4500c1e005668b9800000000668b800200000001d848890424895c2404eb2d0fbf"
                      "f8c1e705668bbf140000006685ff7c170fbfdf89f089cae80000000083f801750666897d00eb33ff4424"
                      "048b442404663b04247ec931ffeb120fbfdf89f089cae80000000083f80174d747663b3d000000007ce5"
                      "66c74500ffff83c4085d5f5e59c356575583ec1089c78954240c894c24080fbf4424208904248db0000a"
                      "000081e6ff07000001f6668b960000000089dd29fd89e80fbfdab90e000000f7eb0fadd001c7897c2404"
                      "8b3c2481c70008000081e7ff070000668b1c7d000000008b4424088b54240c29d08904240fbfdbb90e00"
                      "0000f7eb0fadd08b5c240429c38b4424248918668b9e000000008b04240fbfdbb90e000000f7eb0fadd0"
                      "8b74240c01c6668b1c7d0000000089e80fbfdbb90e000000f7eb0fadd001c68b442428893083c4105d5f"
                      "5ec20c005156575589dd89c689d766b80b00cd3366890e66891789ee66b80500cd336689065d5f5e59c3"
                      "cd05c3"),
        engine_calls(
            {"sector_count": (24, 162), "sectors": (59, 66), "walls": (91,), "sine": (223, 271, 316, 346)},
            ("point_in_sector", "POINT_IN_SECTOR", "point_in_sector", (37, 108, 149)))),
    "drag_point": (
        bytes.fromhex("51565789c789d189de98c1e005899000000000899804000000bb0010000089fa0fbfc2c1e005668b9016"
                      "0000006685d27d4d89fa0fbfd289d0e800000000c1e0056683b816000000007c6289d0e80000000089c2"
                      "c1e205668b92160000000fbfc2c1e00589880000000089b0040000004b6639fa74376685db7fb95f5e59"
                      "c30fbfd2c1e205668b92080000000fbfc2c1e00589880000000089b0040000004b6639fa74096685db0f"
                      "8f73ffffff5f5e59c35351525689c10fbfd8ba0010000089d8c1e005668bb0080000006639f1740a85d2"
                      "7e060fbfde4aebe585d20f8f000000000fbfd9e900000000"),
        engine_calls(
            {"walls": (15, 21, 41, 68, 90, 102, 108, 136, 148, 154, 199)},
            ("previous_wall", "LOCAL_PUBLIC", "drag_point", (58, 78)),
            ("return_wall", "RETURN_GREATER", "wall_vertex_return", (222,)),
            ("return_wall", "RETURN_SAVED", "wall_vertex_return", (230,)))),
    "sprite_movement": (
        bytes.fromhex("565783ec0489d689da89cb0fbff889f9c1e10201f9c1e10389b100000000899104000000899908000000"
                      "668b811c00000089042489f089e3e8000000008b14246685d27d07b8ffffffffeb15663b911c00000074"
                      "0a0fbfd289f8e80000000031c083c4045f5ec356575583ec0c5089cd0fbff889fec1e60201fec1e60366"
                      "8b861c0000008944240c8b8608000000894424040fbf86100000000fbf0445000000008944240831c08a"
                      "860f0000000faf44240801c02944240431c08a44242c508b44242c508b4c242c518b44242c508b4c2440"
                      "0fafd9c1e30b530fafd1c1e20b52b80000000001f08d50048d5c241c8d4c2424e80000000089c38b4424"
                      "0c663b861c000000740f6685c07c0a0fbfd089f8e8000000000fbf142489d0c1e00201c2c1e2030faf6c"
                      "2430c1fd038b820800000001e8894424040fbf74240cc1e6053b86080000007e103b86140000007f0889"
                      "8208000000eb116685db750c0fbf44240c0500400000eb030fbfc383c4105d5f5ec21400"),
        engine_calls(
            {"sprites": (26, 32, 38, 45, 79, 128, 138, 149, 169, 225, 256, 301, 337),
             "tile_heights": (157,), "sectors": (321, 329)},
            ("update_sector", "UPDATE_SECTOR", "sector_and_input", (57,)),
            ("change_sector", "CHANGE_SPRITE_SECTOR", "sprite_lists", (91, 273)),
            ("clip_move", "CLIP_MOVE", "clip_move", (243,)))),
    "tile_copy": (
        bytes.fromhex("56575583ec185053510fbf1c4500000000895c240c0fbf044500000000894424208b4424380fbf1c4500"
                      "000000895c24100fbf0445000000008944241c837c240c000f8eed000000837c2420000f8ee200000083"
                      "7c2410000f8ed700000085c00f8ecf0000008b442408833c8500000000ff750a0fbf442408e800000000"
                      "8b442438833c8500000000ff750a0fbf442438e8000000008954241831c9894c2414e9830000008b4424"
                      "0431d2eb5c8b5c243c035c24148b4c244001d185db7c4085c97c3c3b5c24107d363b4c241c7d308b7424"
                      "088b7c24180faf7c2420033cb5000000008b7424380faf5c241c031cb50000000001d98a1c0780fbff74"
                      "028819403b4424207c0231c0423b5424347c9e8b6c241845896c24183b6c240c7c0631db895c2418ff44"
                      "24148b4424143b04240f8c70ffffff83c4245d5f5ec21000"),
        engine_calls(
            {"tile_widths": (13, 41), "tile_heights": (25, 53), "tile_cache": (109, 133, 223, 239)},
            ("load_tile", "LOAD_TILE", "load_tile", (122, 146)))),
    "sprite_lists": (
        bytes.fromhex("535152565731c0bbffffffff66891c4500000000403d000400007cf031c966890d0008000031c0be0004"
                      "000089c34b89c266891c450000000089c34366891c4500000000c1e20201c2668934d51c000000403d00"
                      "1000007cd3bfffffffff66893d0000000066893dfe1f000031c0bbffffffff66891c4500000000403d00"
                      "0400007cf031c966890d0008000031c0be0004000089c34b89c266891c450000000089c34366891c4500"
                      "000000c1e20201c2668934d51e000000403d001000007cd3bfffffffff66893d0000000066893dfe1f00"
                      "00e9000000005389c30fbfc2e8000000000fbfc3e8000000005bc35351525689c3663d00047d0c0fbf05"
                      "0008000083f8ff750ab8ffffffff5e5a595bc3668b0d000800000fbfc1668b04450000000066a3000800"
                      "006685c07c0b9866c7044500000000ffff0fbfd166c7045500000000ffff0fbfc301c0668bb000000000"
                      "66893455000000006685f67c0b0fbfc666890c45000000000fbfc366890c45000000000fbfd189d0c1e0"
                      "0201d066891cc51c00000089d05e5a595bc35351525689c3663d00047d0c0fbf050008000083f8ff750a"
                      "b8ffffffff5e5a595bc3668b0d000800000fbfc1668b04450000000066a3000800006685c07c0b9866c7"
                      "044500000000ffff0fbfd166c7045500000000ffff0fbfc301c0668bb000000000668934550000000066"
                      "85f67c0b0fbfc666890c45000000000fbfc366890c45000000000fbfd189d0c1e00201d066891cc51e00"
                      "000089d05e5a595bc3520fbfd089d0e80000000089d0e8000000005ac35351525789c20fbfc889c8c1e0"
                      "0201c8c1e003668b981c0000006681fb0004750ab8ffffffff5f5a595bc30fbfc301c0663b9000000000"
                      "750f668b1c4d00000000668998000000000fbfc201c0668bb8000000006685ff7c120fbfdf668b800000"
                      "00006689045d000000000fbfc201c0668b98000000006685db7c120fbfdb668b80000000006689045d00"
                      "000000668b0d000800006685c97c0b0fbfc166891445000000000fbfda89d866c7045d00000000ffff66"
                      "8b0d0008000066890c5d0000000066891500080000c1e00201d866c704c51c000000000431c05f5a595b"
                      "c35351525789c20fbfc889c8c1e00201c8c1e003668b981e0000006681fb0004750ab8ffffffff5f5a59"
                      "5bc30fbfc301c0663b9000000000750f668b1c4d00000000668998000000000fbfc201c0668bb8000000"
                      "006685ff7c120fbfdf668b80000000006689045d000000000fbfc201c0668b98000000006685db7c120f"
                      "bfdb668b80000000006689045d00000000668b0d000800006685c97c0b0fbfc166891445000000000fbf"
                      "da89d866c7045d00000000ffff668b0d0008000066890c5d0000000066891500080000c1e00201d866c7"
                      "04c51e000000000431c05f5a595bc3535189d36685d27c076681fa00047e08b8ffffffff595bc30fbfd0"
                      "89d0c1e00201d0c1e003668b881c0000006639cb74df6681f9000474d889d0e80000000085c07ccd0fbf"
                      "c3e80000000031c0595bc3535189d36685d27c076681fa00047e08b8ffffffff595bc30fbfd089d0c1e0"
                      "0201d0c1e003668b881e0000006639cb74df6681f9000474d889d0e80000000085c07ccd0fbfc3e80000"
                      "000031c0595bc3"),
        sprite_operands()),
    "animation_register": (
        bytes.fromhex("53515289c3b9ffffffff31c08b1500000000eb0e3b1c8500000000750489c1eb054039d07cee89c85a59"
                      "5bc351565789c189d789de8b150000000081faff0100007c09b8ffffffff5f5e59c389d331c0eb0e3b0c"
                      "8500000000750489c3eb09403b05000000007cea890c9d00000000893c9d0000000089349d00000000a1"
                      "0000000039c375098d5001891500000000a100000000485f5e59c3"),
        animation_operands((14, 55, 98, 126, 139, 144), (23, 85, 107), (114,), (121,))),
    "animation_advance": (
        bytes.fromhex("53515256575589c68b1d00000000e99500000089dac1e2028b82000000008b003b82000000007d178b8a"
                      "000000000fafce01c88bba0000000039f87e0289f889dac1e2028baa0000000039e87e118b8a00000000"
                      "0fafce29c839e87d0289e889dac1e2028b8a0000000089013b820000000075348b2d000000004d892d00"
                      "0000008b0cad00000000898a000000008b0cad00000000898a000000008b04ad00000000898200000000"
                      "4b85db0f8d62ffffffe900000000"),
        shared_exit(animation_operands((10, 118, 125), (26, 102, 132, 138),
                                       (34, 53, 70, 110, 145, 151), (42, 80, 158, 164)),
                    178, "lot7p_return_six_", "initialize_art", "animation_register")),
    "init_packet_checksum": (
        bytes.fromhex("535152565731ffbe2110000089fac1e20831c0bb0800000089d131c181e10080000001c025ffff000085"
                      "c97e0231f001d281e2ffff00004b83fb017ddb31d26689c28914bd000000004781ff000100007cbae900"
                      "000000"),
        shared_exit(engine_operands((69, "packet_checksum_table")),
                    83, "lot7p_return_five_", "install_serial_vectors", "packet_checksum")),
    "neighbor_height": (
        bytes.fromhex("565783ec0c89d6895c2404894c24086683f9010f95c231db88d381c3ffffff7fb9ffffffff98c1e00566"
                      "8bb800000000668b800200000001f848890424e9720000000fbfc7c1e0056683b814000000000f8c5d00"
                      "000066837c240401752c0fbf9014000000c1e2058b921400000066837c240801750a39f27e3939da7d35"
                      "eb2a39f27d2f39da7e2beb200fbf9014000000c1e2058b920800000066837c24080174d439f27d0d39da"
                      "7e0989d3668b881400000047663b3c247e880fbfc183c40c5f5ec3"),
        engine_operands((44, "sectors"), (51, "sectors"), (75, "walls"), (97, "walls"),
                        (106, "sectors"), (141, "walls"), (150, "sectors"), (175, "walls"))),
    "point_in_sector": (
        bytes.fromhex("5156575583ec0c89c589d66685db7c09663b1d000000007c0ab8ffffffffe9b500000031c966894c2404"
                      "0fbfc3c1e005668b9000000000668b800200000001d04889442408891424e97800000098c1e0058b9800"
                      "0000000fbf8808000000c1e1058b890000000039eb7d0439e97c530fbf0424c1e0058b90040000000fbf"
                      "8008000000c1e0058b800400000039c27e0c89df89cb89f989d789c289f839f27f2239f07e1e89f729c7"
                      "0faffb89d329f30fafd901fb29c20fafd539d37f058074240401ff04248b0424663b4424080f8e7affff"
                      "ff0fbf44240483c40c5d5f5e59c3"),
        engine_operands((19, "sector_count"), (51, "sectors"), (58, "sectors"), (83, "walls"),
                        (90, "walls"), (99, "walls"), (120, "walls"), (127, "walls"), (136, "walls"))),
    "tile_animation_offset": (
        bytes.fromhex("53515289c231c00fbfdac1e3028b8b00000000c1f91883e10f8b1500000000d3fa8b8b0000000083e13f"
                      "85c97e5e8b9b0000000081e3c000000081fb8000000072154181fb80000000762981fbc0000000742e5a"
                      "595bc383fb4075308d1c0989d0c1fa1ff7fb89d039ca7c2089d829d05a595bc389d0c1fa1ff7f989d05a"
                      "595bc389d0c1fa1ff7f989d0f7d85a595bc3"),
        engine_operands((15, "tile_flags"), (27, "animation_tick"), (35, "tile_flags"), (48, "tile_flags"))),
    "packet_checksum": (
        bytes.fromhex("5351565789c689d731d231c0eb2331c98a0c0689d3c1fb0881e3ffff000031cbc1e20881e2ffff000033"
                      "149d00000000400fbfdf39d87cd689d025ffff00005f5e595bc3"),
        engine_operands((44, "packet_checksum_table"))),
}
ENGINE_EXPORTS = {stem: {f"lot7p_{stem}_": 0} for stem in ENGINE_MODULES}
ENGINE_EXPORTS["clip_trace"] = {"lot7p_nudge_from_clip_line_": 0, "lot7p_trace_clip_lines_": 351}
ENGINE_EXPORTS["view_window"] = {
    "lot7p_build_view_angles_": 0, "lot7p_set_view_window_": 191, "lot7p_cache_map_tiles_": 434}
ENGINE_EXPORTS["keyboard_axes"] = {"lot7p_update_keyboard_axes_": 0}
ENGINE_EXPORTS["vga_modes"] = {
    "lot7p_set_vga_350_": 0, "lot7p_set_vga_480_split_": 181, "lot7p_clear_planar_screen_": 490}
ENGINE_EXPORTS["draw_planar_text"] = {"lot7p_draw_planar_text_": 0, "lot7p_draw_status_message_": 722}
ENGINE_EXPORTS["screen_text_and_projection"] = {
    "lot7p_project_sprite_anchor_": 0, "lot7p_draw_screen_text_": 169, "lot7p_next_random_": 503}
ENGINE_EXPORTS["screen_capture"] = {"lot7p_read_planar_pixel_": 0, "lot7p_save_pcx_": 224}
ENGINE_EXPORTS["communications_interrupts"] = {"lot7p_ipx_receive_interrupt_": 0, "lot7p_serial_handler_": 225}
ENGINE_EXPORTS["ipx_init"] = {"lot7p_initialize_ipx_": 0}
ENGINE_EXPORTS["serial_shutdown"] = {"lot7p_shutdown_serial_": 0}
ENGINE_EXPORTS["ipx_and_serial_send"] = {"lot7p_send_ipx_": 0, "lot7p_queue_serial_byte_": 617}
ENGINE_EXPORTS["ipx_nodes"] = {"lot7p_register_node_": 0, "lot7p_unregister_node_": 577}
ENGINE_EXPORTS["dos_memory_and_interrupt"] = {
    "lot7p_allocate_dos_memory_": 0, "lot7p_call_real_mode_interrupt_": 64}
ENGINE_EXPORTS["serial_init_and_ipx_shutdown"] = {"lot7p_initialize_serial_": 0, "lot7p_shutdown_ipx_": 523}
ENGINE_EXPORTS["control_packets"] = {
    "lot7p_handle_control_packet_": 0, "lot7p_send_join_": 330, "lot7p_send_leave_": 362}
ENGINE_EXPORTS["angle_and_sqrt"] = {"lot7p_vector_angle_": 0, "lot7p_table_sqrt_": 230,
                                    "lot7p_iterative_sqrt_": 290}
ENGINE_EXPORTS["animation_register"] = {"lot7p_find_animation_": 0, "lot7p_set_animation_": 44}
ENGINE_EXPORTS["sprite_lists"] = {
    "lot7p_reset_sprites_": 0, "lot7p_link_sprite_": 0xd8, "lot7p_insert_sector_": 0xed,
    "lot7p_insert_status_": 0x18c, "lot7p_unlink_sprite_": 0x22b,
    "lot7p_remove_sector_": 0x23f, "lot7p_remove_status_": 0x31f,
    "lot7p_change_sector_": 0x3ff, "lot7p_change_status_": 0x44f,
}
ENGINE_EXPORTS["tile_cache"] = {
    "lot7p_reset_tile_cache_": 0, "lot7p_allocate_tile_": 80, "lot7p_permanent_tile_": 487,
}
ENGINE_EXPORTS["sector_and_input"] = {
    "lot7p_update_sector_": 0, "lot7p_rotate_point_": 182,
    "lot7p_read_mouse_motion_": 382, "lot7p_bios_print_screen_": 420,
}
ENGINE_EXPORTS["drag_point"] = {"lot7p_drag_point_": 0, "lot7p_previous_wall_": 177}
ENGINE_EXPORTS["sprite_movement"] = {"lot7p_set_sprite_": 0, "lot7p_move_sprite_": 103}
ENGINE_PUBLICS = {next(iter(exports)): stem for stem, exports in ENGINE_EXPORTS.items()}
ENGINE_OPERANDS = {bindings for _, bindings in ENGINE_MODULES.values() if bindings}


def bound_array_target(binding, code, defines):
    anchor, delta, _ = ENGINE_ARRAYS[binding.symbol]
    if isinstance(defines, dict):
        value = defines.get(anchor)
    else:
        prefix = f"-D{anchor}="
        values = [d[len(prefix):] for d in defines if d.startswith(prefix)]
        if len(values) != 1:
            raise ValueError(f"Missing or ambiguous engine anchor {anchor}")
        value = int(values[0], 0)
    if type(value) is not int or not 0 <= value < 1 << 32:
        raise ValueError(f"Invalid engine anchor {anchor}")
    site = binding.offset
    addend = int.from_bytes(code[site:site+4], "little", signed=True)
    target = value + delta + addend
    if not 0 <= target < 1 << 32:
        raise ValueError("Engine array address outside 32-bit reach")
    return target


def palette_anchors(stem, fields):
    """Validate the individual NASM palette addresses before reducing them to OMF bases."""
    if not 0 < fields["CODE_BASE"] < 1 << 32:
        raise ValueError("Invalid palette code offset")
    if stem == "setup_effect_palette":
        rgb = fields["BASE_PALETTE"]
        version = rgb + 0xd4624
        expected = {"BASE_PALETTE_GREEN": rgb + 1, "BASE_PALETTE_BLUE": rgb + 2,
                    "RED_SHADE_TABLE": rgb + 768 + 14 * 4, "BLUE_SHADE_TABLE": rgb + 768 + 15 * 4,
                    "EFFECT_REMAP": version - 0x6eedc, "REMAP_PALETTE": ENGINE_CALLS[stem]["REMAP_PALETTE"]}
        bases = {"MAP_VERSION": version}
    else:
        version = fields["PALETTE_LOADED"] - 0x110c
        cache = fields["CACHE_MEMORY"]
        bases = {"MAP_VERSION": version, "CACHE_BASE": cache, "ALLOCATE_BYTES": fields["ALLOCATE_MEMORY"]}
        expected = {"SHADE_COUNT": version + 0x10f0, "SHADE_TABLES": version - 0xd4324,
                    "CACHE_AVAILABLE": cache + 4, "RESET_TILE_CACHE": ENGINE_CALLS[stem]["RESET_TILE_CACHE"]}
        if stem == "load_palette":
            base = fields["OPEN_FILE"]
            shader = fields["SET_SHADE_TABLE"]
            bases.update(OPEN_FILE=base, SET_SHADE_TABLE=shader, PALETTE_FILENAME=fields["PALETTE_FILENAME"])
            expected.update(FILE_LENGTH=base + 0x53f, READ_FILE=base + 0x269, CLOSE_HANDLE=base + 0x339,
                            SET_TRANSLUCENCY_TABLE=shader + 0x54d, TRANSLUCENCY_TABLE=cache + 0x17,
                            TRANSLUCENCY_ENABLED=cache + 0x1b, RGB_PALETTE=version - 0xd4624,
                            CURRENT_PALETTE=version - 0x538, RESTORE_REGISTERS=ENGINE_EXITS[stem])
        else:
            expected["RETURN_FIVE_REGISTERS"] = ENGINE_EXITS[stem]
    if any(fields[key] != value for key, value in expected.items()):
        raise ValueError("Inconsistent palette data, shared exit or call target")
    return bases


def map_anchors(stem, fields):
    """File I/O and the archive reader share the version-4 world arrays."""
    version = fields["MAP_VERSION"]
    sectors = version - 0x286d4
    sprites = sectors - 4096 * 40
    visibility = version - 0x68df4
    expected = {"SECTORS": sectors, "SPRITES": sprites, "SECTOR_COUNT": version + 0x10f6}
    bases = {"MAP_VERSION": version, **expected}
    if stem == "load_map":
        seek, reset = fields["SEEK_FILE"], fields["RESET_SPRITES"]
        expected.update(SPRITE_LISTS=visibility, LINK_SPRITE=reset + 216,
                        READ_ITEMS=seek + 385, CLEAR_DWORDS=seek + 847)
        bases.update(SEEK_STREAM=seek, RESET_SPRITES=reset,
                     MAP_FILE=fields["MAP_FILE"], MAP_OFFSETS=fields["MAP_OFFSETS"])
    else:
        if not 0 < fields["CODE_BASE"] < 1 << 32:
            raise ValueError("Invalid map file code offset")
        opened = fields["OPEN_FILE"]
        bases["OPEN_FILE"] = opened
        expected.update(WALL_COUNT=version + 0x10f4, WALLS=sectors + 1024 * 32,
                        CLOSE_HANDLE=opened + 0x339, RESTORE_MAP_REGISTERS=ENGINE_EXITS[stem])
        if stem == "load_map_file":
            expected.update(ENGINE_CALLS[stem], READ_FILE=opened + 0x269, SPRITE_VISIBILITY=visibility,
                            WALL_VISIBILITY=visibility + 512, SPRITE_STATUS=sprites + 30, SPRITE_SECTOR=sprites + 28)
        else:
            expected.update(WRITE_FILE=opened + 0x36c, STATUS_SPRITE_HEADS=version + 0x88c,
                            NEXT_STATUS_SPRITE=sprites - 0xab00)
    if any(fields[name] != value for name, value in expected.items()):
        raise ValueError("Inconsistent map records or call targets")
    return bases


def display_anchors(stem, fields):
    """Cross-check the original field names against the packed DPMI, vector and cache layouts."""
    if not 0 < fields["CODE_BASE"] < 1 << 32:
        raise ValueError("Invalid display code offset")
    if stem == "setup_display":
        mv = fields["COPY_PHASE"] + 0x584
        height = fields["DISPLAY_HEIGHT"]
        bases = {"MAP_VERSION": mv, "MODE_HEIGHT": height}
        expected = {**ENGINE_CALLS[stem], "RESTORE_REGISTERS": ENGINE_EXITS[stem],
                    "DISPLAY_COPY_MODE": height - 5, "COPY_FLAGS": mv - 0x580, "COPY_PAGE": mv - 0x588,
                    "REQUESTED_DISPLAY_MODE": mv - 0x594, "RGB_PALETTE": mv - 0xd4624, "DRAW_MODE": mv + 0x108e}
    elif stem == "copy_display_buffer":
        mv = fields["COPY_PHASE"] + 0x584
        bases = {"MAP_VERSION": mv, "MODE_HEIGHT": fields["CURRENT_VESA_BANK"] + 7,
                 "WRITE_PORT_WORD": fields["WRITE_PORT_WORD"]}
        expected = {"RETURN_FIVE_REGISTERS": ENGINE_EXITS[stem], "VESA_BANK_SHIFT": mv + 0x110d}
    elif stem == "measure_retrace":
        return {}
    elif stem == "setup_copy_display":
        bases = {"VIDEO_MODE_ERROR": fields["VIDEO_MODE_ERROR"]}
        expected = {**ENGINE_CALLS[stem], "REPORT_MODE_ERROR": ENGINE_EXITS[stem]}
    elif stem == "set_vesa_mode":
        regs = fields["REAL_MODE_REGISTERS"]
        mv = regs - 0x1148
        bases = {"MAP_VERSION": mv, "ALLOCATE_BYTES": fields["FILL_BYTES"] - 0x6b,
                 "DPMI_REGISTERS": fields["INT386X"] - 30}
        expected = {"REAL_MODE_EAX": regs + 28, "REAL_MODE_ECX": regs + 24, "REAL_MODE_ES": regs + 34,
                    "VESA_BANK_SHIFT": mv + 0x110d, "RETURN_FIVE_REGISTERS_WITH_LOCALS": ENGINE_EXITS[stem]}
    else:
        # The old VIDEO labels select the serial and IPX backends.
        mv = fields["RESOURCE_HANDLE"] + 0x614
        cache = fields["FRAMEBUFFER_ALLOCATION"]
        guard = fields["DISABLE_INTERRUPTS"]
        bases = {"MAP_VERSION": mv, "CACHE_BASE": cache, "INTERRUPT_GUARD": guard,
                 "OPEN_FILE": fields["CLOSE_HANDLE"] - 0x339, "ALLOCATE_BYTES": fields["FREE_MEMORY"] - 0x3b0}
        expected = {**ENGINE_CALLS[stem], "VIDEO_READY": mv + 0x10e8, "VIDEO_DRIVER": mv + 0x1092,
                    "INPUT_DEVICE": mv + 0x1091, "INPUT_DEVICE_READY": mv + 0x10f2,
                    "PALETTE_ALLOCATION": cache + 23, "SET_INTERRUPT_VECTOR": guard + 2,
                    "ENABLE_INTERRUPTS": guard + 47, "CLOSE_HANDLE": guard + 874}
        for vector, offset in (("DIVIDE", 0x4e), ("KEYBOARD", 0x54), ("TIMER", 0x5a)):
            expected[f"SAVED_{vector}_OFFSET"] = mv + offset
            expected[f"SAVED_{vector}_SELECTOR"] = mv + offset + 4
    if any(fields[k] != v for k, v in expected.items()):
        raise ValueError("Inconsistent display state or control transfer")
    return bases


def table_anchors(stem, fields):
    """Check the renderer's NASM field names against the shared C arrays."""
    if stem == "draw_translucent_pass":
        mv = fields["TILE_WIDTHS"] + 0x609d4
        anchors = {"MAP_VERSION": mv}
        expected = {"TILE_WIDTHS": mv - 0x609d4, "TILE_HEIGHTS": mv - 0x5e9d4,
                    "CLIP_UPPER_Y": mv - 0xc33dc, "CLIP_LOWER_Y": mv - 0xc38dc,
                    "VIEW_LEFT": mv - 0x518, "DRAW_MODE": mv + 0x108e, "TEXTURE_TILE": mv + 0x10de}
    else:
        mv = fields["SQUARE_ROOT_TABLE"] + 0x8315c
        files, handle = fields["TABLES_FILE"], fields["OPEN_HANDLE"]
        cache = fields["TABLES_READY"] - 18
        if not 0 < fields["CODE_BASE"] < 1 << 32:
            raise ValueError("Invalid table loader code base")
        anchors = {"MAP_VERSION": mv, "SPRITES": mv - 0x506d4, "CACHE_BASE": cache,
                   "OPEN_FILE": handle, "TABLES_FILE": files}
        expected = {"CODE_BASE": fields["CODE_BASE"], "TABLES_READY": cache + 18,
                    "SQUARE_ROOT_TABLE": mv - 0x8315c, "SINE_TABLE": mv - 0x517d4,
                    "TABLE_BLOCK_1": mv - 0x8115c, "TABLE_BLOCK_2": mv - 0x833dc,
                    "TABLE_BLOCK_3": mv - 0x9f7dc, "TABLE_BLOCK_4": mv - 0x9fbdc,
                    "SETUP_BYTES": mv + 0x108e, "SETUP_EXTRA_BYTES": mv + 0x10f8, "SETUP_PARAMETER": mv - 0x528,
                    "TABLES_FILE": files, "SETUP_FILE": files + 11, "OPEN_HANDLE": handle,
                    "READ_HANDLE": handle + 0x269, "CLOSE_HANDLE": handle + 0x339}
    if fields != {**expected, **ENGINE_CALLS[stem]}:
        raise ValueError("Wrong table, screen or file entry address")
    return anchors


def engine_anchors(stem, defines):
    """Some NASM units name individual fields. Recover and cross-check the array bases."""
    if isinstance(defines, dict) or (stem not in ENGINE_ARGUMENTS and
                                     stem not in {"drag_point", "sprite_movement", "tile_copy"}):
        return defines
    values = {}
    for arg in defines:
        name, sep, number = arg[2:].partition("=")
        if not arg.startswith("-D") or not sep or name in values:
            raise ValueError("Invalid or repeated engine definition")
        values[name] = int(number, 0)
    if stem in ENGINE_ARGUMENTS:
        if values.keys() != ENGINE_ARGUMENTS[stem]:
            raise ValueError("Missing or unexpected engine state or runtime target")
        if stem in ("clip_move", "clip_trace"):
            if values["SECTOR_COUNT"] - values["SECTOR_QUEUE"] != 0xd5e42:
                raise ValueError("Inconsistent clip array and count anchors")
            if stem == "clip_move":
                values["MAP_VERSION"] = values["SECTOR_QUEUE"] + 0xd4d4c
            return values
        if stem in ("draw_rooms", "project_wall_span"):
            if stem == "draw_rooms":
                fields = ROOM_FIELDS
                mv = values["TICK_COUNT"] - 0x44
                bases = {"MAP_VERSION": mv, "SPRITES": mv - 0x506d4, "SECTOR_COUNT": mv + 0x10f6,
                         "MODE_HEIGHT": values["VIDEO_GATE"] + 5, "SET_SHADE_TABLE": values["PATCH_DRAW_TABLE"]}
                if any(values[name] != value for name, value in ENGINE_CALLS[stem].items()):
                    raise ValueError("Incorrect room renderer call")
            else:
                fields = PROJECT_FIELDS
                mv = values["VIEW_X"] + 0x52c
                bases = {"MAP_VERSION": mv, "SECTORS": mv - 0x286d4}
                if values["PROJECT_WALL_RETURN"] != ENGINE_EXITS[stem]:
                    raise ValueError("Incorrect wall projection exit")
            for field, (name, addend) in fields.items():
                anchor, offset, _ = ENGINE_ARRAYS["_lot7p_" + name]
                if values[field] != bases[anchor] + offset + addend:
                    raise ValueError("Incorrect room renderer state member")
            return bases
        if stem == "keyboard_axes":
            mv = values["TURN_AXIS"] - 0x34
            keys = mv + 0x10f8
            expected = {"INPUT_TICK_EPILOGUE": ENGINE_EXITS[stem], "KEY_STATE": mv - 0x507d4,
                        "FORWARD_KEY": keys, "BACKWARD_KEY": keys + 1, "LEFT_KEY": keys + 2,
                        "RIGHT_KEY": keys + 3, "STRAFE_MODIFIER_KEY": keys + 5,
                        "TURN_AXIS": mv + 0x34, "STRAFE_AXIS": mv + 0x38, "FORWARD_AXIS": mv + 0x3c}
            if values != expected:
                raise ValueError("Wrong keyboard controls, axes or return")
            return {"MAP_VERSION": mv}
        if stem == "view_window":
            mv = values["MAP_VERSION"]
            if (values["SECTORS"] != mv - 0x286d4 or values["SPRITES"] != mv - 0x506d4
                    or values["SECTOR_COUNT"] != mv + 0x10f6):
                raise ValueError("Inconsistent view, sprite or sector address")
            return values
        if stem in ("draw_vga_line", "draw_map_grid", "vga_modes"):
            if stem == "draw_vga_line" and values["VIDEO_OFFSET"] != values["SCREEN_HEIGHT"] + 4:
                raise ValueError("Inconsistent planar height and bit offset")
            anchors = {"MAP_VERSION": values["SCREEN_HEIGHT"] + 0x5a4}
            if stem == "vga_modes":
                anchors["MODE_HEIGHT"] = values["SAVED_MODE_HEIGHT"]
            return anchors
        if stem == "draw_planar_text":
            # The shared NASM font include is relative to the sprite base.
            return {"MAP_VERSION": values["SPRITES"] + 0x506d4}
        if stem == "screen_text_and_projection":
            mv = values["MAP_VERSION"]
            if values["SPRITES"] != mv - 0x506d4 or values["SECTOR_COUNT"] != mv + 0x10f6:
                raise ValueError("Inconsistent screen text sprite or setup address")
            return values
        if stem in ("draw_atlas_text", "draw_number"):
            expected = dict(ENGINE_CALLS[stem], RESTORE_REGISTERS=ENGINE_EXITS[stem])
            anchors = {}
            if stem == "draw_atlas_text":
                version = values["TILE_CACHE_OFFSETS"] + 0x6cedc
                expected.update(TILE_CACHE_OFFSETS=version - 0x6cedc, FRAMEBUFFER=version - 0x5a8,
                                DISPLAY_BANK=version - 0x57c, DRAW_MODE=version + 0x108e)
                anchors["MAP_VERSION"] = version
            if values != expected:
                raise ValueError("Inconsistent atlas state, callee or text exit")
            return anchors
        if stem in ("load_map_file", "save_map_file", "load_map"):
            return map_anchors(stem, values)
        if stem in ("set_vesa_mode", "setup_copy_display", "engine_shutdown", "setup_display",
                    "copy_display_buffer", "measure_retrace"):
            return display_anchors(stem, values)
        if stem in ("initialize_engine_tables", "draw_translucent_pass"):
            return table_anchors(stem, values)
        if stem in ("load_palette", "remap_palette", "setup_effect_palette"):
            return palette_anchors(stem, values)
        if stem == "dos_memory_and_interrupt":
            values["ALLOCATE_BYTES"] = values.pop("FILL_BYTES") - 0x6b
        if stem in ("serial_init_and_ipx_shutdown", "serial_shutdown", "ipx_init"):
            values["INTERRUPT_GUARD"] = values.pop("SET_INTERRUPT_VECTOR") - 2
        if stem == "send_game_packet":
            values["INTERRUPT_GUARD"] = values.pop("DISABLE_INTERRUPTS")
        if stem == "restore_serial_vectors":
            registers = values.pop("INTERRUPT_REGISTERS")
            if values.pop("SIMULATE_INTERRUPT") != registers + 30:
                raise ValueError("Inconsistent DOS interrupt entry points")
            values["DPMI_REGISTERS"] = registers
        return values
    try:
        if stem == "drag_point":
            bases = {"SECTORS": values.pop("WALLS") - 0x8000}
        else:
            bases = {"MAP_VERSION": values.pop("TILE_HEIGHTS") + 0x5e9d4}
            if stem == "tile_copy":
                art = bases["MAP_VERSION"]
                expected = {"TILE_WIDTHS": art - 0x609d4, "TILE_CACHE_OFFSETS": art - 0x6cedc}
            else:
                sprites = values.pop("SPRITES_X")
                sectors = values.pop("SECTOR_CEILING_Z") - 8
                if bases["MAP_VERSION"] - 0x5e9d4 != sprites - 0xe300 or sectors != sprites + 4096 * 40:
                    raise ValueError("Inconsistent tile, sprite and sector bases")
                bases.update(SPRITES=sprites, SECTORS=sectors)
                expected = {"SPRITES_Y": sprites + 4, "SPRITES_Z": sprites + 8,
                            "SPRITES_SECTOR": sprites + 28, "SPRITES_TILE": sprites + 16,
                            "SPRITES_Y_REPEAT": sprites + 15, "SECTOR_FLOOR_Z": sectors + 20}
            if values != {**expected, **ENGINE_CALLS[stem]}:
                raise ValueError("Wrong engine fields or call displacements")
            return bases
    except KeyError as exc:
        raise ValueError("Missing engine field") from exc
    if values:
        raise ValueError("Unexpected wall definition")
    return bases


def engine_opcode(binding):
    if binding.define == "CHANNEL_RETURN":
        if binding.offset not in (25, 33, 475):
            raise ValueError("Unexpected channel exit")
        return {25: b"\x0f\x84", 33: b"\x0f\x8e", 475: b"\xe9"}[binding.offset]
    if binding.define == "RETURN_NOT_EQUAL":
        return b"\x0f\x85"
    if binding.define == "RETURN_EQUAL":
        return b"\x0f\x84"
    if binding.define == "RETURN_NONPOSITIVE":
        return b"\x0f\x8e"
    if binding.define == "RETURN_NONNEGATIVE":
        return b"\x0f\x8d"
    if binding.define == "RETURN_GREATER":
        return b"\x0f\x8f"
    if binding.define in ("RETURN_SAVED", "CAPTURE_RETURN", "TRACE_RETURN", "MOVE_RETURN"):
        return b"\xe9"
    return b"\xe8"


def bind_engine(fragment, defines):
    matches = [stem for stem in (*ENGINE_MODULES, *ENGINE_FLAT_UNITS) if matches_engine(stem, fragment)]
    if len(matches) != 1 or type(fragment) is not engine_type(matches[0]):
        raise ValueError("Unqualified engine module or external declarations")
    stem = matches[0]
    defines = engine_anchors(stem, defines)
    relocated = bytearray(fragment.data)
    for binding in fragment.bindings:
        site = binding.offset
        if getattr(binding, "kind", "abs32") == "rel32":
            opcode = engine_opcode(binding)
            if fragment.data[site-len(opcode):site+4] != opcode + bytes(4):
                raise ValueError("Expected a direct call or shared exit jump")
            if binding.define == "LOCAL_PUBLIC":
                target = ENGINE_EXPORTS[stem][binding.symbol]
            elif binding.define in ("RETURN_SAVED", "RETURN_GREATER", "RETURN_EQUAL", "RETURN_NOT_EQUAL",
                                      "RETURN_NONPOSITIVE", "RETURN_NONNEGATIVE"):
                target = ENGINE_EXITS[stem]
            elif binding.define in ENGINE_RUNTIME_CALLS:
                anchor, offset = ENGINE_RUNTIME_CALLS[binding.define]
                base = defines.get(anchor)
                if type(base) is not int or not 0 < base < (1 << 31) - offset:
                    raise ValueError("Missing or out-of-range engine runtime entry")
                target = base + offset
            else:
                target = ENGINE_CALLS[stem][binding.define]
            displacement = target - (site + 4)
            relocated[site:site+4] = displacement.to_bytes(4, "little", signed=True)
        elif binding in (SERIAL_HANDLER, IPX_HANDLER):
            target = defines.get(binding.define)
            if type(target) is not int or not 0 < target < 1 << 32:
                raise ValueError("Missing or invalid communications handler address")
            relocated[site:site+4] = target.to_bytes(4, "little")
        else:
            target = bound_array_target(binding, fragment.data, defines)
            relocated[site:site+4] = target.to_bytes(4, "little")
    return bytes(relocated)


class EngineFragment(Abs32Fragment):
    """Relocate signed array displacements relative to the assembly anchors."""

    bind = bind_engine


class EngineExitFragment(Mixed32Fragment):
    """Bind engine calls and jumps as well as absolute data references."""

    bind = bind_engine


def engine_type(stem):
    return EngineExitFragment if stem in ENGINE_MIXED else EngineFragment


ENGINE_HEADERS = {
    "project_wall_span": ("maptypes.h", "engtabs.h"),
    "view_window": ("maptypes.h", "sprlist.h", "tileart.h"),
    "screen_text_and_projection": ("sprlist.h", "tileart.h", "engtabs.h"),
    "draw_atlas_text": ("tileart.h", "engtabs.h"),
    "screen_capture": ("artio.h", "engtabs.h"),
    "can_see": ("maptypes.h",),
    "communications_interrupts": ("serial.h", "ipxbuf.h"),
    "ipx_init": ("serial.h", "ipxbuf.h", "netnodes.h"),
    "serial_shutdown": ("serial.h",),
    "ipx_and_serial_send": ("serial.h", "ipxbuf.h", "netnodes.h"),
    "send_game_packet": ("serial.h", "ipxbuf.h"),
    "control_packets": ("netnodes.h",), "ipx_nodes": ("netnodes.h",),
    "prepare_serial_buffers": ("serial.h",),
    "serial_init_and_ipx_shutdown": ("serial.h",),
    "dos_memory_and_interrupt": ("vectors.h", "dosregs.h"),
    "load_map_file": ("maptypes.h", "sprlist.h", "artio.h", "mapio.h"),
    "save_map_file": ("maptypes.h", "sprlist.h", "artio.h", "mapio.h"),
    "load_map": ("maptypes.h", "sprlist.h", "stream.h", "mapio.h"),
    "set_vesa_mode": ("vectors.h", "dosregs.h"),
    "engine_shutdown": ("tileart.h", "artio.h", "palettes.h"),
    "angle_and_sqrt": ("engtabs.h",),
    "draw_translucent_pass": ("tileart.h", "engtabs.h"),
    "initialize_engine_tables": ("artio.h", "engtabs.h"),
    "load_palette": ("tileart.h", "artio.h", "palettes.h"), "remap_palette": ("tileart.h", "palettes.h"),
    "setup_effect_palette": ("palettes.h",),
    "initialize_art": ("tileart.h", "artio.h"), "load_tile": ("tileart.h", "artio.h"),
    "install_serial_vectors": ("vectors.h", "dosregs.h"), "restore_serial_vectors": ("vectors.h", "dosregs.h"),
    "tile_cache": ("tileart.h",),
    "sector_and_input": ("maptypes.h",),
    "point_in_sector": ("maptypes.h",), "neighbor_height": ("maptypes.h",), "drag_point": ("maptypes.h",),
    "animation_register": ("animlist.h",), "animation_advance": ("animlist.h",),
    "sprite_lists": ("sprlist.h",), "sprite_movement": ("maptypes.h", "sprlist.h", "tileart.h"),
    "tile_copy": ("tileart.h",),
}
ENGINE_RECORD_CUTS = {
                      "clip_move": (177, 351, 523, 697),
                      "clip_trace": (172, 345, 518, 693, 866),
                      "project_wall_span": (174, 353, 531, 708, 883),
                      "draw_rooms": (94, 269, 441, 560, 735, 913),
                      "setup_display": (171, 343, 515),
    "keyboard_axes": (178, 354),
    "draw_vga_line": (175, 349, 527, 700, 873, 1047, 1219, 1406),
    "view_window": (173, 310, 488), "draw_map_grid": (175, 362, 549), "vga_modes": (176, 348, 523),
    "draw_planar_text": (173, 346, 518, 691), "screen_text_and_projection": (172, 349, 522),
                      "can_see": (174, 347), "draw_number": (173, 347),
                      "draw_atlas_text": (172, 346, 522), "screen_capture": (176, 351, 524, 696, 868, 1040, 1212),
                      "communications_interrupts": (172, 346, 523), "report_profile": (173, 349),
                      "ipx_init": (107, 281, 453, 626, 798), "serial_shutdown": (173,),
                      "ipx_and_serial_send": (175, 347, 521, 693), "send_game_packet": (173, 347),
                      "prepare_serial_buffers": (84,), "dos_memory_and_interrupt": (172,),
                      "control_packets": (173, 346), "serial_init_and_ipx_shutdown": (142, 318, 494),
                      "ipx_nodes": (177, 350, 523, 698),
                      "load_map_file": (172, 344), "save_map_file": (175, 347), "load_map": (108, 281, 458),
                      "set_vesa_mode": (172,), "engine_shutdown": (95, 238), "setup_copy_display": (174,),
                      "angle_and_sqrt": (174, 347), "initialize_engine_tables": (130,),
                      "draw_translucent_pass": (172,), "load_palette": (130, 303), "setup_effect_palette": (173,),
                      "point_in_sector": (173,), "neighbor_height": (172,), "animation_advance": (177,),
                      "sprite_lists": (174, 347, 519, 694, 871, 1044), "sprite_movement": (173, 346),
                      "drag_point": (173,), "tile_copy": (173,), "sector_and_input": (174, 350),
                      "load_tile": (174,), "tile_cache": (174, 346, 519),
                      "initialize_art": (100, 276, 449, 621), "install_serial_vectors": (157,)}


# A Watcom 9.5b flat CODE unit with external operands. The private globals
# move between editions, so the source-only build binds one image at a time.
@dataclass(frozen=True)
class FlatUnit:
    size: int
    digest: str
    publics: tuple
    headers: tuple
    cuts: tuple
    bindings: tuple
    bss_size: int | None = 0


# New flat engine units pin a digest instead of keeping a second copy of
# the instructions. Only the checked LEDATA from this compilation is bound.
ENGINE_FLAT_UNITS = {
    "intersect_segments": FlatUnit(
        563, "737d9045605815fabc81af821bf23c4a2a55782aafa57b9f3c8311276453ca2b",
        (("lot7p_intersect_segments_", 0),), (), (174, 346, 520), ()),
    "timing_and_box_test": FlatUnit(
        365, "6a3c32c226c92e556c433aa59e6739766546aa2fe3e5ec35ba486794859c03f3",
        (("lot7p_reset_timing_counters_", 0), ("lot7p_segment_crosses_box_", 52)), ("serial.h",), (172, 346),
        engine_operands((8, "profile_counts"), (20, "frame_count"), (26, "tick"),
                        (32, "animation_tick"), (37, "serial_tick"), (44, "last_receive"))),
}
ENGINE_FLAT_PUBLICS = {unit.publics[0][0]: stem for stem, unit in ENGINE_FLAT_UNITS.items()}
ENGINE_EXPORTS.update((stem, dict(unit.publics)) for stem, unit in ENGINE_FLAT_UNITS.items())
ENGINE_OPERANDS.update(unit.bindings for unit in ENGINE_FLAT_UNITS.values() if unit.bindings)


def matches_engine(stem, fragment):
    if stem in ENGINE_FLAT_UNITS:
        unit = ENGINE_FLAT_UNITS[stem]
        return (fragment.bindings == unit.bindings and len(fragment) == unit.size
                and sha256(fragment.data).hexdigest() == unit.digest)
    return (fragment.data, fragment.bindings) == ENGINE_MODULES[stem]


# NASM names some structure members individually. C uses the
# enclosing array and carries these byte displacements in LEDATA.
PROLOGUE_MEMBERS = {
    "FLOOR_Z": 20, "WALL_PIC": 16,
    "SPRITE_X": 0, "SPRITE_Y": 4, "SPRITE_Z": 8, "SPRITE_STATUS": 12,
    "SPRITE_SHADE": 13, "SPRITE_X_REPEAT": 14, "SPRITE_Y_REPEAT": 15,
    "SPRITE_TILE": 16, "SPRITE_ANGLE": 18, "SPRITE_X_VELOCITY": 20,
    "SPRITE_Y_VELOCITY": 22, "SPRITE_Z_VELOCITY": 24, "SPRITE_OWNER": 26, "SPRITE_TAGS": 32,
}


PROLOGUE_SYMBOLS = {
    "FLOOR_Z": "sectors", "VIEW_WIDTH": "player_view_width", "KEY_STATE": "input_state",
    "BASE_FORWARD": "forward_axis", "BASE_STRAFE": "strafe_axis", "BASE_TURN": "turn_axis",
    "WALL_PIC": "walls", "INPUT_DEVICE": "input_ready", "PANEL_RESOURCE_INDEX": "effects_level",
    "SELECTOR_RESOURCE_INDEX": "music_level", "PANEL_WALL": "effects_wall", "SELECTOR_WALL": "music_wall",
    "PANEL_RESOURCES": "volume_levels", "PACKED_RESOURCE_INDICES": "volume_settings",
}


def prologue_opcode(field):
    if field.define == "RESTORE_REGISTERS":
        return bytes.fromhex("0f84")
    if field.define == "INPUT_EPILOGUE":
        return bytes.fromhex("e9" if field.offset == 1155 else "0f86")
    return bytes.fromhex("e8")


def prologue_fields(arrays, calls):
    fields = []
    for define, owner, sites in arrays:
        name = PROLOGUE_SYMBOLS.get(define, define.lower())
        if define.startswith("SPRITE_"):
            name = "sprites"
        for site in sites:
            pos, addend = site if isinstance(site, tuple) else (site, 0)
            fields.append(Mixed32Binding("abs32", pos, f"_lot7p_{name}", define,
                                         f"src/game/{owner}.asm", addend))
    for define, name, owner, sites in calls:
        for pos in sites:
            fields.append(Mixed32Binding("rel32", pos, f"lot7p_{name}_", define, f"src/game/{owner}.asm"))
    return tuple(sorted(fields, key=lambda b: b.offset))


PROLOGUE_UNITS = {
    "prologue_spawn": FlatUnit(
        789, "2fb72bf542494274095ec5a3b799ca7e839828313b2c5bd53a24c37ee41e376c",
        (('lot7p_initialize_player_sprites_', 0), ('lot7p_initialize_player_view_', 232), ('lot7p_choose_sector_position_', 400), ('lot7p_play_sprite_sound_', 601)),
        ('maptypes.h', 'sprlist.h', 'proplay.h'), (156, 328, 501, 673),
        prologue_fields(
            (
                ("FIRST_PLAYER", "prologue_tick", (7,)),
                ("PLAYER_SECTOR", "prologue_sector_tags", (29,)),
                ("PLAYER_SPRITE", "prologue_interface_controls", (44,)),
                ("PLAYER_X", "prologue_tick", (61, 676, 714)),
                ("PLAYER_Y", "prologue_tick", (75, 662, 731)),
                ("PLAYER_Z", "prologue_tick", (89,)),
                ("PLAYER_ANGLE", "prologue_tick", (152, 636)),
                ("NEXT_PLAYER", "prologue_tick", (223,)),
                ("LOCAL_PLAYER", "game_initialized_state_tables", (244, 349, 628, 707)),
                ("VIEW_WIDTH", "prologue_interface_controls", (253, 280, 357)),
                ("SECTOR_COUNT", "load_map_file", (436,)),
                ("SECTORS", "load_map_file", ((454, 8), (460, 20), 469, (482, 2))),
                ("WALLS", "load_map_file", (506, (512, 4))),
                ("SPATIAL_SOUND_ENABLED", "game_initialized_state_tables", (614,)),
                ("SPRITE_X", "load_map_file", (68, 669, 721)),
                ("SPRITE_Y", "load_map_file", ((82, 4), (655, 4), (738, 4))),
                ("SPRITE_Z", "load_map_file", ((102, 8),)),
                ("SPRITE_STATUS", "load_map_file", ((109, 12),)),
                ("SPRITE_TILE", "load_map_file", ((118, 16),)),
                ("SPRITE_SHADE", "load_map_file", ((127, 13),)),
                ("SPRITE_X_REPEAT", "load_map_file", ((135, 14),)),
                ("SPRITE_Y_REPEAT", "load_map_file", ((143, 15),)),
                ("SPRITE_ANGLE", "load_map_file", ((160, 18),)),
                ("SPRITE_X_VELOCITY", "load_map_file", ((168, 20),)),
                ("SPRITE_Y_VELOCITY", "load_map_file", ((178, 22),)),
                ("SPRITE_Z_VELOCITY", "load_map_file", ((188, 24),)),
                ("SPRITE_OWNER", "load_map_file", ((204, 26),)),
                ("SPRITE_TAGS", "load_map_file", ((211, 32),)),
            ), (
                ("RESTORE_REGISTERS", "return_player", "prologue_interface", (19,)),
                ("INSERT_SPRITE", "link_sprite", "sprite_lists", (36,)),
                ("PREPARE_DISPLAY", "setup_display", "setup_display", (237,)),
                ("SET_VIEWPORT", "set_view_window", "view_window", (342,)),
                ("DRAW_VIEW_BORDER", "draw_clipped_tile", "draw_clipped_tile", (391,)),
                ("RANDOM_NUMBER", "random_next", "random_next", (427,)),
                ("POINT_IN_SECTOR", "point_in_sector", "point_in_sector", (562,)),
                ("VECTOR_ANGLE", "vector_angle", "angle_and_sqrt", (685,)),
                ("PLAY_SPATIAL_SOUND", "play_sound", "early_video_interface", (778,)),
            ))),
    "prologue_input": FlatUnit(
        1159, "3d937d1a444bc3d02f1b01db49ed1db04a82e7ff9f3100d65a33222b35dfd632",
        (('lot7p_read_prologue_input_', 0),),
        ('maptypes.h', 'proplay.h', 'spacewar.h'), (173, 348, 522, 694, 869, 1045),
        prologue_fields(
            (
                ("KEY_STATE", "keyboard_axes", ((590, 57), (702, 26), (783, 26), (790, 27), (871, 27), (878, 51), (959, 51), (966, 52), (1047, 52), (1075, 1), (1103, 1), (1110, 25), (1123, 25))),
                ("BASE_FORWARD", "keyboard_axes", (15,)),
                ("BASE_STRAFE", "keyboard_axes", (26,)),
                ("BASE_TURN", "keyboard_axes", (37,)),
                ("FORWARD_INPUT", "prologue_player", (21, 159, 200, 442, 508)),
                ("STRAFE_INPUT", "prologue_player", (32, 467, 526)),
                ("TURN_INPUT", "prologue_player", (43, 112, 152, 417, 490)),
                ("INPUT_DEVICE", "engine_display_init", (49,)),
                ("DEVICE_SAMPLE", "prologue_input", (215, (226, 4), 234, 251, (267, 8), (278, 16), (303, 18), (319, 14), (360, 10), (401, 18), (426, 14), (451, 10), (476, 18), (497, 14), (515, 10))),
                ("PREVIOUS_SAMPLE", "prologue_input", (239, 246)),
                ("INPUT_FLAGS", "prologue_player", (537, 573, 627)),
                ("PREVIOUS_BUTTONS", "game_initialized_state_tables", (558, 616, 659)),
                ("PLAYER_CONTROL_STATE", "prologue_input", (644,)),
                ("GAME_CLOCK", "early_interface_controls", (671, 1083)),
                ("ANIMATION_CLOCK", "prologue_interface_controls", (677,)),
                ("TICK_STEP", "prologue_sector_tags", (696,)),
                ("PANEL_RESOURCE_INDEX", "game_initialized_state_tables", (712, 719, 729, 743, 765, 800, 807, 817, 831, 853, 1062)),
                ("PANEL_WALL", "prologue_interface_controls", (748, 836)),
                ("WALL_PIC", "load_map_file", ((758, 16), (846, 16), (934, 16), (1022, 16))),
                ("PANEL_RESOURCES", "game_initialized_state_tables", (772, 860, 948, 1036)),
                ("SELECTOR_RESOURCE_INDEX", "game_initialized_state_tables", (888, 895, 905, 919, 941, 976, 983, 993, 1007, 1029, 1053)),
                ("SELECTOR_WALL", "prologue_interface_controls", (924, 1012)),
                ("PACKED_RESOURCE_INDICES", "game_initialized_state_tables", (1069,)),
                ("SAVED_CLOCK", "prologue_interface", (1088,)),
                ("INTERFACE_STATE", "game_initialized_state_tables", (1095,)),
                ("VIEW_CYCLE", "draw_wall_group", (1130, 1136, 1149)),
            ), (
                ("READ_MOUSE", "read_mouse_motion", "sector_and_input", (105,)),
                ("READ_CONTROLLER", "call_real_mode_driver", "call_real_mode_driver", (220,)),
                ("COPY_BYTES", "copy_bytes", "copy_bytes", (261,)),
                ("ABS_VALUE", "absolute", "absolute_integer", (283, 310, 326, 335, 351, 365)),
                ("APPLY_PANEL_RESOURCE", "fx_operation_03", "fx_operation_03", (777, 865)),
                ("APPLY_SELECTOR_RESOURCE", "set_music_control", "set_music_control", (953, 1041)),
                ("INPUT_EPILOGUE", "return_input", "prologue_interface", (1117, 1143, 1155)),
            ))),
    "prologue_sequence": FlatUnit(
        125, "b069903cc1442575551780db410b07e44c1cb5c3b440aca3e8e17d01176776cf",
        (('lot7p_show_prologue_screens_', 0),),
        (), (),
        prologue_fields(
            (
                ("INPUT_STATE", "keyboard_axes", ((19, 1), (26, 57), (33, 28), (40, 156), (80, 1), (89, 57), (98, 28), (107, 156))),
            ), (
                ("SHOW_RESOURCE", "show_resource", "early_video_interface", (57,)),
                ("PLAY_SOUND", "play_sound", "early_video_interface", (74,)),
                ("FINISH_SEQUENCE", "setup_display", "setup_display", (117,)),
            ))),
    "prologue_tick": FlatUnit(
        269, "b638f12d2fc91495e36336cb5f7782dc5f35260353c77b9ca4b17322c8be3adf",
        (('lot7p_update_prologue_tick_', 0), ('lot7p_prologue_sound_volume_', 193)),
        ('proplay.h',), (80, 173),
        prologue_fields(
            (
                ("FIRST_PLAYER", "prologue_view", (4, 127)),
                ("PLAYER_X", "prologue_view", (19, 209)),
                ("OLD_PLAYER_X", "prologue_view", (26,)),
                ("PLAYER_Y", "prologue_view", (33, 221)),
                ("OLD_PLAYER_Y", "prologue_view", (40,)),
                ("PLAYER_Z", "prologue_view", (47,)),
                ("OLD_PLAYER_Z", "prologue_view", (54,)),
                ("VIEW_PITCH", "prologue_view", (61,)),
                ("OLD_VIEW_PITCH", "prologue_view", (68,)),
                ("PLAYER_ANGLE", "prologue_view", (76,)),
                ("OLD_PLAYER_ANGLE", "prologue_view", (84,)),
                ("MAP_ZOOM", "prologue_view", (91,)),
                ("OLD_MAP_ZOOM", "prologue_view", (98,)),
                ("NEXT_PLAYER", "prologue_view", (106, 150)),
                ("TICK_STEP", "prologue_sector_tags", (115, 159, 174, 185)),
                ("PREVIOUS_TICK_STEP", "early_interface_controls", (179,)),
                ("ANIMATION_CLOCK", "prologue_interface_controls", (121,)),
                ("LOCAL_PLAYER", "game_initialized_state_tables", (202,)),
            ), (
                ("UPDATE_PLAYER", "update_prologue_player", "prologue_player", (142,)),
                ("ADVANCE_ANIMATIONS", "animation_advance", "animation_advance", (164,)),
                ("UPDATE_SECTORS", "update_prologue_sectors", "prologue_sector_tags", (169,)),
            ))),
    "prologue_view": FlatUnit(
        789, "f9416381830a1e8dd4460201318c2af071bf62db472eb9c33ab64e578d70d80b",
        (('lot7p_draw_prologue_view_', 0),),
        ('maptypes.h', 'proplay.h'), (173, 344, 516, 688),
        prologue_fields(
            (
                ("FIRST_PLAYER", "prologue_tick", (35,)),
                ("PLAYER_X", "prologue_tick", (51,)),
                ("OLD_PLAYER_X", "prologue_tick", (58, 71)),
                ("PLAYER_Y", "prologue_tick", (81,)),
                ("OLD_PLAYER_Y", "prologue_tick", (88, 101)),
                ("PLAYER_Z", "prologue_tick", (112, 411, 419)),
                ("OLD_PLAYER_Z", "prologue_tick", (119, 132)),
                ("VIEW_PITCH", "prologue_tick", (143, 361, 373, 433)),
                ("OLD_VIEW_PITCH", "prologue_tick", (150, 163)),
                ("PLAYER_ANGLE", "prologue_tick", (177,)),
                ("OLD_PLAYER_ANGLE", "prologue_tick", (185,)),
                ("MAP_ZOOM", "prologue_tick", (225,)),
                ("OLD_MAP_ZOOM", "prologue_tick", (232, 245)),
                ("NEXT_PLAYER", "prologue_tick", (257,)),
                ("VIEW_MODE", "prologue_interface_controls", (279, 624)),
                ("PLAYER_SECTOR", "prologue_sector_tags", (293, 385)),
                ("LOCAL_PLAYER", "game_initialized_state_tables", (340,)),
                ("OVERLAY_GATE", "prologue_interface_controls", (348,)),
                ("FLOOR_Z", "load_map_file", ((394, 20),)),
                ("OVERLAY_STARTED", "game_initialized_state_tables", (446, 466)),
                ("GAME_CLOCK", "early_interface_controls", (454, 501)),
                ("OVERLAY_START", "prologue_view", (459, 507)),
                ("OVERLAY_ELAPSED", "prologue_intro", (474, 486, 512, 518, 527, 544, 570, 616)),
                ("INTERFACE_STATE", "game_initialized_state_tables", (657, 763)),
                ("INTERFACE_MODE", "game_initialized_state_tables", (700, 754)),
                ("TAG_81_COUNT", "game_initialized_state_tables", (720, 730)),
                ("TAG_82_COUNT", "game_initialized_state_tables", (744, 772)),
            ), (
                ("DRAW_ROOMS", "draw_rooms", "draw_rooms", (328,)),
                ("DRAW_MASKS", "draw_masks", "draw_masked_pass", (333,)),
                ("DRAW_SCALED_OVERLAY", "draw_scaled_overlay", "draw_projected_sprite", (562,)),
                ("DRAW_MAP_VIEW", "draw_automap", "draw_automap", (651,)),
                ("DRAW_INTERFACE_ONE", "draw_interface_one", "prologue_interface", (684,)),
                ("DRAW_INTERFACE_FOUR", "draw_interface_four", "prologue_interface", (691, 708)),
                ("DRAW_INTERFACE_MENU", "draw_interface_menu", "prologue_interface", (713,)),
                ("SHOW_PROLOGUE_SCREENS", "show_prologue_screens", "prologue_sequence", (735,)),
                ("PRESENT_FRAME", "present_frame", "present_frame", (777,)),
            ))),
}
PROLOGUE_OPERANDS = {u.bindings for u in PROLOGUE_UNITS.values()}
PROLOGUE_PUBLICS = {u.publics[0][0]: u for u in PROLOGUE_UNITS.values()}


def flat_unit_sources(unit):
    return tuple(b"C:\\" + name.encode("ascii") for name in reversed(unit.headers)) + (b"C:\\LEAF.C",)


def flat_unit_records(unit, code):
    return framed_external_records(unit.publics[0][0], code, unit.bindings, None, flat_unit_sources(unit),
                                   unit.cuts, attributes=0x29, exports=unit.publics[1:], bss_size=unit.bss_size)


def extract_flat_code(blob, unit):
    records = read_legacy_flat_records(blob, flat_unit_sources(unit))
    code = b"".join(body[5:] for tag, body in records if tag == 0xa1 and body[:1] == b"\1")
    if records != flat_unit_records(unit, code):
        raise ValueError("Wrong Watcom flat OMF record layout")
    return code


def flat_defines(defines, required):
    if not isinstance(defines, dict):
        values = {}
        for arg in defines:
            key, sep, number = arg[2:].partition("=")
            if not arg.startswith("-D") or not sep or key in values:
                raise ValueError("Invalid or duplicate Watcom unit definition")
            values[key] = int(number, 0)
        defines = values
    if defines.keys() != required or any(type(v) is not int for v in defines.values()):
        raise ValueError("Unexpected Watcom unit definitions")
    return defines


# One unoptimized module per routine. CHECK_STACK is a compiler-inserted
# near call with a dword argument on the stack. Packet copies use far
# addresses, but the driver and all the other callees are near.
SPACEWARE_DATA = {
    "SPACEWARE_SIGNATURE": "shared_data", "REAL_MEMORY_ERROR": "shared_data",
    "DRIVER_DATA_ERROR": "shared_data", "DRIVER_INIT_ERROR": "shared_data",
    "DRIVER_BUFFER_SEGMENT": "allocate_driver_buffer", "DRIVER_INTERRUPT": "engine_data",
}
SPACEWARE_CALLS = {"INT386": "dos_interrupt", "INT386X": "dos_interrupt_segments",
                   "PRINT_ERROR": "print_formatted"}


def spaceware_fields(*operands):
    fields = [Mixed32Binding("rel32", 6, "__CHK", "CHECK_STACK", "src/game/stack_probe.asm")]
    for name, *sites in operands:
        if name in SPACEWARE_DATA:
            owner, kind = SPACEWARE_DATA[name], "abs32"
            symbol = "_lot7p_" + name.lower()
        else:
            owner, kind = SPACEWARE_CALLS.get(name, name.lower()), "rel32"
            symbol = "lot7p_" + owner + "_"
        for site in sites:
            fields.append(Mixed32Binding(kind, site, symbol, name, f"src/game/{owner}.asm"))
    return tuple(sorted(fields, key=lambda f: f.offset))


SPACEWARE_UNITS = {
    "get_real_mode_vector": FlatUnit(
        107, "8a4a7f879cf54d070d78dba4219208f54a9dfe42493e9f831026ae98dc9ba57d",
        (('lot7p_get_real_mode_vector_', 0),), ('spacewar.h', 'dosregs.h'), (),
        spaceware_fields(
            ("INT386", 51))),
    "detect_spaceware": FlatUnit(
        179, "fc4e3dc34a9ca99d28820ea2ace3164b8f93fada2509251486c19a6285f65557",
        (('lot7p_detect_spaceware_', 0),), ('spacewar.h',), (172,),
        spaceware_fields(
            ("SPACEWARE_SIGNATURE", 30), ("GET_REAL_MODE_VECTOR", 38))),
    "allocate_driver_buffer": FlatUnit(
        117, "e52caa0dba927739621af3cf46c03192bbf51de855fdb746fc63f39d7d0a0314",
        (('lot7p_allocate_driver_buffer_', 0),), ('spacewar.h', 'dosregs.h'), (),
        spaceware_fields(
            ("INT386", 56), ("DRIVER_BUFFER_SEGMENT", 65), ("REAL_MEMORY_ERROR", 76), ("PRINT_ERROR", 82))),
    "copy_to_driver": FlatUnit(
        91, "eba0b01e418f0f1efae818252889d21e19ced11416faced7a4d34de0bab91dfe",
        (('lot7p_copy_to_driver_', 0),), ('spacewar.h',), (),
        spaceware_fields(
            ("DRIVER_BUFFER_SEGMENT", 33))),
    "copy_from_driver": FlatUnit(
        91, "231dd8de87e04ab716e0721dc1b04013d371fdf04754df6afa74c46069937004",
        (('lot7p_copy_from_driver_', 0),), ('spacewar.h',), (),
        spaceware_fields(
            ("DRIVER_BUFFER_SEGMENT", 33))),
    "mark_driver_buffer": FlatUnit(
        76, "0dd66fd5d6ddcc7a89b1cf45305131f8c68a958aebd59c6649d14f9e5780c9e6",
        (('lot7p_mark_driver_buffer_', 0),), ('spacewar.h',), (),
        spaceware_fields(
            ("DRIVER_BUFFER_SEGMENT", 28))),
    "call_real_mode_driver": FlatUnit(
        222, "77768a73d01434b1f63bd9b27b5f399c405053d5f6085b6fcfab756a3e8f8562",
        (('lot7p_call_real_mode_driver_', 0),), ('spacewar.h', 'dosregs.h'), (175,),
        spaceware_fields(
            ("FILL_BYTES", 40, 55, 70), ("MARK_DRIVER_BUFFER", 75), ("DRIVER_BUFFER_SEGMENT", 81),
            ("DRIVER_INTERRUPT", 116), ("INT386X", 171), ("COPY_FROM_DRIVER", 201))),
    "query_driver_fields": FlatUnit(
        245, "08238333750a781d507064fd2409596235936adc3856f10b744726f5241e699e",
        (('lot7p_query_driver_fields_', 0),), ('spacewar.h', 'dosregs.h'), (172,),
        spaceware_fields(
            ("FILL_BYTES", 44, 59, 74), ("DRIVER_INTERRUPT", 92), ("INT386X", 147))),
    "initialize_spaceware": FlatUnit(
        194, "c8b6d8b0607234650967d14edce2f583c8afe987c7b28d93127e5818903286f6",
        (('lot7p_initialize_spaceware_', 0),), ('spacewar.h',), (148,),
        spaceware_fields(
            ("DETECT_SPACEWARE", 67), ("DRIVER_INTERRUPT", 79), ("ALLOCATE_DRIVER_BUFFER", 99),
            ("DRIVER_DATA_ERROR", 108), ("PRINT_ERROR", 114, 150), ("CALL_REAL_MODE_DRIVER", 135),
            ("DRIVER_INIT_ERROR", 144))),
    "driver_function_20": FlatUnit(
        43, "b87f22d4aa27bb4e982e1e39b76bf2ce153611f343d72964048f5a8914ad2308",
        (('lot7p_start_input_', 0),), ('spacewar.h',), (),
        spaceware_fields(("CALL_REAL_MODE_DRIVER", 32)), bss_size=None),
    "driver_function_1f": FlatUnit(
        43, "66cce755321a8b0510b3698eac3d012e89ffdda7d3f439d013ff1d3dee9a0c79",
        (('lot7p_shutdown_input_', 0),), ('spacewar.h',), (),
        spaceware_fields(("CALL_REAL_MODE_DRIVER", 32)), bss_size=None),
}
SPACEWARE_PUBLICS = {u.publics[0][0]: stem for stem, u in SPACEWARE_UNITS.items()}
SPACEWARE_OPERANDS = {u.bindings for u in SPACEWARE_UNITS.values()}


# The mouse driver uses one DPMI image followed immediately by the
# allocation words, plus separate protected-mode registers. NASM names
# the dword ending with the selector and the far packet halves separately.
MOUSE_MEMBERS = {
    "MOUSE_REAL_MODE_REGISTERS": 0, "MOUSE_REAL_MODE_EAX": 28, "MOUSE_REAL_MODE_EBX": 16,
    "MOUSE_REAL_MODE_ECX": 24, "MOUSE_REAL_MODE_EDX": 20, "MOUSE_REAL_MODE_DS": 34,  # ES
    "MOUSE_SELECTOR_WINDOW": 48, "MOUSE_ALLOCATION_SELECTOR": 50, "MOUSE_ALLOCATION_SEGMENT": 52,
}
MOUSE_REGISTERS = {
    "INTERRUPT_EAX": 0, "INTERRUPT_EBX": 4, "INTERRUPT_ECX": 8,
    "INTERRUPT_EDX": 12, "INTERRUPT_EDI": 20, "INTERRUPT_CARRY": 24,
}
MOUSE_DATA = {
    **{k: ("mouse_scratch", "initialize_mouse_extension", n) for k, n in MOUSE_MEMBERS.items()},
    **{k: ("mouse_interrupt", "simulate_mouse_interrupt", n) for k, n in MOUSE_REGISTERS.items()},
    "MOUSE_CALLBACK": ("mouse_callback", "set_mouse_callback", 0),
    "SEGMENT_REGISTERS": ("mouse_segments", "simulate_mouse_interrupt", 0),
    "MOUSE_READY": ("mouse_ready", "initialize_mouse_extension", 0),
    "MOUSE_PACKET_OFFSET": ("mouse_packet", "initialize_mouse_extension", 0),
    "MOUSE_PACKET_SELECTOR": ("mouse_packet", "initialize_mouse_extension", 4),
    "MOUSE_EXTENSION_BYTE": ("mouse_extension_byte", "engine_data", 0),
}
MOUSE_CALLS = {"INT386": "dos_interrupt", "INT386X": "dos_interrupt_segments",
               "READ_SEGMENT_REGISTERS": "save_segment_registers"}


def mouse_fields(*operands):
    fields = []
    for name, *sites in operands:
        addend = 0
        if name in MOUSE_DATA:
            field, owner, addend = MOUSE_DATA[name]
            symbol, kind = "_lot7p_" + field, "abs32"
        elif name == "LOAD_DATA_SELECTOR":
            symbol, owner, kind = "__GETDS", "runtime_entry", "rel32"
        else:
            owner = MOUSE_CALLS.get(name, name.lower())
            kind = "abs32" if name == "MOUSE_CALLBACK_ENTRY" else "rel32"
            symbol = "lot7p_" + owner + "_"
        for site in sites:
            fields.append(Mixed32Binding(kind, site, symbol, name, f"src/game/{owner}.asm", addend))
    return tuple(sorted(fields, key=lambda f: f.offset))


MOUSE_UNITS = {
    "initialize_mouse_extension": FlatUnit(
        347, "2d0f0bebee393961773aa33f221994ca022ed31faf0f68ce1b8a92212bccf00b",
        (('lot7p_initialize_mouse_extension_', 0),), ("mouse.h", "dosregs.h"), (169, 341),
        mouse_fields(
            ("MOUSE_READY", 23, 259, 269, 328), ("MOUSE_EXTENSION_BYTE", 44, 253),
            ("GET_INTERRUPT_VECTOR", 58), ("INTERRUPT_EAX", 89, 98, 103, 119), ("INT386", 113),
            ("MOUSE_ALLOCATION_SELECTOR", 139), ("MOUSE_ALLOCATION_SEGMENT", 144),
            ("ALLOCATE_MOUSE_PACKET", 154), ("MOUSE_PACKET_SELECTOR", 165, 187, 288, 311),
            ("MOUSE_PACKET_OFFSET", 171, 177, 278, 319), ("QUERY_MOUSE_EXTENSION", 220),
            ("MOUSE_SELECTOR_WINDOW", 296), ("FREE_MOUSE_PACKET", 304))),
    "shutdown_mouse_extension": FlatUnit(
        100, "5c04aeb48013324e97cebc159ed943d9bf6fd5e7e714fe6c6d6048ff50b76a3c",
        (('lot7p_shutdown_mouse_extension_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("MOUSE_READY", 16, 85), ("SET_MOUSE_CALLBACK", 28), ("MOUSE_PACKET_OFFSET", 34, 75),
            ("MOUSE_PACKET_SELECTOR", 44, 67), ("MOUSE_SELECTOR_WINDOW", 52), ("FREE_MOUSE_PACKET", 60))),
    "get_mouse_extension_byte": FlatUnit(
        34, "441a13fe63bf774d59fefba61bd1aecb58e7a328afe62bf281825cfa71778473",
        (('lot7p_get_mouse_extension_byte_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("MOUSE_EXTENSION_BYTE", 15))),
    "query_mouse_extension": FlatUnit(
        136, "5a9c237150b7629c5b192f7d666a3d0fc3d33517b64d7994acb6203ce952c495",
        (('lot7p_query_mouse_extension_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("MOUSE_REAL_MODE_REGISTERS", 28, 70), ("FILL_BYTES", 33), ("MOUSE_REAL_MODE_EAX", 39, 96),
            ("MOUSE_ALLOCATION_SEGMENT", 49), ("MOUSE_REAL_MODE_DS", 55), ("MOUSE_REAL_MODE_EDX", 61),
            ("SIMULATE_MOUSE_INTERRUPT", 75), ("MOUSE_PACKET_OFFSET", 81))),
    "mouse_callback_entry": FlatUnit(
        118, "78d60a71accfbbb48dd41a72932fa18860dc40c0a55af95334eadf6154752166",
        (('lot7p_mouse_callback_entry_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("LOAD_DATA_SELECTOR", 2), ("MOUSE_CALLBACK", 33, 108))),
    "set_mouse_callback": FlatUnit(
        123, "0a8102aa5529fbf64e5d3fbb652cdc59ffbf7366b7aa87a824c081a80ee03e50",
        (('lot7p_set_mouse_callback_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("MOUSE_CALLBACK_ENTRY", 25), ("MOUSE_CALLBACK", 33), ("SEGMENT_REGISTERS", 38, 86, 91),
            ("READ_SEGMENT_REGISTERS", 43), ("INTERRUPT_EAX", 49, 96, 101), ("INTERRUPT_ECX", 61),
            ("INTERRUPT_EDX", 69), ("INT386X", 111))),
    "read_mouse_packet": FlatUnit(
        103, "e9f6af43b3284cb9c56285cebdcf8042acb37f8e41594fe3a5514a78a153a469",
        (('lot7p_read_mouse_packet_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("MOUSE_REAL_MODE_REGISTERS", 28, 70), ("FILL_BYTES", 33), ("MOUSE_REAL_MODE_EAX", 39),
            ("MOUSE_ALLOCATION_SEGMENT", 49), ("MOUSE_REAL_MODE_DS", 55), ("MOUSE_REAL_MODE_EDX", 61),
            ("SIMULATE_MOUSE_INTERRUPT", 75), ("MOUSE_PACKET_OFFSET", 81))),
    "set_mouse_extension_fields": FlatUnit(
        132, "6a56508e828c88f6e47d7fc205a44c65244f68f98dfe589981f1349c06ee374f",
        (('lot7p_set_mouse_extension_fields_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("MOUSE_REAL_MODE_REGISTERS", 29, 116), ("FILL_BYTES", 34), ("MOUSE_REAL_MODE_EAX", 40),
            ("MOUSE_REAL_MODE_EBX", 90), ("MOUSE_REAL_MODE_ECX", 111), ("SIMULATE_MOUSE_INTERRUPT", 121))),
    "mouse_extension_function_c2": FlatUnit(
        71, "7d9494ba7c035446de0f9596394fe3e89cc7fd4d9d94d69207ba42c940bf3929",
        (('lot7p_mouse_extension_function_c2_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("MOUSE_REAL_MODE_REGISTERS", 22, 42), ("FILL_BYTES", 27), ("MOUSE_REAL_MODE_EAX", 33, 52),
            ("SIMULATE_MOUSE_INTERRUPT", 47))),
    "simulate_mouse_interrupt": FlatUnit(
        122, "69b398034b485b79610b30a3efe93277a8cfc1f797499e3d31fb9a5fc6d3a7a6",
        (('lot7p_simulate_mouse_interrupt_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("SEGMENT_REGISTERS", 25, 84, 89), ("FILL_BYTES", 30), ("INTERRUPT_EAX", 36, 94, 99),
            ("INTERRUPT_EBX", 46), ("INTERRUPT_ECX", 56), ("INTERRUPT_EDI", 68), ("INT386X", 109))),
    "free_mouse_packet": FlatUnit(
        65, "9fb53e74d5696a7e610aed423409e11fc28f650674922eef1ccff82313272802",
        (('lot7p_free_mouse_packet_', 0),), ("mouse.h", "dosregs.h"), (),
        mouse_fields(
            ("INTERRUPT_EAX", 19, 37, 42), ("INTERRUPT_EDX", 32), ("INT386", 52))),
    "allocate_mouse_packet": FlatUnit(
        189, "53a7cbb0772389ee96776a3614685b42b1252895c46ab1c277de1155785fa2b5",
        (('lot7p_allocate_mouse_packet_', 0),), ("mouse.h", "dosregs.h"), (173,),
        mouse_fields(
            ("SEGMENT_REGISTERS", 63), ("READ_SEGMENT_REGISTERS", 68), ("INTERRUPT_EAX", 74, 91, 96, 122),
            ("INTERRUPT_EBX", 86), ("INT386", 106), ("INTERRUPT_CARRY", 112), ("INTERRUPT_EDX", 135))),
}
MOUSE_PUBLICS = {u.publics[0][0]: stem for stem, u in MOUSE_UNITS.items()}
MOUSE_OPERANDS = {u.bindings for u in MOUSE_UNITS.values()}


@dataclass(frozen=True)
class ControllerFragment(Mixed32Fragment):
    # Some routines have identical operand lists. Select by public too.
    stem: str

    def check_code(self):
        unit = self.units.get(self.stem)
        if not unit or self.bindings != unit.bindings:
            raise ValueError("Not a complete controller unit")
        code = self.data
        ret = 0xcb if self.stem == "mouse_callback_entry" else 0xc3
        if (len(code) != unit.size or sha256(code).hexdigest() != unit.digest or code[-1] != ret
                or (self.bindings[0].symbol == "__CHK" and code[0] != 0x68)):
            raise ValueError("Unexpected controller instructions")
        for f in self.bindings:
            if (code[f.offset:f.offset+4] != f.symbol_addend.to_bytes(4, "little")
                    or (f.kind == "rel32" and code[f.offset-1] != 0xe8)):
                raise ValueError("Unexpected controller operand")

    def bind(self, defines):
        self.check_code()
        values = flat_defines(defines, {"CODE_BASE", *(f.define for f in self.bindings)})
        if not 0 <= values["CODE_BASE"] <= (1 << 32) - len(self):
            raise ValueError("Invalid controller code base")
        bases = {}
        for f in self.bindings:
            if f.kind == "abs32":
                base = values[f.define] - f.symbol_addend
                if base < 0 or bases.setdefault(f.symbol, base) != base:
                    raise ValueError("Inconsistent controller field addresses")
        return super().bind(values)

    @classmethod
    def extract(cls, blob, symbol, bindings):
        stem = cls.publics.get(symbol)
        if not stem or bindings != cls.units[stem].bindings:
            raise ValueError("Wrong controller public or bindings")
        fragment = cls(extract_flat_code(blob, cls.units[stem]), bindings, stem)
        fragment.check_code()
        return fragment


class SpaceWareFragment(ControllerFragment):
    units, publics = SPACEWARE_UNITS, SPACEWARE_PUBLICS


class MouseFragment(ControllerFragment):
    units, publics = MOUSE_UNITS, MOUSE_PUBLICS


extract_spaceware = SpaceWareFragment.extract
extract_mouse = MouseFragment.extract


def check_prologue_code(unit, code):
    if len(code) != unit.size or sha256(code).hexdigest() != unit.digest:
        raise ValueError("Unexpected prologue instructions")
    for field in unit.bindings:
        p = field.offset
        if (code[p:p+4] != field.symbol_addend.to_bytes(4, "little")
                or field.define in PROLOGUE_MEMBERS and field.symbol_addend != PROLOGUE_MEMBERS[field.define]
                or field.kind == "rel32" and not code[:p].endswith(prologue_opcode(field))):
            raise ValueError("Unexpected prologue operand")


class PrologueFragment(Mixed32Fragment):
    def bind(self, defines):
        unit = next((u for u in PROLOGUE_UNITS.values() if u.bindings == self.bindings), None)
        if not unit:
            raise ValueError("Not a complete prologue unit")
        check_prologue_code(unit, self.data)
        defines = flat_defines(defines, {f.define for f in self.bindings})
        if "SPRITE_X" in defines and any(defines[k] != defines["SPRITE_X"] + offset
                                         for k, offset in PROLOGUE_MEMBERS.items() if k.startswith("SPRITE_")):
            raise ValueError("Inconsistent prologue sprite fields")
        code = bytearray(self.data)
        for f in self.bindings:
            value = defines[f.define]
            relative = f.kind == "rel32"
            if relative:
                value -= f.offset + 4
                if not -(1 << 31) <= value < (1 << 31):
                    raise ValueError("Prologue call out of reach")
            else:
                base = value - PROLOGUE_MEMBERS.get(f.define, 0)
                value = base + f.symbol_addend
                if not 0 <= base <= value < 1 << 32:
                    raise ValueError("Invalid prologue data address")
            code[f.offset:f.offset+4] = value.to_bytes(4, "little", signed=relative)
        return bytes(code)


def extract_prologue(blob, symbol, bindings):
    unit = PROLOGUE_PUBLICS.get(symbol)
    if not unit or bindings != unit.bindings:
        raise ValueError("Wrong prologue public or bindings")
    code = extract_flat_code(blob, unit)
    check_prologue_code(unit, code)
    return PrologueFragment(code, bindings)


def engine_sources(stem):
    headers = reversed(ENGINE_HEADERS.get(stem, ()))
    return tuple(b"C:\\" + h.encode("ascii") for h in headers) + (b"C:\\LEAF.C",)


def engine_record_shape(symbol):
    if symbol not in ENGINE_PUBLICS:
        raise ValueError("Unexpected Build engine public")
    stem = ENGINE_PUBLICS[symbol]
    code, bindings = ENGINE_MODULES[stem]
    # Default 486 scheduling emits byte-aligned CODE.
    exports = tuple(ENGINE_EXPORTS[stem].items())
    records = framed_external_records(symbol, code, bindings, None, engine_sources(stem),
                                      ENGINE_RECORD_CUTS.get(stem, ()), attributes=0x29, exports=exports[1:],
                                      bss_size=None if stem in ("setup_copy_display", "keyboard_axes") else 0)
    if stem == "sprite_lists":
        # 9.5b emits its first eight PUBDEFs before the last LEDATA / FIXUPP.
        pos = next(i for i, (tag, _) in enumerate(records) if tag == 0x91)
        last, offset = exports[-1]
        public = named_record(last) + offset.to_bytes(4, "little") + b"\0"
        records.insert(pos-2, (0x91, records[pos][1][:-len(public)]))
        records[pos+1] = (0x91, b"\2\1" + public)
    return records


def extract_engine_module(blob, symbol, declarations):
    if symbol in ENGINE_FLAT_PUBLICS:
        stem = ENGINE_FLAT_PUBLICS[symbol]
        unit = ENGINE_FLAT_UNITS[stem]
        fragment = EngineFragment(extract_flat_code(blob, unit), declarations)
        if not matches_engine(stem, fragment):
            raise ValueError("Wrong engine CODE or external declarations")
        return fragment
    if symbol not in ENGINE_PUBLICS:
        raise ValueError("Unqualified engine public")
    code, bindings = ENGINE_MODULES[ENGINE_PUBLICS[symbol]]
    if declarations != bindings:
        raise ValueError("Engine symbols, operand sites or owners changed")
    check_legacy_flat_records(blob, engine_record_shape(symbol),
                              timestamp_sources=engine_sources(ENGINE_PUBLICS[symbol]))
    return engine_type(ENGINE_PUBLICS[symbol])(code, bindings)


def voice_memory_record_shape(symbol):
    code, bindings, tail = VOICE_MEMORY_MODULES[symbol]
    cuts = {VOICE_PORT_READ: (106,), VOICE_PORT_WRITE: (117,)}.get(symbol, ())
    return framed_external_records(symbol, code, bindings, tail, voice_sources(symbol), cuts)


def extract_voice_memory(blob, symbol, bindings):
    if symbol not in VOICE_MEMORY_MODULES or bindings != VOICE_MEMORY_MODULES[symbol][1]:
        raise ValueError("Wrong voice public, operand or target")
    check_legacy_flat_records(blob, voice_memory_record_shape(symbol), timestamp_sources=voice_sources(symbol))
    fragment = Abs32Fragment if symbol == VOICE_IDLE_PUBLIC else Rel32Fragment
    if symbol in VOICE_MIXED_MODULES:
        fragment = Mixed32Fragment
    return fragment(VOICE_MEMORY_MODULES[symbol][0], bindings)


def extract_relocatable_leaf(blob, symbol, declarations):
    bindings = rel32_bindings(declarations)
    if symbol in SUPPORT_PUBLICS or bindings in SUPPORT_OPERANDS:
        return extract_support(blob, symbol, bindings)
    if symbol in {f"lot7p_{stem}_" for stem in FLI_UNITS}:
        return extract_fli(blob, symbol, bindings)
    if symbol in DOS_PUBLICS or bindings in DOS_OPERANDS:
        return extract_dos_service(blob, symbol, bindings)
    if symbol == GF1_DETECT or bindings == GF1_MODULES[GF1_DETECT][1]:
        return extract_gf1(blob, symbol, bindings)
    if symbol in (VOICE_READ_PUBLIC, VOICE_WRITE_PUBLIC) or bindings in (voice_block_calls(True), voice_block_calls(False)):
        return extract_voice_memory(blob, symbol, bindings)
    if symbol==VECTOR_GET_PUBLIC or bindings==(VECTOR_GET_BINDING,):
        if symbol!=VECTOR_GET_PUBLIC or bindings!=(VECTOR_GET_BINDING,):raise ValueError("Wrong canonical vector-get binding")
        check_legacy_flat_records(blob,vector_get_record_shape())
        return Rel32Fragment(VECTOR_GET_TEMPLATE,bindings)
    for role,entry in STACK_POINTER_HELPERS.items():
        if symbol==entry["public"] or bindings==entry["bindings"]:
            if symbol!=entry["public"] or bindings!=entry["bindings"]:
                raise ValueError("Wrong canonical stack-checked pointer bindings")
            check_legacy_flat_records(blob,stack_pointer_record_shape(role))
            return Rel32Fragment(entry["template"],bindings)
    for role,entry in NATIVE_FPU_WRAPPERS.items():
        if symbol==entry["public"] or bindings==(entry["binding"],):
            if symbol!=entry["public"] or bindings!=(entry["binding"],):
                raise ValueError("Wrong canonical native-FPU wrapper bindings")
            check_legacy_flat_records(blob,native_fpu_wrapper_record_shape(role))
            return Rel32Fragment(entry["template"],bindings)
    if symbol==SCAN_FLOAT_PUBLIC or bindings==(SCAN_FLOAT_BINDING,):
        if symbol!=SCAN_FLOAT_PUBLIC or bindings!=(SCAN_FLOAT_BINDING,):
            raise ValueError("Wrong canonical floating-input parser call")
        check_legacy_flat_records(blob,scan_float_record_shape())
        return Rel32Fragment(SCAN_FLOAT_TEMPLATE,bindings)
    if symbol==ERRNO_INVALID_PUBLIC:
        if bindings!=(ERRNO_INVALID_BINDING,):raise ValueError('Wrong errno failure call')
        check_legacy_flat_records(blob,errno_invalid_record_shape())
        return Rel32Fragment(ERRNO_INVALID_TEMPLATE,bindings)
    if symbol==PATCH_SEEK_PUBLIC:
        if bindings!=(PATCH_SEEK_BINDING,):
            raise ValueError('Patch seek requires its canonical DOS seek binding')
        check_legacy_flat_records(blob,patch_seek_record_shape())
        return Rel32Fragment(PATCH_SEEK_TEMPLATE,bindings)
    if symbol==INTEGER_WRAPPER_PUBLIC:
        if bindings!=(INTEGER_WRAPPER_BINDING,):
            raise ValueError('Integer wrappers require their canonical shared parser call')
        check_legacy_flat_records(blob,integer_wrapper_record_shape())
        return Rel32Fragment(INTEGER_WRAPPER_TEMPLATE,bindings)
    if len(bindings)==1 and bindings[0].offset==25:
        if symbol!=RADIX_DIGIT_PUBLIC or bindings!=(RADIX_DIGIT_BINDING,):
            raise ValueError('Radix digit leaf requires its canonical lowercase call')
        check_legacy_flat_records(blob,radix_digit_record_shape())
        return Rel32Fragment(RADIX_DIGIT_TEMPLATE,bindings)
    if len(bindings) != 1 or bindings[0].offset not in (1, 2, 4, 8, 13, 15, 17, 19, 24, 34):
        raise ValueError("Only one observed relative operand is qualified")
    data = _read_leaf(blob, symbol, bindings, target_relative=bindings[0].offset in (8, 13, 15, 17, 19, 24, 34))
    shapes = {17: bytes.fromhex("5156575589e55253bb100000008b7dfce800000000068cd88ec029c94931c0f2aef7d149078b7dfc8b5dfc8b55fc8b45f889ce4801ca01c3eb084a4e8a0a48880b4b39fa75f48b55fc01c285c07c0748c602304aebf58b45fc0345f8c6000089ec5d5f5e59c3"),
              13: bytes.fromhex("5289c2803a00740e31c08a02e800000000880242ebed5ac3"),
              34: bytes.fromhex("51565589e583ec045089d68b530c83e23080630ccf8955fc89c24e85f67e1689d8e80000000089c183f8ff7408880a4280f90a75e583f9ff75143b55f87406f6430c207409c745f800000000eb03c602008b55fc8b45f809530c89ec5d5e59c3"),
              1: b"\xe9"+bytes(4),
              15: bytes.fromhex("83f8307c0983f8397f0483e830c3e80000000083f8617c0983f8667f0483e857c3b810000000c3"),
              2: bytes.fromhex("52e80000000085c0741869106d4ec64181c239300000891089d0c1e81025ff7f00005ac3"),
              4: bytes.fromhex("5289c2e80000000085c0740289105ac3"),
              8: bytes.fromhex("5389c389d08b13e800000000ff43105bc3"),
              24: bytes.fromhex("53525589e583ec048b45108d5d18895dfc8b55148d5dfce80000000089ec5d5a5bc3"),
              19: bytes.fromhex("5189d183fb0a750a85c07d06f7d8c6022d42e80000000089c859c3")}
    if data != shapes[bindings[0].offset]:
        raise ValueError("Only observed zero-addend relative instruction templates are qualified")
    return Rel32Fragment(data, bindings)



HEAP_TAIL_PUBLIC='lot7p_heap_tail_size_'
HEAP_TAIL_TEMPLATE=bytes.fromhex('52833d00000000007418a1000000008b1001c283c2083b150000000075048b00eb0231c05ac3')
HEAP_TAIL_BINDINGS=(
    Abs32Binding(**{'offset': 3, 'symbol': '_lot7p_heap_block_head', 'define': 'HEAP_BLOCK_HEAD', 'target_source': 'src/game/engine_data.asm'}),
    Abs32Binding(**{'offset': 11, 'symbol': '_lot7p_heap_last_free_block', 'define': 'HEAP_LAST_REGION', 'target_source': 'src/game/runtime_initialized_state.asm'}),
    Abs32Binding(**{'offset': 24, 'symbol': '_lot7p_program_break', 'define': 'PROGRAM_BREAK', 'target_source': 'src/game/sound_driver_data.asm'}),
)

def heap_tail_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('2926000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,bytes.fromhex('165f6c6f7437705f686561705f626c6f636b5f68656164001b5f6c6f7437705f686561705f6c6173745f667265655f626c6f636b00145f6c6f7437705f70726f6772616d5f627265616b00')),
        (0xa1,bytes.fromhex('80010000000052833d00000000007418a1000000008b1001c283c2083b150000000075048b00eb0231c05ac3')),
        (0x9d,bytes.fromhex('e4035601e40b5602e4185603')),
        (0x91,bytes.fromhex('0001156c6f7437705f686561705f7461696c5f73697a655f0000000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]



SCAN_FLOAT_PUBLIC='lot7p_scan_floating_argument_'
SCAN_FLOAT_TEMPLATE=bytes.fromhex('5389d331d2e800000000dd1b5bc3')
SCAN_FLOAT_BINDING=Rel32Binding(**{'offset': 6, 'symbol': 'lot7p_parse_floating_text_', 'define': 'FUNCTION_3B1B2', 'target_source': 'src/game/parse_floating_text.asm'})

def scan_float_record_shape():
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('690e000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('1a6c6f7437705f70617273655f666c6f6174696e675f746578745f00')),
        (0xa1,bytes.fromhex('01000000005389d331d2e800000000dd1b5bc3')),
        (0x9d,bytes.fromhex('a406160201')),
        (0x91,bytes.fromhex('02011d6c6f7437705f7363616e5f666c6f6174696e675f617267756d656e745f0000000000')),
        (0x8c,bytes.fromhex('095f666c74757365645f00135f5f696e69745f3338375f656d756c61746f7200065f5f3830383700')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]



REOPEN_STREAM_PUBLIC='lot7p_reopen_stream_'
REOPEN_STREAM_TEMPLATE=bytes.fromhex('515689c689d9a10000000085c0750fe800000000c7000400000031c0eb263b480474048b00ebe4f6410c03740789c8e80000000089f031db81610c00400000e8000000005e59c3')
REOPEN_STREAM_BINDINGS=(
    Mixed32Binding(**{'kind': 'abs32', 'offset': 7, 'symbol': '_lot7p_stream_list', 'define': 'STREAM_LIST', 'target_source': 'src/game/runtime_initialized_state.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 16, 'symbol': 'lot7p_errno_address_', 'define': 'ERRNO_ADDRESS', 'target_source': 'src/game/errno_address.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 48, 'symbol': 'lot7p_close_stream_internal_', 'define': 'CLOSE_STREAM_INTERNAL', 'target_source': 'src/game/close_stream_internal.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 64, 'symbol': 'lot7p_open_stream_handle_', 'define': 'OPEN_STREAM_HANDLE', 'target_source': 'src/game/open_stream_handle.asm'}),
)

def reopen_stream_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('2947000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,bytes.fromhex('125f6c6f7437705f73747265616d5f6c69737400146c6f7437705f6572726e6f5f616464726573735f001c6c6f7437705f636c6f73655f73747265616d5f696e7465726e616c5f00196c6f7437705f6f70656e5f73747265616d5f68616e646c655f00')),
        (0xa1,bytes.fromhex('800100000000515689c689d9a10000000085c0750fe800000000c7000400000031c0eb263b480474048b00ebe4f6410c03740789c8e80000000089f031db81610c00400000e8000000005e59c3')),
        (0x9d,bytes.fromhex('e4075601a4105602a4305603a4405604')),
        (0x91,bytes.fromhex('0001146c6f7437705f72656f70656e5f73747265616d5f0000000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]



STANDARD_INIT_PUBLIC='lot7p_initialize_standard_streams_'
STANDARD_INIT_TEMPLATE=bytes.fromhex('5352ba00000000eb1db808000000e8000000008950048b1d00000000891883c21aa300000000837a0c0075dd802500000000f8800d00000000045a5bc3')
STANDARD_INIT_BINDINGS=(
    Mixed32Binding(**{'kind': 'abs32', 'offset': 3, 'symbol': '_lot7p_standard_streams', 'define': 'STANDARD_STREAMS', 'target_source': 'src/game/runtime_initialized_state.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 15, 'symbol': 'lot7p_allocate_memory_', 'define': 'FUNCTION_23658', 'target_source': 'src/game/allocate_memory.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 24, 'symbol': '_lot7p_stream_list', 'define': 'STREAM_LIST', 'target_source': 'src/game/runtime_initialized_state.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 34, 'symbol': '_lot7p_stream_list', 'define': 'STREAM_LIST', 'target_source': 'src/game/runtime_initialized_state.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 46, 'symbol': '_lot7p_stderr_buffer_flags', 'define': 'STANDARD_STREAM_BUFFER_FLAGS', 'target_source': 'src/game/runtime_initialized_state.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 53, 'symbol': '_lot7p_stderr_buffer_flags', 'define': 'STANDARD_STREAM_BUFFER_FLAGS', 'target_source': 'src/game/runtime_initialized_state.asm'}),
)

def standard_init_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('293d000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,bytes.fromhex('175f6c6f7437705f7374616e646172645f73747265616d7300166c6f7437705f616c6c6f636174655f6d656d6f72795f00125f6c6f7437705f73747265616d5f6c697374001a5f6c6f7437705f7374646572725f6275666665725f666c61677300')),
        (0xa1,bytes.fromhex('8001000000005352ba00000000eb1db808000000e8000000008950048b1d00000000891883c21aa300000000837a0c0075dd802500000000f8800d00000000045a5bc3')),
        (0x9d,bytes.fromhex('e4035601a40f5602e4185603e4225603e42e5604e4355604')),
        (0x91,bytes.fromhex('0001226c6f7437705f696e697469616c697a655f7374616e646172645f73747265616d735f0000000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]



CLOSE_STREAMS_BODY_PUBLIC='lot7p_close_runtime_streams_from_'
CLOSE_STREAMS_BODY_TEMPLATE=bytes.fromhex('5351526bc01ab90000000031d201c1a100000000eb1d8b188b4004f6400d40750439c8720cf6400c037406e8000000004289d885c075df89d05a595bc3')
CLOSE_STREAMS_BODY_BINDINGS=(
    Mixed32Binding(**{'kind': 'abs32', 'offset': 7, 'symbol': '_lot7p_standard_streams', 'define': 'STANDARD_STREAMS', 'target_source': 'src/game/runtime_initialized_state.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 16, 'symbol': '_lot7p_stream_list', 'define': 'STREAM_LIST', 'target_source': 'src/game/runtime_initialized_state.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 44, 'symbol': 'lot7p_close_stream_', 'define': 'FUNCTION_25284', 'target_source': 'src/game/close_stream.asm'}),
)

def close_streams_body_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('293d000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,bytes.fromhex('175f6c6f7437705f7374616e646172645f73747265616d7300125f6c6f7437705f73747265616d5f6c69737400136c6f7437705f636c6f73655f73747265616d5f00')),
        (0xa1,bytes.fromhex('8001000000005351526bc01ab90000000031d201c1a100000000eb1d8b188b4004f6400d40750439c8720cf6400c037406e8000000004289d885c075df89d05a595bc3')),
        (0x9d,bytes.fromhex('e4075601e4105602a42c5603')),
        (0x91,bytes.fromhex('0001216c6f7437705f636c6f73655f72756e74696d655f73747265616d735f66726f6d5f0000000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]


UNSIGNED_TEXT_TEMPLATE = bytes.fromhex(
    "5156575589e583ec2889c18955fc89dfc645d800bb0100000089d689c831d2f7f7"
    "2e8a920000000089c888541dd831d2f7f74389c185c075e24b8a541dd8881646"
    "84d275f48b45fc89ec5d5f5e59c3")



RUNTIME_CALLBACK_INIT_PUBLIC='lot7p_initialize_runtime_callbacks_'
RUNTIME_CALLBACK_INIT_TEMPLATE=bytes.fromhex('c7050000000000000000c7050000000000000000c3')
RUNTIME_CALLBACK_INIT_BINDINGS=(
    Abs32Binding(**{'offset': 2, 'symbol': '_lot7p_float_output_callback', 'define': 'FLOAT_OUTPUT_CALLBACK', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm'}),
    Abs32Binding(**{'offset': 6, 'symbol': 'lot7p_format_floating_argument_', 'define': 'FLOAT_OUTPUT_HANDLER', 'target_source': 'src/game/format_floating_argument.asm'}),
    Abs32Binding(**{'offset': 12, 'symbol': '_lot7p_float_input_callback', 'define': 'FLOAT_INPUT_CALLBACK', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm'}),
    Abs32Binding(**{'offset': 16, 'symbol': 'lot7p_scan_floating_argument_', 'define': 'FLOAT_INPUT_HANDLER', 'target_source': 'src/game/scan_floating_argument.asm'}),
)

def runtime_callback_init_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('2915000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,bytes.fromhex('1c5f6c6f7437705f666c6f61745f6f75747075745f63616c6c6261636b001f6c6f7437705f666f726d61745f666c6f6174696e675f617267756d656e745f001b5f6c6f7437705f666c6f61745f696e7075745f63616c6c6261636b001d6c6f7437705f7363616e5f666c6f6174696e675f617267756d656e745f00')),
        (0xa1,bytes.fromhex('800100000000c7050000000000000000c7050000000000000000c3')),
        (0x9d,bytes.fromhex('e4025601e4065602e40c5603e4105604')),
        (0x91,bytes.fromhex('0001236c6f7437705f696e697469616c697a655f72756e74696d655f63616c6c6261636b735f0000000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]



EXIT_REGISTER_PUBLIC='lot7p_register_exit_callback_'
EXIT_REGISTER_TEMPLATE=bytes.fromhex('52c7050000000000000000833d00000000207d178b1500000000ff05000000008904950000000031c0eb05b8ffffffff5ac3')
EXIT_REGISTER_BINDINGS=(
    Abs32Binding(**{'offset': 3, 'symbol': '_lot7p_exit_dispatch', 'define': 'STATE_1C30', 'target_source': 'src/game/runtime_initialized_state.asm'}),
    Abs32Binding(**{'offset': 7, 'symbol': 'lot7p_run_exit_callbacks_', 'define': 'CODE_2DC62', 'target_source': 'src/game/shared_library_2dc62.asm'}),
    Abs32Binding(**{'offset': 13, 'symbol': '_lot7p_exit_callback_count', 'define': 'STATE_F349C', 'target_source': 'src/game/shared_library_2dc62.asm'}),
    Abs32Binding(**{'offset': 22, 'symbol': '_lot7p_exit_callback_count', 'define': 'STATE_F349C', 'target_source': 'src/game/shared_library_2dc62.asm'}),
    Abs32Binding(**{'offset': 28, 'symbol': '_lot7p_exit_callback_count', 'define': 'STATE_F349C', 'target_source': 'src/game/shared_library_2dc62.asm'}),
    Abs32Binding(**{'offset': 35, 'symbol': '_lot7p_exit_callbacks', 'define': 'STATE_F34A0', 'target_source': 'src/game/shared_library_2dc62.asm'}),
)

def exit_register_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('2932000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,bytes.fromhex('145f6c6f7437705f657869745f646973706174636800196c6f7437705f72756e5f657869745f63616c6c6261636b735f001a5f6c6f7437705f657869745f63616c6c6261636b5f636f756e7400155f6c6f7437705f657869745f63616c6c6261636b7300')),
        (0xa1,bytes.fromhex('80010000000052c7050000000000000000833d00000000207d178b1500000000ff05000000008904950000000031c0eb05b8ffffffff5ac3')),
        (0x9d,bytes.fromhex('e4035601e4075602e40d5603e4165603e41c5603e4235604')),
        (0x91,bytes.fromhex('00011d6c6f7437705f72656769737465725f657869745f63616c6c6261636b5f0000000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]



EXIT_DISPATCH_PUBLIC='lot7p_run_exit_callbacks_'
EXIT_DISPATCH_C_TEMPLATE=bytes.fromhex('53528b1d0000000089dac7050000000020000000c1e20285d2740e83ea048b82000000004bffd0ebee5a5bc3')
EXIT_DISPATCH_BINDINGS=(
    Abs32Binding(**{'offset': 4, 'symbol': '_lot7p_exit_callback_count', 'define': 'STATE_F349C', 'target_source': 'src/game/shared_library_2dc8e.asm'}),
    Abs32Binding(**{'offset': 12, 'symbol': '_lot7p_exit_callback_count', 'define': 'STATE_F349C', 'target_source': 'src/game/shared_library_2dc8e.asm'}),
    Abs32Binding(**{'offset': 32, 'symbol': '_lot7p_exit_callbacks', 'define': 'STATE_F34A0', 'target_source': 'src/game/shared_library_2dc8e.asm'}),
)

def exit_dispatch_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('292c000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,bytes.fromhex('1a5f6c6f7437705f657869745f63616c6c6261636b5f636f756e7400155f6c6f7437705f657869745f63616c6c6261636b7300')),
        (0xa1,bytes.fromhex('80010000000053528b1d0000000089dac7050000000020000000c1e20285d2740e83ea048b82000000004bffd0ebee5a5bc3')),
        (0x9d,bytes.fromhex('e4045601e40c5601e4205602')),
        (0x91,bytes.fromhex('0001196c6f7437705f72756e5f657869745f63616c6c6261636b735f0000000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]


def extract_absolute_leaf(blob, symbol, declarations):
    bindings = abs32_bindings(declarations)
    if symbol in ENGINE_PUBLICS or symbol in ENGINE_FLAT_PUBLICS or bindings in ENGINE_OPERANDS:
        return extract_engine_module(blob, symbol, bindings)
    if symbol in DOS_PUBLICS or bindings in DOS_OPERANDS:
        return extract_dos_service(blob, symbol, bindings)
    if symbol == VOICE_IDLE_PUBLIC or bindings == (VOICE_IDLE_SLOT,):
        return extract_voice_memory(blob, symbol, bindings)
    if symbol in RUNTIME_SMALL_PUBLICS or bindings in (STACK_DISTANCE_BINDINGS,VOICE_FLAG_BINDINGS):
        stem=RUNTIME_SMALL_PUBLICS.get(symbol)
        if stem is None:raise ValueError('Wrong runtime small-leaf public')
        expected,data,cls,shape=(STACK_DISTANCE_BINDINGS,STACK_DISTANCE_TEMPLATE,StackDistanceFragment,stack_distance_record_shape) if stem=='available_stack_bytes' else (VOICE_FLAG_BINDINGS,VOICE_FLAG_TEMPLATE,VoiceFlagFragment,voice_flag_record_shape)
        if bindings!=expected:raise ValueError('Wrong runtime small-leaf public/bindings')
        check_legacy_flat_records(blob,shape())
        return cls(data,bindings)
    if symbol in VOICE_CRITICAL_PUBLICS or bindings in (VOICE_RESET_BINDINGS,VOICE_INCREMENT_BINDINGS):
        role=VOICE_CRITICAL_PUBLICS.get(symbol)
        if role is None:raise ValueError('Wrong voice critical-state public')
        expected,data,cls=(VOICE_RESET_BINDINGS,VOICE_RESET_TEMPLATE,VoiceResetFragment) if role=='reset' else (VOICE_INCREMENT_BINDINGS,VOICE_INCREMENT_TEMPLATE,VoiceIncrementFragment)
        if bindings!=expected:raise ValueError('Wrong voice critical-state public/bindings')
        check_legacy_flat_records(blob,voice_critical_record_shape())
        return cls(data,bindings)
    if symbol==HEAP_GROWTH_PUBLIC or bindings==(HEAP_GROWTH_BINDING,):
        if symbol!=HEAP_GROWTH_PUBLIC or bindings!=(HEAP_GROWTH_BINDING,):raise ValueError('Wrong heap-growth declaration')
        check_legacy_flat_records(blob,heap_growth_record_shape())
        return Abs32Fragment(HEAP_GROWTH_TEMPLATE,bindings)
    if symbol==EXIT_DISPATCH_PUBLIC or bindings==EXIT_DISPATCH_BINDINGS:
        if symbol!=EXIT_DISPATCH_PUBLIC or bindings!=EXIT_DISPATCH_BINDINGS:raise ValueError("Wrong canonical exit-dispatch bindings")
        check_legacy_flat_records(blob,exit_dispatch_record_shape())
        return Abs32Fragment(EXIT_DISPATCH_C_TEMPLATE,bindings)
    if symbol==EXIT_REGISTER_PUBLIC or bindings==EXIT_REGISTER_BINDINGS:
        if symbol!=EXIT_REGISTER_PUBLIC or bindings!=EXIT_REGISTER_BINDINGS:raise ValueError("Wrong canonical exit-registration bindings")
        check_legacy_flat_records(blob,exit_register_record_shape())
        return Abs32Fragment(EXIT_REGISTER_TEMPLATE,bindings)
    if symbol==RUNTIME_CALLBACK_INIT_PUBLIC or bindings==RUNTIME_CALLBACK_INIT_BINDINGS:
        if symbol!=RUNTIME_CALLBACK_INIT_PUBLIC or bindings!=RUNTIME_CALLBACK_INIT_BINDINGS:
            raise ValueError("Wrong canonical runtime callback initializer bindings")
        check_legacy_flat_records(blob,runtime_callback_init_record_shape())
        return Abs32Fragment(RUNTIME_CALLBACK_INIT_TEMPLATE,bindings)
    if symbol==HEAP_TAIL_PUBLIC or bindings==HEAP_TAIL_BINDINGS:
        if symbol!=HEAP_TAIL_PUBLIC or bindings!=HEAP_TAIL_BINDINGS:
            raise ValueError("Wrong canonical heap-tail absolute bindings")
        check_legacy_flat_records(blob,heap_tail_record_shape())
        return Abs32Fragment(HEAP_TAIL_TEMPLATE,bindings)
    if bindings[0].offset == 1 or symbol in SCALAR_GETTERS:
        if symbol not in SCALAR_GETTERS or bindings != (SCALAR_GETTERS[symbol][0],):
            raise ValueError("Wrong public or DATA target for runtime getter")
        check_legacy_flat_records(blob, errno_address_record_shape(symbol))
        return Abs32Fragment(SCALAR_GETTERS[symbol][1], bindings)
    if bindings[0].offset == 2:
        return extract_fade_predicate(blob, symbol, bindings)
    data = _read_leaf(blob, symbol, bindings, absolute=True)
    if data != UNSIGNED_TEXT_TEMPLATE:
        raise ValueError("Only the observed zero-addend CS digit lookup leaf is qualified")
    return Abs32Fragment(data, bindings)


FADE_PREDICATE_TEMPLATE = bytes.fromhex("833d00000000000f95c025ff000000c3")


def named_record(value):
    raw = value.encode("ascii") if isinstance(value, str) else value
    if not 1 <= len(raw) <= 255:
        raise ValueError("Invalid OMF symbol or filename")
    return bytes([len(raw)]) + raw


def flat_records(code_size, attributes, sources, body, *, bss_size=0, bss_attributes=0xa9, const_size=0, data_size=0):
    """A BSS size of None omits the segment. Zero keeps the empty segment."""
    bss = [] if bss_size is None else [
        (0x96, bytes.fromhex("045f425353")),
        (0x99, bytes([bss_attributes]) + bss_size.to_bytes(4, "little") + b"\x0b\4\1"),
    ]
    return [(0x80, bytes.fromhex("09433a5c4c4541462e43")),
            (0x88, bytes.fromhex("80aa4f53323230")),
            (0x88, bytes.fromhex("809b33664f70")),
            (0x88, bytes.fromhex("80fe44010043")),
            *((0x88, b"\x80\xe9" + bytes(4) + named_record(path)) for path in sources),
            (0x88, bytes.fromhex("80e9")),
            (0x96, bytes.fromhex("0004434f444504444154410342535304464c4154064447524f5550")),
            (0x96, bytes.fromhex("055f54455854")),
            (0x99, bytes([attributes]) + code_size.to_bytes(4, "little") + b"\7\2\1"),
            (0x88, bytes.fromhex("80fe4f01")),
            (0x96, bytes.fromhex("05434f4e5354")),
            (0x99, b"\xa9" + const_size.to_bytes(4, "little") + b"\x08\3\1"),
            (0x96, bytes.fromhex("06434f4e535432")),
            (0x99, bytes.fromhex("a900000000090301")),
            (0x96, bytes.fromhex("055f44415441")),
            (0x99, b"\xa9" + data_size.to_bytes(4, "little") + b"\x0a\3\1"),
            *bss,
            (0x9a, bytes.fromhex("06ff02ff03ff04ff05" if bss else "06ff02ff03ff04")),
            (0x9a, bytes.fromhex("05")),
            *body,
            (0x88, bytes.fromhex("809f6d61746833383772")),
            (0x88, bytes.fromhex("809f656d75333837")),
            (0x8a, b"\0")]


# The player, frame reader, dispatcher, both decoders and palette uploader
# form one translation unit. The six boundaries are fixed for each release.
# Each tuple holds the complete span size and the unbound compiler digest.
FLI_UNITS = {
    "play_fli": (
        (247, "aafdf3b589798dc0677edefaec7c071fe8d304ffbc2540b04806e44e530be006"),
        (285, "b5c2cef1effafad84e0ddcc7ca29226f361683b9ade46b16da150bb59871d4d3")),
    "read_fli_frame": (
        (149, "40f9f3b8a98df6a2870df5b0bc68823546ce93e2b409312a0502318c1e3ec6c5"),
        (139, "34e6dba7014ae8b55ce95c6068825fed7fce66a1030194d30b42e2422f9ab23a")),
    "dispatch_fli_chunks": (
        (152, "986a29111b12846364bb5d1ab90ed7fc379e5e0ab861d77beba06174ad29cdf8"),
        (142, "1005aa0f69d4d0cbb6a3e04c14fd3825baebcd1c4cfe7ebd801488a65bf643a1")),
    "decode_fli_byte_runs": (
        (200, "b3b9a0391467ca8b7b1425ad718c85201ed4f41021e19bbf1b4c4751a4ff8d2f"),
        (190, "b0581003ed9f0abd95c682e69b3edb343ad297d06a28f51c9b6e032cf373d4d1")),
    "decode_fli_delta": (
        (290, "f56745df3dcd25a9473434a79bad6ad2dadcd4ff4ed1ee4afea94b6595399244"),
        (280, "12854452b166acd7d1fc4e8c9653a2ca84703c21e0b2aa60da91f49d127c483e")),
    "upload_fli_palette": (
        (148, "24547fe5538f59fafddbe8379da53995c6abbbc14492a8f3a24ee12bd29fd419"),
        (138, "f659c2e3d72810e25e4970643c0a49b7e8658567760b1214520ceece9d2d1726")),
}
FLI_SOURCES = (b"C:\\voiceio.h", b"C:\\stream.h", b"C:\\LEAF.C")


def fli_source(stem, update):
    return f"src/game/{stem}{'_update' if update else ''}.asm"


def fli_spans(update):
    start = 0
    for stem, versions in FLI_UNITS.items():
        size, digest = versions[update]
        yield stem, start, size, digest
        start += size


class FliDispatch(SwitchTableFragment):
    # Each target is relative to the first slot, 24 bytes before the public.
    internal_targets = ((0, 84), (4, 99), (8, 138), (12, 138), (16, 110), (20, 126), (80, 0))


class FliDispatchUpdate(SwitchTableFragment):
    # The update omits the stack probe between the slots and the first push.
    internal_targets = ((0, 74), (4, 89), (8, 128), (12, 128), (16, 100), (20, 116), (70, 0))


FLI_DISPATCH = (FliDispatch, FliDispatchUpdate)


def fli_bindings(stem, update):
    """Ordered external OMF operands for one span of the animation module."""
    calls = []
    shift = 10 if update else 0

    def call(site, target, define, source=None):
        owner = source or target
        symbol = "__CHK" if owner == "stack_probe" else f"lot7p_{target}_"
        path = fli_source(owner, update and owner in FLI_UNITS)
        if stem in ("play_fli", "dispatch_fli_chunks"):
            calls.append(Mixed32Binding("rel32", site, symbol, define, path))
        else:
            calls.append(Rel32Binding(site, symbol, define, path))

    def data(site, target, owner):
        calls.append(Mixed32Binding("abs32", site, "_lot7p_" + target.lower(), target,
                                    f"src/game/{owner}.asm"))

    if not update:
        call(30 if stem == "dispatch_fli_chunks" else 6, "stack_probe", "CHECK_STACK")
    if stem == "play_fli":
        data(30 - shift, "READ_BINARY", "shared_data")
        call(35 - shift, "open_stream", "OPEN_FILE")
        call(72 - shift, "read_stream_items", "READ_ITEMS")
        call(86 - shift, "close_stream", "CLOSE_FILE")
        data(121 - shift, "FLI_FRAMEBUFFER", "engine_data")
        call(128 - shift, "read_fli_frame", "READ_FLI_FRAME")
        call(139 if update else 147, "seek_stream", "SEEK_FILE")
        call(146 if update else 154, "tell_stream", "TELL_FILE")
        call(178 if update else 186, "seek_stream", "SEEK_FILE")
        if update:
            call(192, "console_input_available", "FUNCTION_INPUT_STATUS")
            call(203, "close_stream", "CLOSE_FILE")
        call(215 if update else 202, "delay_milliseconds_thunk", "FUNCTION_DELAY")
        data(221 if update else 208, "FLI_FRAMEBUFFER", "engine_data")
        call(228 if update else 215, "read_fli_frame", "READ_FLI_FRAME")
        if update:
            call(237, "console_input_available", "FUNCTION_INPUT_STATUS")
            call(248, "close_stream", "CLOSE_FILE")
        call(268 if update else 230, "close_stream", "CLOSE_FILE")
    elif stem == "read_fli_frame":
        call(45 - shift, "read_stream_items", "READ_ITEMS")
        call(60 - shift, "exit", "TERMINATE_WITH_ERROR", "terminate_process_chain")
        call(83 - shift, "allocate_memory", "ALLOCATE_MEMORY")
        call(106 - shift, "read_stream_items", "READ_ITEMS")
        call(127 - shift, "dispatch_fli_chunks", "DISPATCH_FLI_CHUNKS")
        call(134 - shift, "release_memory", "FREE_MEMORY")
    elif stem == "dispatch_fli_chunks":
        call(93 - shift, "upload_fli_palette", "UPLOAD_FLI_PALETTE")
        call(104 - shift, "decode_fli_delta", "DECODE_FLI_DELTA")
        call(120 - shift, "decode_fli_byte_runs", "DECODE_FLI_BYTE_RUNS")
        call(134 - shift, "copy_bytes", "COPY_BYTES")
    elif stem == "upload_fli_palette":
        for site in (24, 48, 63, 78, 97, 112, 124, 139):
            if site == 97:
                call(site - shift, "read_port_byte", "READ_PORT_BYTE")
            else:
                call(site - shift, "write_port_byte", "WRITE_PORT_BYTE")
    elif stem not in ("decode_fli_byte_runs", "decode_fli_delta"):
        raise ValueError("Unknown FLI public")
    return tuple(calls)


def fli_records(update, code):
    """Regenerate the whole record sequence from its observed Watcom layout."""
    publics = bytearray(b"\2\1")
    fixups = []
    for stem, start, _, _ in fli_spans(update):
        entry = start
        if stem == "dispatch_fli_chunks":
            entry += 24
            for site, delta in FLI_DISPATCH[update].internal_targets:
                value = int.from_bytes(code[start+site:start+site+4], "little")
                if value != start + delta:
                    raise ValueError("Incorrect FLI switch target or table addend")
                fixups.append((start + site, 0xe4, None))
        publics += named_record(f"lot7p_{stem}_") + entry.to_bytes(4, "little") + b"\0"
        for operand in fli_bindings(stem, update):
            form = 0xe4 if getattr(operand, "kind", "rel32") == "abs32" else 0xa4
            fixups.append((start + operand.offset, form, operand.symbol))
    fixups.sort()

    # WCC introduces each external in the block containing its first use.
    ends = ((175, 348, 522, 694, 868, 1040, 1174) if update else
            (174, 347, 520, 694, 866, 1038, 1186))
    names, body, first = [], [], 0
    for end in ends:
        old_count = len(names)
        fields = bytearray()
        for site, form, symbol in fixups:
            if first <= site < end:
                if symbol is None:
                    # Target segment 1, with a CODE-relative addend in LEDATA.
                    fields += bytes((form, site-first, 0x14, 2, 1))
                else:
                    if symbol not in names:
                        names.append(symbol)
                    fields += bytes((form, site-first, 0x16, 2, names.index(symbol)+1))
        if len(names) > old_count:
            body.append((0x8c, b"".join(named_record(s) + b"\0" for s in names[old_count:])))
        body.append((0xa1, b"\1" + first.to_bytes(4, "little") + code[first:end]))
        if fields:
            body.append((0x9d, bytes(fields)))
        first = end
    body.append((0x91, bytes(publics)))
    return flat_records(ends[-1], 0x29, FLI_SOURCES, body)


def extract_fli(blob, symbol, bindings):
    stem = symbol.removeprefix("lot7p_").removesuffix("_")
    if stem not in FLI_UNITS or symbol != f"lot7p_{stem}_":
        raise ValueError("Incorrect FLI public")
    update = not bindings or bindings[0].symbol != "__CHK"
    if bindings != fli_bindings(stem, update):
        raise ValueError("Incorrect FLI external bindings")
    records = read_legacy_flat_records(blob, FLI_SOURCES)
    code = b"".join(d[5:] for tag, d in records if tag == 0xa1)
    spans = list(fli_spans(update))
    if len(code) != sum(n for _, _, n, _ in spans) or records != fli_records(update, code):
        raise ValueError("Incorrect FLI module layout or OMF records")
    for name, start, size, digest in spans:
        span = code[start:start+size]
        if sha256(span).hexdigest() != digest:
            raise ValueError(f"Incorrect FLI compiler bytes for {name}")
        if name == stem:
            selected = span
    if stem == "dispatch_fli_chunks":
        return FLI_DISPATCH[update](selected, bindings)
    if stem == "play_fli":
        return Mixed32Fragment(selected, bindings)
    return Rel32Fragment(selected, bindings) if bindings else selected


PITCH_PUBLIC = "lot7p_build_pitch_table_"
PITCH_SHA256 = "03ea036ef823f05f368f3c6b3268845d15fab3dc850fafbc7aee2b070344d7eb"
# Watcom -om folds 1 / 300 one ULP below a correctly rounded division.
PITCH_CONSTANTS = bytes.fromhex("4e1be8b4814e6b3f 0000000000000040 000000000000f040")
PITCH_READY = "_lot7p_pitch_table_ready"
PITCH_STATE = "src/game/runtime_file_and_opl_data.asm"
PITCH_BINDINGS = (
    Mixed32Binding("abs32", 10, PITCH_READY, "PITCH_TABLE_READY", PITCH_STATE),
    Mixed32Binding("abs32", 41, "CONST", "PITCH_EXPONENT_SCALE", "src/game/shared_data.asm"),
    Mixed32Binding("abs32", 47, "CONST", "PITCH_EXPONENT_BASE", "src/game/shared_data.asm", 8),
    Mixed32Binding("rel32", 52, "IF@DPOW", "FLOATING_POWER", "src/game/floating_power.asm"),
    Mixed32Binding("abs32", 58, "CONST", "PITCH_FIXED_POINT_SCALE", "src/game/shared_data.asm", 16),
    Mixed32Binding("rel32", 63, "__CHP", "TRUNCATE_FLOATING_INTEGER", "src/game/truncate_floating_integer.asm"),
    Mixed32Binding("abs32", 75, "_lot7p_pitch_table", "PITCH_TABLE", "src/game/pitch_scale.asm"),
    Mixed32Binding("abs32", 109, PITCH_READY, "PITCH_TABLE_READY", PITCH_STATE),
)


PITCH_SCALE_PUBLIC = "lot7p_pitch_scale_"
PITCH_SCALE_SHA256 = "adb148e61b41f48a273dcb3d7f63a3bb30faf285729e0192c6675113390a230f"
PITCH_SCALE_BINDINGS = (
    Mixed32Binding("abs32", 9, PITCH_READY, "PITCH_TABLE_READY", PITCH_STATE),
    Mixed32Binding("rel32", 17, PITCH_PUBLIC, "BUILD_PITCH_TABLE", "src/game/build_pitch_table.asm"),
    Mixed32Binding("abs32", 26, "_lot7p_pitch_table", "PITCH_TABLE", "src/game/pitch_scale.asm"),
    Mixed32Binding("abs32", 125, "_lot7p_pitch_table", "PITCH_TABLE", "src/game/pitch_scale.asm"),
)
PITCH_UNITS = {
    "build_pitch_table": (PITCH_PUBLIC, PITCH_BINDINGS, PITCH_SHA256, 128),
    "pitch_scale": (PITCH_SCALE_PUBLIC, PITCH_SCALE_BINDINGS, PITCH_SCALE_SHA256, 167),
}


def pitch_records(code):
    """One object with two publics. Watcom splits the second LEDATA at +172."""
    def imports(*names):
        return (0x8c, b"".join(named_record(name) + b"\0" for name in names))

    publics = (b"\2\1" + named_record(PITCH_PUBLIC) + bytes(5) +
               named_record(PITCH_SCALE_PUBLIC) + b"\x80" + bytes(4))
    # 14 02 02 selects the local CONST segment. Watcom also emits an external
    # for its own initializer. Only that call and the math calls are relative.
    body = [imports(PITCH_READY, "IF@DPOW", "__CHP", "_lot7p_pitch_table", PITCH_PUBLIC),
            (0xa1, b"\1" + bytes(4) + code[:172]),
            (0x9d, bytes.fromhex("e40a160201 e429140202 e42f140202 a434160202 "
                                 "e43a140202 a43f160203 e44b160204 e46d160201 "
                                 "e489160201 a491160205 e49a160204")),
            (0xa1, b"\1\xac\0\0\0" + code[172:]),
            (0x9d, bytes.fromhex("e451160204")),
            (0x91, publics),
            (0xa1, b"\2" + bytes(4) + PITCH_CONSTANTS),
            imports("_fltused_", "__init_387_emulator", "__8087")]
    return flat_records(295, 0x69, (b"C:\\LEAF.C",), body, const_size=len(PITCH_CONSTANTS))


def extract_pitch(blob, symbol, bindings):
    records = read_legacy_flat_records(blob, (b"C:\\LEAF.C",))
    code = b"".join(d[5:] for t, d in records if t == 0xa1 and d[:1] == b"\1")
    if (records != pitch_records(code) or sha256(code[:128]).hexdigest() != PITCH_SHA256
            or sha256(code[128:]).hexdigest() != PITCH_SCALE_SHA256):
        raise ValueError("Wrong pitch code, constants or OMF records")
    if symbol == PITCH_PUBLIC and bindings == PITCH_BINDINGS:
        return Mixed32Fragment(code[:128], bindings)
    if symbol == PITCH_SCALE_PUBLIC and bindings == PITCH_SCALE_BINDINGS:
        return Mixed32Fragment(code[128:], bindings)
    raise ValueError("Wrong pitch public or bindings")


def fade_record_shape(symbol, external):
    body = [(0x8c, named_record(external)+b"\0"),
            (0xa1, b"\1"+bytes(4)+FADE_PREDICATE_TEMPLATE),
            (0x9d, bytes.fromhex("e402160201")),
            (0x91, b"\2\1"+named_record(symbol)+bytes(5))]
    return flat_records(16, 0x69, (b"C:\\LEAF.C",), body)


def extract_fade_predicate(blob, symbol, bindings):
    if len(bindings) != 1 or type(bindings[0].offset) is not int or bindings[0].offset != 2:
        raise ValueError("Fade predicate requires one absolute operand at two")
    expected = fade_record_shape(symbol, bindings[0].symbol)
    check_legacy_flat_records(blob, expected)
    return Abs32Fragment(FADE_PREDICATE_TEMPLATE, bindings)


def read_legacy_flat_records(blob, timestamp_sources):
    actual, cursor = [], 0
    while cursor < len(blob):
        if cursor+3 > len(blob):
            raise ValueError("Truncated flat OMF record")
        tag = blob[cursor]
        size = int.from_bytes(blob[cursor+1:cursor+3], "little")
        end = cursor+3+size
        if size < 1 or end > len(blob) or sum(blob[cursor:end]) & 255:
            raise ValueError("Invalid flat OMF record length/checksum")
        data = blob[cursor+3:end-1]
        if tag == 0x88 and data[:2] == b"\x80\xe9" and len(data) > 2:
            if data[6:] not in tuple(bytes([len(name)])+name for name in timestamp_sources):
                raise ValueError("Invalid flat OMF source timestamp")
            data = data[:2]+bytes(4)+data[6:]
        actual.append((tag, data))
        cursor = end
    return actual


def check_legacy_flat_records(blob, expected, timestamp_sources=(b'C:\\LEAF.C',)):
    if read_legacy_flat_records(blob, timestamp_sources) != expected:
        raise ValueError("Unexpected flat OMF module shape")


CANCEL_FADE_TEMPLATE = bytes.fromhex("53528b150000000085d2740f89d031dbe800000000891d000000005a5bc3")
FADE_TICK_TEMPLATE = bytes.fromhex("535152565789c2a1000000008b1d0000000001c38b0d00000000891d0000000085c97519a100000000e80000000089d0e800000000890d00000000eb228b3d0000000089d88d71ffc1e80789350000000039f8740aa300000000e8000000005f5e5a595bc38d4000")
START_FADE_TEMPLATE = bytes.fromhex("535156575589c38b0d0000000085c97411740f89c831ffe800000000893d0000000085db7d0431c0eb0289d83dff0000007e05b8ff0000008b2d0000000089c183fdff750431dbeb07e80000000089c3be1900000089d0c1fa1ff7fe89ca29daa300000000c1e20789c689d0c1fa1ff7fe891d00000000890d00000000c1e30731c9891d00000000bb01000000ba28000000a300000000b800000000e800000000a30000000085c07511c7050000000004000000b8feffffffeb07e80000000031c05d5f5e595bc3")
FADE_TICK_END_PUBLIC = 'lot7p_fade_tick_code_end_'
FADE_TICK_END_CODE = bytes.fromhex('31c0c3')


def tick_module_record_shape(symbol, bindings):
    """Pin the complete 107-byte object before excluding the unplaced companion."""
    def named(value):
        raw = value.encode('ascii')
        if not 1 <= len(raw) <= 255:
            raise ValueError('Invalid tick module symbol')
        return bytes([len(raw)])+raw
    externals = list(dict.fromkeys(b.symbol for b in bindings))
    shape = fade_record_shape(symbol,externals[0])
    shape[8] = (0x99,bytes.fromhex('696b000000070201'))
    shape[20] = (0x8c,b''.join(named(name)+b'\0' for name in externals))
    shape[21] = (0xa1,b'\1'+bytes(4)+FADE_TICK_TEMPLATE+FADE_TICK_END_CODE)
    shape[22] = (0x9d,b''.join(bytes((0xe4 if b.kind=='abs32' else 0xa4,
                    b.offset,0x16,2,externals.index(b.symbol)+1)) for b in bindings))
    shape[23] = (0x91,b'\2\1'+named(symbol)+bytes(5)+named(FADE_TICK_END_PUBLIC)+
                         (104).to_bytes(4,'little')+b'\0')
    return shape


def start_fade_record_shape(symbol, bindings):
    """Pin both LEDATA fragments and their external/fixup contexts in full."""
    def named(value):
        raw=value.encode('ascii')
        if not 1<=len(raw)<=255:
            raise ValueError('Invalid starter symbol')
        return bytes([len(raw)])+raw
    externals=list(dict.fromkeys(b.symbol for b in bindings))
    shape=fade_record_shape(symbol,externals[0])
    shape[8]=(0x99,bytes.fromhex('69c8000000070201'))
    def fixups(group,base):
        return (0x9d,b''.join(bytes((0xe4 if b.kind=='abs32' else 0xa4,
            b.offset-base,0x16,2,externals.index(b.symbol)+1)) for b in group))
    shape[20:23]=[
        (0x8c,b''.join(named(n)+b'\0' for n in externals[:9])),
        (0xa1,b'\1'+bytes(4)+START_FADE_TEMPLATE[:151]),fixups(bindings[:10],0),
        (0x8c,b''.join(named(n)+b'\0' for n in externals[9:])),
        (0xa1,b'\1'+(151).to_bytes(4,'little')+START_FADE_TEMPLATE[151:]),
        fixups(bindings[10:],151)]
    return shape


MUSIC_SET_TEMPLATE=bytes.fromhex('85c07d0231c03dff0000007c05b8ff000000833d00000000ff0f8500000000c3')
MUSIC_GET_TEMPLATE=bytes.fromhex('833d00000000ff0f850000000031c0c3')


def music_control_record_shape(symbol, bindings):
    """Observed complete flat 9.5b wrapper with two external operands."""
    setter=tuple(b.offset for b in bindings)==(20,27)
    code=MUSIC_SET_TEMPLATE if setter else MUSIC_GET_TEMPLATE
    shape=fade_record_shape(symbol,bindings[0].symbol)
    shape[8]=(0x99,b'\x69'+len(code).to_bytes(4,'little')+bytes.fromhex('070201'))
    raw=bindings[1].symbol.encode('ascii')
    if not 1<=len(raw)<=255:
        raise ValueError('Invalid music backend symbol')
    shape[20]=(0x8c,shape[20][1]+bytes([len(raw)])+raw+b'\0')
    shape[21]=(0xa1,b'\1'+bytes(4)+code)
    shape[22]=(0x9d,bytes((0xe4,bindings[0].offset,0x16,2,1,0xa4,bindings[1].offset,0x16,2,2)))
    return shape


RESET_MUSIC_TEMPLATE=bytes.fromhex('52e80000000031d231c08915000000005ac38bc0')
RESET_MUSIC_END_PUBLIC='lot7p_music_reset_code_end_'


def reset_music_record_shape(symbol, bindings):
    """Pin all 23 compiler bytes before returning the complete 20-byte reset."""
    shape=fade_record_shape(symbol,bindings[0].symbol)
    shape[8]=(0x99,bytes.fromhex('6917000000070201'))
    def named(value):
        raw=value.encode('ascii')
        if not 1<=len(raw)<=255:
            raise ValueError('Invalid reset module symbol')
        return bytes([len(raw)])+raw
    shape[20]=(0x8c,b''.join(named(b.symbol)+b'\0' for b in bindings))
    shape[21]=(0xa1,b'\1'+bytes(4)+RESET_MUSIC_TEMPLATE+bytes.fromhex('31c0c3'))
    shape[22]=(0x9d,bytes.fromhex('a402160201e40c160202'))
    shape[23]=(0x91,b'\2\1'+named(symbol)+bytes(5)+named(RESET_MUSIC_END_PUBLIC)+(20).to_bytes(4,'little')+b'\0')
    return shape


MUSIC_TAIL_TEMPLATE=bytes.fromhex('e9000000008d4000')
MUSIC_TAIL_END_PUBLIC='lot7p_music_tail_code_end_'


def music_tail_record_shape(symbol, external):
    """Validate the complete 11-byte tail module and its unplaced companion."""
    shape=fade_record_shape(symbol,external)
    shape[8]=(0x99,bytes.fromhex('690b000000070201'))
    shape[21]=(0xa1,b'\1'+bytes(4)+MUSIC_TAIL_TEMPLATE+bytes.fromhex('31c0c3'))
    shape[22]=(0x9d,bytes.fromhex('a401160201'))
    raw=MUSIC_TAIL_END_PUBLIC.encode('ascii')
    shape[23]=(0x91,shape[23][1]+bytes([len(raw)])+raw+(8).to_bytes(4,'little')+b'\0')
    return shape


VOICE_FRAME_CALL_TEMPLATE=bytes.fromhex('5589e5e80000000089ec5dc3')
VOICE_FRAME_CALL_PUBLIC='lot7p_music_operation_320a8_'
VOICE_FRAME_CALL_PUBLICS=(VOICE_FRAME_CALL_PUBLIC,'lot7p_runtime_vector_set_')


def voice_frame_call_record_shape(symbol, external):
    """Observed complete flat module for the framed runtime-call entry."""
    shape=fade_record_shape(symbol,external)
    shape[8]=(0x99,bytes.fromhex('690c000000070201'))
    shape[21]=(0xa1,b'\1'+bytes(4)+VOICE_FRAME_CALL_TEMPLATE)
    shape[22]=(0x9d,bytes.fromhex('a404160201'))
    if symbol == "lot7p_runtime_vector_set_":
        # As in the IRQ callers, the far pointer brings in a paragraph-aligned empty _BSS.
        shape[17] = (0x99, bytes.fromhex("69000000000b0401"))
    else:
        shape[18]=(0x9a,bytes.fromhex('06ff02ff03ff04'))
        del shape[16:18]
    return shape


VOICE_PAIR_TEMPLATE=bytes.fromhex('5589e55389c389d039d37405e80000000089d8e8000000008d65fc5b5dc38bc0')
VOICE_PAIR_END_PUBLIC='lot7p_voice_pair_code_end_'
VOICE_PAIR_END_CODE=bytes.fromhex('5589e531c089ec5dc3')


def voice_pair_record_shape(symbol, external):
    """Pin the complete 41-byte module before excluding its framed companion."""
    shape=fade_record_shape(symbol,external)
    shape[8]=(0x99,bytes.fromhex('6929000000070201'))
    shape[21]=(0xa1,b'\1'+bytes(4)+VOICE_PAIR_TEMPLATE+VOICE_PAIR_END_CODE)
    shape[22]=(0x9d,bytes.fromhex('a40d160201a414160201'))
    raw=VOICE_PAIR_END_PUBLIC.encode('ascii')
    shape[23]=(0x91,shape[23][1]+bytes([len(raw)])+raw+(32).to_bytes(4,'little')+b'\0')
    return shape


RUNTIME_ERROR_STRING_TEMPLATE=bytes.fromhex('85c07c0583f80f7e06b800000000c38b048500000000c3')


def runtime_error_string_record_shape(symbol, bindings):
    shape=fade_record_shape(symbol,bindings[0].symbol)
    shape[8]=(0x99,bytes.fromhex('6917000000070201'))
    raw=bindings[1].symbol.encode('ascii')
    if not 1<=len(raw)<=255:
        raise ValueError('Invalid runtime error table symbol')
    shape[20]=(0x8c,shape[20][1]+bytes([len(raw)])+raw+b'\0')
    shape[21]=(0xa1,b'\1'+bytes(4)+RUNTIME_ERROR_STRING_TEMPLATE)
    shape[22]=(0x9d,bytes.fromhex('e40a160201e412160202'))
    return shape


NOTE_FIELD_TEMPLATE=bytes.fromhex('5589e55389c38d04d50000000001d0891c45000000008d65fc5b5dc3')

RADIX_DIGIT_PUBLIC='lot7p_runtime_platform_37530_'
RADIX_DIGIT_BINDING=Rel32Binding(25,'lot7p_ascii_lowercase_','FUNCTION_2DCC0','src/game/shared_library_2dcc0.asm')
RADIX_DIGIT_TEMPLATE=bytes.fromhex('5288c23c30720d3c39770931c088d083e830eb3a31c088d0e80000000088c23c6172093c6977050fb6c0eb0e80fa6a720e80fa72770931c088d083e857eb0f80fa73720580fa7a76edb8250000005ac3')

INTEGER_WRAPPER_PUBLIC='lot7p_strtoul_'
INTEGER_WRAPPER_SIGNED_PUBLIC='lot7p_strtol_'
INTEGER_WRAPPER_SIGNED_OFFSET = 10
INTEGER_WRAPPER_BINDING=Rel32Binding(4,'lot7p_runtime_platform_373f0_','FUNCTION_373F0','src/game/runtime_platform_373f0.asm')
INTEGER_WRAPPER_TEMPLATE=bytes.fromhex('5131c9e80000000059c351b901000000ebf1')

PATCH_VALIDATOR_PUBLIC='lot7p_validate_patch_file_'
PATCH_VALIDATOR_TEMPLATE=bytes.fromhex('5589e553515689d6e80000000089c185c07d12f7d866a300000000b810000000e9b900000083f8ff750db8110000008d65f45e595b5dc3bb81000000e800000000663d8100741489c8e800000000b80e0000008d65f45e595b5dc3bb08000000ba0000000089f0e80000000085c0741489c8e800000000b80e0000008d65f45e595b5dc3ba000000008d4608e80000000085c07d1489c8e800000000b80f0000008d65f45e595b5dc3bb3f0000008d968100000089c8e800000000663d3f00741489c8e800000000b80e0000008d65f45e595b5dc389c8e80000000031c08d65f45e595b5dc38bc0')
PATCH_VALIDATOR_BINDINGS=(
    Mixed32Binding('rel32',9,'lot7p_patch_file_open_','PATCH_FILE_OPEN','src/game/patch_file_open.asm'),
    Mixed32Binding('abs32',23,'_lot7p_patch_file_error','PATCH_FILE_ERROR','src/game/validate_patch_file.asm'),
    Mixed32Binding('rel32',61,'lot7p_patch_file_read_','PATCH_FILE_READ','src/game/patch_file_read.asm'),
    Mixed32Binding('rel32',74,'lot7p_patch_file_close_','PATCH_FILE_CLOSE','src/game/patch_file_close.asm'),
    Mixed32Binding('abs32',97,'_lot7p_patch_signature','PATCH_FILE_SIGNATURE','src/game/shared_data.asm'),
    Mixed32Binding('rel32',104,'lot7p_compare_patch_signature_','COMPARE_STRING_LIMIT','src/game/runtime_strings.asm'),
    Mixed32Binding('rel32',115,'lot7p_patch_file_close_','PATCH_FILE_CLOSE','src/game/patch_file_close.asm'),
    Mixed32Binding('abs32',133,'_lot7p_patch_version','PATCH_FILE_VERSION','src/game/shared_data.asm'),
    Mixed32Binding('rel32',141,'lot7p_compare_patch_version_','COMPARE_PATCH_VERSION','src/game/compare_strings_words.asm'),
    Mixed32Binding('rel32',152,'lot7p_patch_file_close_','PATCH_FILE_CLOSE','src/game/patch_file_close.asm'),
    Mixed32Binding('rel32',183,'lot7p_patch_file_read_','PATCH_FILE_READ','src/game/patch_file_read.asm'),
    Mixed32Binding('rel32',196,'lot7p_patch_file_close_','PATCH_FILE_CLOSE','src/game/patch_file_close.asm'),
    Mixed32Binding('rel32',216,'lot7p_patch_file_close_','PATCH_FILE_CLOSE','src/game/patch_file_close.asm'),
)






MUSIC_ERROR_PUBLIC='lot7p_music_error_message_'
MUSIC_ERROR_BINDINGS=(
    Mixed32Binding(**{'kind': 'abs32', 'offset': 98, 'symbol': '_lot7p_music_error_ok', 'define': 'STATE_FFC', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 107, 'symbol': '_lot7p_music_error_voices_unavailable', 'define': 'STATE_1000', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 116, 'symbol': '_lot7p_music_error_base_port', 'define': 'STATE_101C', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 125, 'symbol': '_lot7p_music_error_irq', 'define': 'STATE_1030', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 134, 'symbol': '_lot7p_music_error_dma', 'define': 'STATE_104C', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 143, 'symbol': '_lot7p_music_error_os_loaded', 'define': 'STATE_1068', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 152, 'symbol': '_lot7p_music_error_os_not_loaded', 'define': 'STATE_107C', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 161, 'symbol': '_lot7p_music_error_card_memory', 'define': 'STATE_109C', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 170, 'symbol': '_lot7p_music_error_dma_busy', 'define': 'STATE_10C8', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 179, 'symbol': '_lot7p_music_error_interrupt_handlers', 'define': 'STATE_10E8', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 188, 'symbol': '_lot7p_music_error_dma_response', 'define': 'STATE_1104', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 197, 'symbol': '_lot7p_music_error_card_not_found', 'define': 'STATE_1124', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 206, 'symbol': '_lot7p_music_error_card_in_use', 'define': 'STATE_1140', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 215, 'symbol': '_lot7p_music_error_multiplex_interrupts', 'define': 'STATE_1170', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 224, 'symbol': '_lot7p_music_error_timer', 'define': 'STATE_1194', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 233, 'symbol': '_lot7p_music_error_patch_format', 'define': 'STATE_11B0', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 242, 'symbol': '_lot7p_music_error_patch_version', 'define': 'STATE_11CC', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 251, 'symbol': '_lot7p_music_error_dos', 'define': 'STATE_11EC', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 260, 'symbol': '_lot7p_music_error_file_not_found', 'define': 'STATE_11F8', 'target_source': 'src/game/shared_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 269, 'symbol': '_lot7p_music_error_unknown', 'define': 'STATE_1208', 'target_source': 'src/game/shared_data.asm'}),
)
MUSIC_ERROR_TEMPLATE=bytes.fromhex('000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000005589e54083f8120f87b30000002eff248500000000b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3b80000000089ec5dc3')

ENVIRONMENT_PUBLIC='lot7p_find_environment_value_'
ENVIRONMENT_TEMPLATE=bytes.fromhex('53515256575589e5508b3d0000000085ff743585c07431e80000000089c6eb228b55fc89c889f3e80000000085c0750f8d043180383d75078d460101c8eb0b83c7048b0f85c975d831c0c95f5e5a595bc3')
ENVIRONMENT_BINDINGS=(
    Mixed32Binding(**{'kind': 'abs32', 'offset': 11, 'symbol': '_lot7p_environment_vector', 'define': 'ENVIRONMENT_VECTOR', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 24, 'symbol': 'lot7p_strlen_', 'define': 'STRING_LENGTH', 'target_source': 'src/game/string_tail.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 40, 'symbol': 'lot7p_compare_string_prefix_ignore_case_', 'define': 'COMPARE_STRING_PREFIX', 'target_source': 'src/game/compare_string_prefix_ignore_case.asm'}),
)

def environment_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('2951000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,bytes.fromhex('195f6c6f7437705f656e7669726f6e6d656e745f766563746f72000d6c6f7437705f7374726c656e5f00286c6f7437705f636f6d706172655f737472696e675f7072656669785f69676e6f72655f636173655f00')),
        (0xa1,bytes.fromhex('80010000000053515256575589e5508b3d0000000085ff743585c07431e80000000089c6eb228b55fc89c889f3e80000000085c0750f8d043180383d75078d460101c8eb0b83c7048b0f85c975d831c0c95f5e5a595bc3')),
        (0x9d,bytes.fromhex('e40b5601a4185602a4285603')),
        (0x91,bytes.fromhex('00011d6c6f7437705f66696e645f656e7669726f6e6d656e745f76616c75655f0000000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]

ERRNO_ADDRESS_PUBLIC='lot7p_errno_address_'
ERRNO_ADDRESS_TEMPLATE=bytes.fromhex('b800000000c3')
ERRNO_ADDRESS_BINDING=Abs32Binding(1,'_lot7p_errno_value','ERRNO_VALUE','src/game/runtime_entry.asm')
ERRNO_INVALID_PUBLIC='lot7p_invalid_argument_error_'
ERRNO_INVALID_TEMPLATE=bytes.fromhex('e800000000c70009000000b8ffffffffc3')
ERRNO_INVALID_BINDING=Rel32Binding(1,'lot7p_errno_address_','ERRNO_ADDRESS','src/game/errno_address.asm')

# The three address getters use MOV EAX,imm32. The temporary-name seed
# uses the same OMF frame and fixup but MOV EAX,[moffs32] returns a value.
SCALAR_GETTERS = {
    ERRNO_ADDRESS_PUBLIC: (ERRNO_ADDRESS_BINDING, ERRNO_ADDRESS_TEMPLATE),
    "lot7p_random_state_address_": (
        Abs32Binding(1, "_lot7p_random_state", "RANDOM_STATE", "src/game/runtime_initialized_state.asm"),
        ERRNO_ADDRESS_TEMPLATE),
    "lot7p_dos_error_address_": (
        Abs32Binding(1, "_lot7p_dos_error_value", "DOS_ERROR_VALUE", "src/game/runtime_entry.asm"),
        ERRNO_ADDRESS_TEMPLATE),
    "lot7p_temp_name_seed_": (
        Abs32Binding(1, "_lot7p_temp_seed_value", "STATE_2740", "src/game/sound_driver_data.asm"),
        bytes.fromhex("a100000000c3")),
}


def errno_address_record_shape(symbol=ERRNO_ADDRESS_PUBLIC):
    binding, code = SCALAR_GETTERS[symbol]

    def named(value):
        return bytes([len(value)]) + value.encode("ascii")

    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550055f54455854')),
        (0x99,bytes.fromhex('2906000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,named(binding.symbol) + b"\0"),
        (0xa1,b"\x01" + bytes(4) + code),
        (0x9d,bytes.fromhex('e401160201')),
        (0x91,b"\x02\x01" + named(symbol) + bytes(5)),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

def errno_invalid_record_shape():
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('2911000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,bytes.fromhex('146c6f7437705f6572726e6f5f616464726573735f00')),
        (0xa1,bytes.fromhex('800100000000e800000000c70009000000b8ffffffffc3')),
        (0x9d,bytes.fromhex('a4015601')),
        (0x91,bytes.fromhex('00011d6c6f7437705f696e76616c69645f617267756d656e745f6572726f725f0000000000')),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,bytes.fromhex('00')),
    ]









FX11_PUBLIC='lot7p_fx_operation_11_'
FX11_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 39, 'symbol': '_lot7p_fx_device', 'define': 'FX_DEVICE', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 61, 'symbol': 'lot7p_fx11_backend0_', 'define': 'FUNCTION_29977', 'target_source': 'src/game/audio_backend_dispatch_29795.asm'}, {'kind': 'abs32', 'offset': 85, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 96, 'symbol': 'lot7p_fx11_backend5_', 'define': 'FUNCTION_2A9AC', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'abs32', 'offset': 116, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 127, 'symbol': 'lot7p_fx11_backend2_', 'define': 'FUNCTION_288D8', 'target_source': 'src/game/audio_backend_query_28820.asm'}, {'kind': 'abs32', 'offset': 147, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 158, 'symbol': 'lot7p_fx11_backend7_', 'define': 'FUNCTION_2B224', 'target_source': 'src/game/audio_backend_query_2b1d0.asm'}, {'kind': 'abs32', 'offset': 178, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'abs32', 'offset': 190, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}])
FX11_TEMPLATE=bytes.fromhex('000000000000000000000000000000000000000000000000000000000000000053515256578b150000000083fa070f87880000002eff249500000000e80000000085c00f847d000000bf03000000b8feffffff893d000000005f5e5a595bc3e80000000085c0745eb901000000b8feffffff890d000000005f5e5a595bc3e80000000085c0743fbe01000000b8feffffff8935000000005f5e5a595bc3e80000000085c07420bb01000000b8feffffff891d000000005f5e5a595bc3c705000000000200000031c05f5e5a595bc38bc0')

def fx11_record_shape():
    """Pin all 211 compiler bytes, both publics and 19 fixup roles."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('69d3000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('105f6c6f7437705f66785f64657669636500146c6f7437705f667831315f6261636b656e64305f000f5f6c6f7437705f66785f6572726f7200146c6f7437705f667831315f6261636b656e64355f00146c6f7437705f667831315f6261636b656e64325f00146c6f7437705f667831315f6261636b656e64375f00')),
        (0xa1,bytes.fromhex('01000000003c0000003c0000007e000000bc000000bc0000005f0000003c0000009d00000053515256578b150000000083fa070f87880000002eff249500000000e80000000085c00f847d000000bf03000000b8feffffff893d000000005f5e5a595bc3e80000000085c0745eb901000000b8feffffff890d000000005f5e5a595bc3e80000000085c0743fbe01000000b8feffffff8935000000005f5e5a595bc3e80000000085c07420bb01000000b8feffffff')),
        (0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e427160201e438140201a43d160202e455160203a460160204e474160203a47f160205e493160203a49e160206')),
        (0xa1,bytes.fromhex('01b0000000891d000000005f5e5a595bc3c705000000000200000031c05f5e5a595bc38bc031c0c3')),
        (0x9d,bytes.fromhex('e402160203e40e160203')),
        (0x91,bytes.fromhex('0201166c6f7437705f66785f6f7065726174696f6e5f31315f20000000000f6c6f7437705f667831315f656e645fd000000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]


FX05_PUBLIC='lot7p_fx_operation_05_'
FX05_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 38, 'symbol': '_lot7p_fx_device', 'define': 'FX_DEVICE', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 60, 'symbol': 'lot7p_fx05_backend0_', 'define': 'FUNCTION_29B90', 'target_source': 'src/game/audio_backend_dispatch_29795.asm'}, {'kind': 'abs32', 'offset': 81, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 91, 'symbol': 'lot7p_fx05_backend2_', 'define': 'FUNCTION_289A8', 'target_source': 'src/game/audio_backend_query_28820.asm'}, {'kind': 'abs32', 'offset': 112, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'abs32', 'offset': 131, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}])
FX05_TEMPLATE=bytes.fromhex('0000000000000000000000000000000000000000000000000000000000000000565789c68b3d0000000031c083ff0777462eff24bd0000000089f0e80000000083f8ff7542b903000000b8feffffff890d000000005f5ec389f0e80000000083f8ff7523bb03000000b8feffffff891d000000005f5ec3ba02000000b8ffffffff8915000000005f5ec38bc0')

def fx05_record_shape():
    """Pin all 143 compiler bytes, both publics and 15 fixup roles."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('698f000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('105f6c6f7437705f66785f64657669636500146c6f7437705f667830355f6261636b656e64305f000f5f6c6f7437705f66785f6572726f7200146c6f7437705f667830355f6261636b656e64325f00')),
        (0xa1,bytes.fromhex('01000000003900000039000000580000007700000077000000870000003900000087000000565789c68b3d0000000031c083ff0777462eff24bd0000000089f0e80000000083f8ff7542b903000000b8feffffff890d000000005f5ec389f0e80000000083f8ff7523bb03000000b8feffffff891d000000005f5ec3ba02000000b8ffffffff8915000000005f5ec38bc031c0c3')),
        (0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e426160201e435140201a43c160202e451160203a45b160204e470160203e483160203')),
        (0x91,bytes.fromhex('0201166c6f7437705f66785f6f7065726174696f6e5f30355f20000000000f6c6f7437705f667830355f656e645f8c00000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]


FX04_PUBLIC='lot7p_fx_operation_04_'
FX04_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 4, 'symbol': 'lot7p_fx04_standard_backend_', 'define': 'TABLE_TARGET_1', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'abs32', 'offset': 8, 'symbol': 'lot7p_fx04_backend2_', 'define': 'TABLE_TARGET_2', 'target_source': 'src/game/audio_backend_query_28820.asm'}, {'kind': 'abs32', 'offset': 20, 'symbol': 'lot7p_fx04_backend5_', 'define': 'TABLE_TARGET_5', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'abs32', 'offset': 24, 'symbol': 'lot7p_fx04_standard_backend_', 'define': 'TABLE_TARGET_6', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'abs32', 'offset': 33, 'symbol': '_lot7p_fx_device', 'define': 'FX_DEVICE', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 51, 'symbol': 'lot7p_probe_optional_fx_', 'define': 'FUNCTION_27374', 'target_source': 'src/game/audio_backend_26954.asm'}, {'kind': 'rel32', 'offset': 59, 'symbol': 'lot7p_fx04_standard_backend_', 'define': 'FUNCTION_2A4FE', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'rel32', 'offset': 64, 'symbol': 'lot7p_fx04_optional_backend_', 'define': 'FUNCTION_270D4', 'target_source': 'src/game/audio_backend_26954.asm'}])
FX04_TEMPLATE=bytes.fromhex('0000000000000000000000000000000000000000000000000000000000000000a10000000083f80777202eff248500000000e80000000085c00f8400000000e900000000b8ff000000c331c0c38d4000')

def fx04_record_shape():
    """Pin all 86 compiler bytes, both publics and 13 fixup roles."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('6956000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('1c6c6f7437705f667830345f7374616e646172645f6261636b656e645f00146c6f7437705f667830345f6261636b656e64325f00146c6f7437705f667830345f6261636b656e64355f00105f6c6f7437705f66785f64657669636500186c6f7437705f70726f62655f6f7074696f6e616c5f66785f001c6c6f7437705f667830345f6f7074696f6e616c5f6261636b656e645f00')),
        (0xa1,bytes.fromhex('01000000003200000000000000000000004400000044000000000000000000000044000000a10000000083f80777202eff248500000000e80000000085c00f8400000000e900000000b8ff000000c331c0c38d4000b801000000c3')),
        (0x9d,bytes.fromhex('e400140201e404160201e408160202e40c140201e410140201e414160203e418160201e41c140201e421160204e42e140201a433160205a43b160201a440160206')),
        (0x91,bytes.fromhex('0201166c6f7437705f66785f6f7065726174696f6e5f30345f20000000000f6c6f7437705f667830345f656e645f5000000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]





class VoiceConfigFirstFragment(Mixed32Fragment):pass
class VoiceConfigSecondFragment(Mixed32Fragment):pass

VOICE_CONFIG_PUBLICS={'lot7p_voice_configure_first_': 'voice_support_35c70', 'lot7p_voice_configure_second_': 'voice_support_35c94'}
VOICE_CONFIG_FIRST_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 6, 'symbol': '_lot7p_voice_index_bytes', 'define': 'STATE_32EE', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm'}, {'kind': 'rel32', 'offset': 22, 'symbol': 'lot7p_configure_voice_channel_', 'define': 'FUNCTION_36B20', 'target_source': 'src/game/runtime_platform_36b20.asm'}])
VOICE_CONFIG_FIRST_TEMPLATE=bytes.fromhex('5589e55280b800000000007504b003eb0b89c231c0e80000000030c08d65fc5a5dc38bc0')

def voice_config_first_record_shape():
    """Pin both publics, the byte lookup, native call and unplaced framed companion."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('692d000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('185f6c6f7437705f766f6963655f696e6465785f6279746573001e6c6f7437705f636f6e6669677572655f766f6963655f6368616e6e656c5f00')),
        (0xa1,bytes.fromhex('01000000005589e55280b800000000007504b003eb0b89c231c0e80000000030c08d65fc5a5dc38bc05589e531c089ec5dc3')),
        (0x9d,bytes.fromhex('e406160201a416160202')),
        (0x91, b"\x02\x01" + named_record("lot7p_voice_configure_first_") + bytes(5) +
         named_record("lot7p_voice_configure_first_end_") + bytes((36, 0, 0, 0, 0))),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

VOICE_CONFIG_SECOND_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 6, 'symbol': '_lot7p_voice_index_bytes', 'define': 'STATE_32EE', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm'}, {'kind': 'rel32', 'offset': 25, 'symbol': 'lot7p_configure_voice_channel_', 'define': 'FUNCTION_36B20', 'target_source': 'src/game/runtime_platform_36b20.asm'}])
VOICE_CONFIG_SECOND_TEMPLATE=bytes.fromhex('5589e55280b800000000007504b003eb0e89c2b801000000e80000000030c08d65fc5a5dc38d4000')

def voice_config_second_record_shape():
    """Pin both publics, the byte lookup, native call and unplaced framed companion."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('6931000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('185f6c6f7437705f766f6963655f696e6465785f6279746573001e6c6f7437705f636f6e6669677572655f766f6963655f6368616e6e656c5f00')),
        (0xa1,bytes.fromhex('01000000005589e55280b800000000007504b003eb0e89c2b801000000e80000000030c08d65fc5a5dc38d40005589e531c089ec5dc3')),
        (0x9d,bytes.fromhex('e406160201a419160202')),
        (0x91, b"\x02\x01" + named_record("lot7p_voice_configure_second_") + bytes(5) +
         named_record("lot7p_voice_configure_second_end_") + bytes((40, 0, 0, 0, 0))),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

class StackDistanceFragment(Abs32Fragment):pass
class VoiceFlagFragment(Abs32Fragment):pass

RUNTIME_SMALL_PUBLICS={'lot7p_available_stack_bytes_': 'available_stack_bytes', 'lot7p_set_voice_runtime_flag_1_': 'voice_operation_30140'}
STACK_DISTANCE_BINDINGS=tuple(Abs32Binding(**b) for b in [{'offset': 4, 'symbol': '_lot7p_stack_bottom', 'define': 'STACK_BOTTOM', 'target_source': 'src/game/sound_driver_data.asm'}])
STACK_DISTANCE_TEMPLATE=bytes.fromhex('89e02b0500000000c3')

def stack_distance_record_shape():
    """Pin both publics, the complete compiler object and unplaced padding."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('690f000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('135f6c6f7437705f737461636b5f626f74746f6d00')),
        (0xa1,bytes.fromhex('010000000089e02b0500000000c38d400031c0c3')),
        (0x9d,bytes.fromhex('e404160201')),
        (0x91,bytes.fromhex('02011c6c6f7437705f617661696c61626c655f737461636b5f62797465735f0000000000196c6f7437705f737461636b5f64697374616e63655f656e645f0c00000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

VOICE_FLAG_BINDINGS=tuple(Abs32Binding(**b) for b in [{'offset': 6, 'symbol': '_lot7p_voice_runtime_flag_1', 'define': 'VOICE_RUNTIME_FLAG_1', 'target_source': 'src/game/initialize_voice_runtime.asm'}])
VOICE_FLAG_TEMPLATE=bytes.fromhex('5589e52418a20000000089ec5dc38bc0')

def voice_flag_record_shape():
    """Pin both publics, the complete compiler object and unplaced padding."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('6919000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('1b5f6c6f7437705f766f6963655f72756e74696d655f666c61675f3100')),
        (0xa1,bytes.fromhex('01000000005589e52418a20000000089ec5dc38bc05589e531c089ec5dc3')),
        (0x9d,bytes.fromhex('e406160201')),
        (0x91,bytes.fromhex('02011f6c6f7437705f7365745f766f6963655f72756e74696d655f666c61675f315f0000000000156c6f7437705f766f6963655f666c61675f656e645f1000000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

class VoiceResetFragment(Abs32Fragment):pass
class VoiceIncrementFragment(Abs32Fragment):pass

VOICE_CRITICAL_PUBLICS={'lot7p_reset_voice_critical_state_': 'reset', 'lot7p_increment_voice_critical_depth_': 'increment'}
VOICE_RESET_BINDINGS=tuple(Abs32Binding(**b) for b in [{'offset': 3, 'symbol': '_lot7p_voice_state', 'define': 'STATE_332C', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm'}, {'offset': 12, 'symbol': '_lot7p_voice_critical_depth', 'define': 'VOICE_CRITICAL_DEPTH', 'target_source': 'src/game/voice_support_35c03.asm'}])
VOICE_RESET_TEMPLATE=bytes.fromhex('66c70500000000000066c705000000000000c3')
VOICE_INCREMENT_BINDINGS=tuple(Abs32Binding(**b) for b in [{'offset': 3, 'symbol': '_lot7p_voice_critical_depth', 'define': 'VOICE_CRITICAL_DEPTH', 'target_source': 'src/game/voice_support_35c03.asm'}])
VOICE_INCREMENT_TEMPLATE=bytes.fromhex('66ff0500000000c3')

def voice_critical_record_shape():
    """Pin both procedures, their three operands and the unplaced alignment byte."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('691c000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('125f6c6f7437705f766f6963655f7374617465001b5f6c6f7437705f766f6963655f637269746963616c5f646570746800')),
        (0xa1,bytes.fromhex('010000000066c70500000000000066c705000000000000c39066ff0500000000c3')),
        (0x9d,bytes.fromhex('e403160201e40c160202e417160202')),
        (0x91,bytes.fromhex('0201216c6f7437705f72657365745f766f6963655f637269746963616c5f73746174655f0000000000256c6f7437705f696e6372656d656e745f766f6963655f637269746963616c5f64657074685f1400000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

FX09_PUBLIC='lot7p_fx_operation_09_'
FX09_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 38, 'symbol': '_lot7p_fx_device', 'define': 'FX_DEVICE', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 60, 'symbol': 'lot7p_fx09_backend0_', 'define': 'FUNCTION_29C68', 'target_source': 'src/game/audio_backend_dispatch_29795.asm'}, {'kind': 'abs32', 'offset': 80, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 90, 'symbol': 'lot7p_fx09_backend5_', 'define': 'FUNCTION_2AB24', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'rel32', 'offset': 107, 'symbol': 'lot7p_fx09_backend2_', 'define': 'FUNCTION_289A8', 'target_source': 'src/game/audio_backend_query_28820.asm'}, {'kind': 'abs32', 'offset': 127, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'abs32', 'offset': 146, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}])
FX09_TEMPLATE=bytes.fromhex('0000000000000000000000000000000000000000000000000000000000000000515689c18b350000000031c083fe0777552eff24b50000000089c8e80000000085c07452b903000000b8feffffff890d000000005e59c389c8e8000000005e59c3baff00000089c829dae80000000085c07423bb03000000b8feffffff891d000000005e59c3ba02000000b8ffffffff8915000000005e59c38d4000')

def fx09_record_shape():
    """Pin all 159 compiler bytes, both publics and 16 fixup roles."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('699f000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('105f6c6f7437705f66785f64657669636500146c6f7437705f667830395f6261636b656e64305f000f5f6c6f7437705f66785f6572726f7200146c6f7437705f667830395f6261636b656e64355f00146c6f7437705f667830395f6261636b656e64325f00')),
        (0xa1,bytes.fromhex('01000000003900000039000000610000008600000086000000570000003900000096000000515689c18b350000000031c083fe0777552eff24b50000000089c8e80000000085c07452b903000000b8feffffff890d000000005e59c389c8e8000000005e59c3baff00000089c829dae80000000085c07423bb03000000b8feffffff891d000000005e59c3ba02000000b8ffffffff8915000000005e59c38d400031c0c3')),
        (0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e426160201e435140201a43c160202e450160203a45a160204a46b160205e47f160203e492160203')),
        (0x91,bytes.fromhex('0201166c6f7437705f66785f6f7065726174696f6e5f30395f20000000000f6c6f7437705f667830395f656e645f9c00000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]


FX01_PUBLIC='lot7p_fx_operation_01_'
FX01_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 35, 'symbol': '_lot7p_fx_device', 'define': 'FX_DEVICE', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 55, 'symbol': 'lot7p_fx01_backend0_', 'define': 'FUNCTION_2A770', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'abs32', 'offset': 77, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 87, 'symbol': 'lot7p_fx01_backend5_', 'define': 'FUNCTION_2B1B0', 'target_source': 'src/game/audio_backend_dispatch_2ad20.asm'}, {'kind': 'rel32', 'offset': 97, 'symbol': 'lot7p_fx01_backend2_', 'define': 'FUNCTION_28CF0', 'target_source': 'src/game/audio_backend_query_28820.asm'}, {'kind': 'rel32', 'offset': 107, 'symbol': 'lot7p_fx01_backend7_', 'define': 'FUNCTION_2B4DC', 'target_source': 'src/game/audio_backend_query_2b1d0.asm'}, {'kind': 'abs32', 'offset': 118, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}])
FX01_TEMPLATE=bytes.fromhex('00000000000000000000000000000000000000000000000000000000000000005352a10000000031d283f80777462eff248500000000e80000000089c285c07442bb03000000baffffffff891d0000000089d05a5bc3e80000000089d05a5bc3e80000000089d05a5bc3e80000000089d05a5bc3c7050000000002000000baffffffff89d05a5bc3')

def fx01_record_shape():
    """Pin all 139 compiler bytes, both publics and 16 fixup roles."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('698b000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('105f6c6f7437705f66785f64657669636500146c6f7437705f667830315f6261636b656e64305f000f5f6c6f7437705f66785f6572726f7200146c6f7437705f667830315f6261636b656e64355f00146c6f7437705f667830315f6261636b656e64325f00146c6f7437705f667830315f6261636b656e64375f00')),
        (0xa1,bytes.fromhex('0100000000360000003600000060000000740000007400000056000000360000006a0000005352a10000000031d283f80777462eff248500000000e80000000089c285c07442bb03000000baffffffff891d0000000089d05a5bc3e80000000089d05a5bc3e80000000089d05a5bc3e80000000089d05a5bc3c7050000000002000000baffffffff89d05a5bc331c0c3')),
        (0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e423160201e432140201a437160202e44d160203a457160204a461160205a46b160206e476160203')),
        (0x91,bytes.fromhex('0201166c6f7437705f66785f6f7065726174696f6e5f30315f20000000000f6c6f7437705f667830315f656e645f8800000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

FX12_PUBLIC='lot7p_fx_operation_12_'
FX12_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 35, 'symbol': '_lot7p_fx_device', 'define': 'FX_DEVICE', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 53, 'symbol': 'lot7p_fx12_backend0_', 'define': 'FUNCTION_29940', 'target_source': 'src/game/audio_backend_dispatch_29795.asm'}, {'kind': 'abs32', 'offset': 73, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 81, 'symbol': 'lot7p_fx12_backend5_', 'define': 'FUNCTION_2A9E8', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'abs32', 'offset': 101, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'abs32', 'offset': 110, 'symbol': '_lot7p_fx_error', 'define': 'FX_ERROR', 'target_source': 'src/game/runtime_initialized_state.asm'}])
FX12_TEMPLATE=bytes.fromhex('00000000000000000000000000000000000000000000000000000000000000005351a10000000083f80777402eff248500000000e80000000085c07439b903000000b8feffffff890d00000000595bc3e80000000085c0741dbb01000000b8feffffff891d00000000595bc3c705000000000200000031c0595bc3')

def fx12_record_shape():
    """Pin all 127 compiler bytes, both publics, unplaced padding and fifteen fixups."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('697f000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('105f6c6f7437705f66785f64657669636500146c6f7437705f667831325f6261636b656e64305f000f5f6c6f7437705f66785f6572726f7200146c6f7437705f667831325f6261636b656e64355f00')),
        (0xa1,bytes.fromhex('01000000003400000034000000760000006c0000006c0000005000000034000000760000005351a10000000083f80777402eff248500000000e80000000085c07439b903000000b8feffffff890d00000000595bc3e80000000085c0741dbb01000000b8feffffff891d00000000595bc3c705000000000200000031c0595bc39031c0c3')),
        (0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e423160201e430140201a435160202e449160203a451160204e465160203e46e160203')),
        (0x91,bytes.fromhex('0201166c6f7437705f66785f6f7065726174696f6e5f31325f20000000000f6c6f7437705f667831325f656e645f7c00000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

FX10_PUBLIC='lot7p_fx_operation_10_'
FX10_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 35, 'symbol': '_lot7p_fx_device', 'define': 'FX_DEVICE', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 53, 'symbol': 'lot7p_fx10_backend0_', 'define': 'FUNCTION_29917', 'target_source': 'src/game/audio_backend_dispatch_29795.asm'}, {'kind': 'rel32', 'offset': 60, 'symbol': 'lot7p_fx10_backend5_', 'define': 'FUNCTION_2A974', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'rel32', 'offset': 67, 'symbol': 'lot7p_fx10_backend2_', 'define': 'FUNCTION_28C34', 'target_source': 'src/game/audio_backend_query_28820.asm'}, {'kind': 'rel32', 'offset': 74, 'symbol': 'lot7p_fx10_backend7_', 'define': 'FUNCTION_2B41C', 'target_source': 'src/game/audio_backend_query_2b1d0.asm'}])
FX10_TEMPLATE=bytes.fromhex('0000000000000000000000000000000000000000000000000000000000000000528b150000000083fa0777242eff249500000000e8000000005ac3e8000000005ac3e8000000005ac3e8000000005ac331c05ac3')

def fx10_record_shape():
    """Pin all 87 compiler bytes, both publics and all fourteen fixup roles."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('6957000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('105f6c6f7437705f66785f64657669636500146c6f7437705f667831305f6261636b656e64305f00146c6f7437705f667831305f6261636b656e64355f00146c6f7437705f667831305f6261636b656e64325f00146c6f7437705f667831305f6261636b656e64375f00')),
        (0xa1,bytes.fromhex('010000000034000000340000004200000050000000500000003b0000003400000049000000528b150000000083fa0777242eff249500000000e8000000005ac3e8000000005ac3e8000000005ac3e8000000005ac331c05ac331c0c3')),
        (0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e423160201e430140201a435160202a43c160203a443160204a44a160205')),
        (0x91,bytes.fromhex('0201166c6f7437705f66785f6f7065726174696f6e5f31305f20000000000f6c6f7437705f667831305f656e645f5400000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

FX03_PUBLIC='lot7p_fx_operation_03_'
FX03_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 36, 'symbol': '_lot7p_fx_device', 'define': 'FX_DEVICE', 'target_source': 'src/game/runtime_initialized_state.asm'}, {'kind': 'rel32', 'offset': 54, 'symbol': 'lot7p_probe_optional_fx_', 'define': 'FUNCTION_27374', 'target_source': 'src/game/audio_backend_26954.asm'}, {'kind': 'rel32', 'offset': 65, 'symbol': 'lot7p_fx03_backend0_', 'define': 'FUNCTION_27178', 'target_source': 'src/game/audio_backend_26954.asm'}, {'kind': 'rel32', 'offset': 74, 'symbol': 'lot7p_fx03_backend1_', 'define': 'FUNCTION_2A4C8', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}, {'kind': 'rel32', 'offset': 83, 'symbol': 'lot7p_fx03_backend2_', 'define': 'FUNCTION_28A68', 'target_source': 'src/game/audio_backend_query_28820.asm'}, {'kind': 'rel32', 'offset': 92, 'symbol': 'lot7p_fx03_backend5_', 'define': 'FUNCTION_2ABD0', 'target_source': 'src/game/audio_backend_dispatch_29ebd.asm'}])
FX03_TEMPLATE=bytes.fromhex('00000000000000000000000000000000000000000000000000000000000000005289c2a10000000083f80777332eff248500000000e80000000085c0740989d0e8000000005ac389d0e8000000005ac389d0e8000000005ac389d0e8000000005ac38bc0')

def fx03_record_shape():
    """Pin all 103 compiler bytes, both publics and all fifteen fixup roles."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('6967000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('105f6c6f7437705f66785f64657669636500186c6f7437705f70726f62655f6f7074696f6e616c5f66785f00146c6f7437705f667830335f6261636b656e64305f00146c6f7437705f667830335f6261636b656e64315f00146c6f7437705f667830335f6261636b656e64325f00146c6f7437705f667830335f6261636b656e64355f00')),
        (0xa1,bytes.fromhex('010000000035000000470000005000000060000000600000005900000047000000600000005289c2a10000000083f80777332eff248500000000e80000000085c0740989d0e8000000005ac389d0e8000000005ac389d0e8000000005ac389d0e8000000005ac38bc031c0c3')),
        (0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e424160201e431140201a436160202a441160203a44a160204a453160205a45c160206')),
        (0x91,bytes.fromhex('0201166c6f7437705f66785f6f7065726174696f6e5f30335f20000000000f6c6f7437705f667830335f656e645f6400000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

HEAP_GROWTH_PUBLIC='lot7p_initialize_heap_growth_'
HEAP_GROWTH_BINDING=Abs32Binding(**{'offset': 2, 'symbol': '_lot7p_heap_grow_size', 'define': 'HEAP_GROW_SIZE', 'target_source': 'src/game/runtime_file_and_opl_data.asm'})
HEAP_GROWTH_TEMPLATE=bytes.fromhex('c7050000000000800000c3')

def heap_growth_record_shape():
    """Pin the complete eleven-byte initializer module and its sole DATA operand."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('690b000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('155f6c6f7437705f686561705f67726f775f73697a6500')),
        (0xa1,bytes.fromhex('0100000000c7050000000000800000c3')),
        (0x9d,bytes.fromhex('e402160201')),
        (0x91,bytes.fromhex('02011d6c6f7437705f696e697469616c697a655f686561705f67726f7774685f0000000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

MUSIC_REGISTER_PUBLIC='lot7p_register_music_callback_'
MUSIC_REGISTER_BINDINGS = (
    Mixed32Binding("abs32", 10, GF1_VIBRATO_TICK, "CODE_31F4C", "src/game/music_operation_31f4c.asm"),
    Mixed32Binding("rel32", 15, GF1_TIMER_ON2, "FUNCTION_37184", "src/game/runtime_platform_37184.asm"),
)
MUSIC_REGISTER_TEMPLATE=bytes.fromhex('5589e552babb000000b800000000e8000000008d65fc5a5dc38d4000')

def music_register_record_shape():
    """Pin the complete framed module, including its nine-byte companion."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('6925000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c, named_record(GF1_VIBRATO_TICK) + b"\0" + named_record(GF1_TIMER_ON2) + b"\0"),
        (0xa1,bytes.fromhex('01000000005589e552babb000000b800000000e8000000008d65fc5a5dc38d40005589e531c089ec5dc3')),
        (0x9d,bytes.fromhex('e40a160201a40f160202')),
        (0x91,bytes.fromhex('02011e6c6f7437705f72656769737465725f6d757369635f63616c6c6261636b5f0000000000196c6f7437705f6d757369635f72656769737465725f656e645f1c00000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

MUSIC_CONFIG1_PUBLIC='lot7p_configure_music_callbacks_1_'
MUSIC_CONFIG1_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'rel32', 'offset': 6, 'symbol': 'lot7p_probe_music_backend_1_', 'define': 'FUNCTION_2DAE8', 'target_source': 'src/game/audio_library_2da30.asm'}, {'kind': 'abs32', 'offset': 28, 'symbol': '_lot7p_music_error', 'define': 'MUSIC_ERROR', 'target_source': 'src/game/start_music_fade.asm'}, {'kind': 'abs32', 'offset': 36, 'symbol': 'lot7p_music1_slot0_', 'define': 'CODE_2DB28', 'target_source': 'src/game/audio_library_2da30.asm'}, {'kind': 'abs32', 'offset': 43, 'symbol': 'lot7p_music1_slot1_', 'define': 'CODE_2DB40', 'target_source': 'src/game/audio_library_2da30.asm'}, {'kind': 'abs32', 'offset': 50, 'symbol': 'lot7p_music1_slot2_', 'define': 'CODE_2DB54', 'target_source': 'src/game/audio_library_2da30.asm'}, {'kind': 'abs32', 'offset': 57, 'symbol': 'lot7p_music1_slot3_', 'define': 'CODE_2DB68', 'target_source': 'src/game/audio_library_2da30.asm'}, {'kind': 'abs32', 'offset': 64, 'symbol': 'lot7p_music1_slot4_', 'define': 'CODE_2DB7C', 'target_source': 'src/game/audio_library_2da30.asm'}, {'kind': 'abs32', 'offset': 71, 'symbol': 'lot7p_music1_slot5_', 'define': 'CODE_2DB88', 'target_source': 'src/game/audio_library_2da30.asm'}, {'kind': 'abs32', 'offset': 78, 'symbol': 'lot7p_music1_slot6_', 'define': 'CODE_2DB94', 'target_source': 'src/game/audio_library_2da30.asm'}, {'kind': 'rel32', 'offset': 100, 'symbol': 'lot7p_probe_optional_music_', 'define': 'FUNCTION_27374', 'target_source': 'src/game/audio_backend_26954.asm'}, {'kind': 'rel32', 'offset': 109, 'symbol': 'lot7p_initialize_optional_music_', 'define': 'FUNCTION_274DC', 'target_source': 'src/game/audio_backend_26954.asm'}, {'kind': 'abs32', 'offset': 116, 'symbol': 'lot7p_music_optional_slot9_', 'define': 'CODE_272C8', 'target_source': 'src/game/audio_backend_26954.asm'}, {'kind': 'abs32', 'offset': 123, 'symbol': 'lot7p_music_optional_slot10_', 'define': 'CODE_27224', 'target_source': 'src/game/audio_backend_26954.asm'}, {'kind': 'rel32', 'offset': 130, 'symbol': 'lot7p_install_music_configuration_', 'define': 'FUNCTION_2BB58', 'target_source': 'src/game/audio_backend_dispatch_2b608.asm'}, {'kind': 'abs32', 'offset': 150, 'symbol': '_lot7p_music_error', 'define': 'MUSIC_ERROR', 'target_source': 'src/game/start_music_fade.asm'}])
MUSIC_CONFIG1_TEMPLATE=bytes.fromhex('5189c189d8e80000000031db85c07412bb01000000b8ffffffff891d0000000059c3c70200000000c7420400000000c7420800000000c7420c00000000c7421000000000c7421400000000c7421800000000895a1c895a20895a24895a2883f904751ce80000000085c07413e800000000c7422400000000c742280000000089d0e80000000085c07410ba01000000bbffffffff89150000000089d859c38bc0')

def music_config1_record_shape():
    """Pin the optional installer module, two publics and unplaced companion."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e9000000000d433a5c6d757369636366672e68')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('69a3000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('1c6c6f7437705f70726f62655f6d757369635f6261636b656e645f315f00125f6c6f7437705f6d757369635f6572726f7200136c6f7437705f6d75736963315f736c6f74305f00136c6f7437705f6d75736963315f736c6f74315f00136c6f7437705f6d75736963315f736c6f74325f00136c6f7437705f6d75736963315f736c6f74335f00136c6f7437705f6d75736963315f736c6f74345f00136c6f7437705f6d75736963315f736c6f74355f00136c6f7437705f6d75736963315f736c6f74365f00')),
        (0xa1,bytes.fromhex('01000000005189c189d8e80000000031db85c07412bb01000000b8ffffffff891d0000000059c3c70200000000c7420400000000c7420800000000c7420c00000000c7421000000000c7421400000000c7421800000000')),
        (0x9d,bytes.fromhex('a406160201e41c160202e424160203e42b160204e432160205e439160206e440160207e447160208e44e160209')),
        (0x8c,bytes.fromhex('1b6c6f7437705f70726f62655f6f7074696f6e616c5f6d757369635f00206c6f7437705f696e697469616c697a655f6f7074696f6e616c5f6d757369635f001b6c6f7437705f6d757369635f6f7074696f6e616c5f736c6f74395f001c6c6f7437705f6d757369635f6f7074696f6e616c5f736c6f7431305f00226c6f7437705f696e7374616c6c5f6d757369635f636f6e66696775726174696f6e5f00')),
        (0xa1,bytes.fromhex('0152000000895a1c895a20895a24895a2883f904751ce80000000085c07413e800000000c7422400000000c742280000000089d0e80000000085c07410ba01000000bbffffffff89150000000089d859c38bc031c0c3')),
        (0x9d,bytes.fromhex('a41216020aa41b16020be42216020ce42916020da43016020ee444160202')),
        (0x91,bytes.fromhex('0201226c6f7437705f636f6e6669677572655f6d757369635f63616c6c6261636b735f315f0000000000186c6f7437705f6d757369635f636f6e666967315f656e645fa000000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

MUSIC_CONFIG2_PUBLIC='lot7p_configure_music_callbacks_2_'
MUSIC_CONFIG2_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'rel32', 'offset': 5, 'symbol': 'lot7p_probe_music_backend_2_', 'define': 'FUNCTION_2D8E4', 'target_source': 'src/game/audio_backend_query_2d180.asm'}, {'kind': 'abs32', 'offset': 27, 'symbol': '_lot7p_music_error', 'define': 'MUSIC_ERROR', 'target_source': 'src/game/start_music_fade.asm'}, {'kind': 'abs32', 'offset': 36, 'symbol': 'lot7p_music2_slot0_', 'define': 'CODE_2D76C', 'target_source': 'src/game/audio_backend_query_2d180.asm'}, {'kind': 'abs32', 'offset': 43, 'symbol': 'lot7p_music2_slot1_', 'define': 'CODE_2D710', 'target_source': 'src/game/audio_backend_query_2d180.asm'}, {'kind': 'abs32', 'offset': 50, 'symbol': 'lot7p_music2_slot3_', 'define': 'CODE_2D77C', 'target_source': 'src/game/audio_backend_query_2d180.asm'}, {'kind': 'abs32', 'offset': 57, 'symbol': 'lot7p_music2_slot4_', 'define': 'CODE_2D6D4', 'target_source': 'src/game/audio_backend_query_2d180.asm'}, {'kind': 'abs32', 'offset': 64, 'symbol': 'lot7p_music2_slot6_', 'define': 'CODE_2D784', 'target_source': 'src/game/audio_backend_query_2d180.asm'}, {'kind': 'abs32', 'offset': 71, 'symbol': 'lot7p_music2_slot9_', 'define': 'CODE_2D7A4', 'target_source': 'src/game/audio_backend_query_2d180.asm'}, {'kind': 'abs32', 'offset': 78, 'symbol': 'lot7p_music2_slot10_', 'define': 'CODE_2D7CC', 'target_source': 'src/game/audio_backend_query_2d180.asm'}, {'kind': 'rel32', 'offset': 97, 'symbol': 'lot7p_install_music_configuration_', 'define': 'FUNCTION_2BB58', 'target_source': 'src/game/audio_backend_dispatch_2b608.asm'}, {'kind': 'abs32', 'offset': 117, 'symbol': '_lot7p_music_error', 'define': 'MUSIC_ERROR', 'target_source': 'src/game/start_music_fade.asm'}])
MUSIC_CONFIG2_TEMPLATE=bytes.fromhex('535289c2e80000000031db85c07413bb01000000b8ffffffff891d000000005a5bc3c70200000000c7420400000000c7420c00000000c7421000000000c7421800000000c7422400000000c7422800000000895a08895a14895a1c89d0895a20e80000000085c07410ba01000000bbffffffff89150000000089d85a5bc38bc0')

def music_config2_record_shape():
    """Pin both LEDATA chunks, both publics, all eleven fixups and companion."""
    return [
        (0x80,bytes.fromhex('09433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80aa4f53323230')),
        (0x88,bytes.fromhex('809b33664f70')),
        (0x88,bytes.fromhex('80fe44010043')),
        (0x88,bytes.fromhex('80e9000000000d433a5c6d757369636366672e68')),
        (0x88,bytes.fromhex('80e90000000009433a5c4c4541462e43')),
        (0x88,bytes.fromhex('80e9')),
        (0x96,bytes.fromhex('0004434f444504444154410342535304464c4154064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('6983000000070201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a9000000000a0301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000b0401')),
        (0x9a,bytes.fromhex('06ff02ff03ff04ff05')),
        (0x9a,bytes.fromhex('05')),
        (0x8c,bytes.fromhex('1c6c6f7437705f70726f62655f6d757369635f6261636b656e645f325f00125f6c6f7437705f6d757369635f6572726f7200136c6f7437705f6d75736963325f736c6f74305f00136c6f7437705f6d75736963325f736c6f74315f00136c6f7437705f6d75736963325f736c6f74335f00136c6f7437705f6d75736963325f736c6f74345f00136c6f7437705f6d75736963325f736c6f74365f00136c6f7437705f6d75736963325f736c6f74395f00146c6f7437705f6d75736963325f736c6f7431305f00')),
        (0xa1,bytes.fromhex('0100000000535289c2e80000000031db85c07413bb01000000b8ffffffff891d000000005a5bc3c70200000000c7420400000000c7420c00000000c7421000000000c7421800000000c7422400000000c7422800000000')),
        (0x9d,bytes.fromhex('a405160201e41b160202e424160203e42b160204e432160205e439160206e440160207e447160208e44e160209')),
        (0x8c,bytes.fromhex('226c6f7437705f696e7374616c6c5f6d757369635f636f6e66696775726174696f6e5f00')),
        (0xa1,bytes.fromhex('0152000000895a08895a14895a1c89d0895a20e80000000085c07410ba01000000bbffffffff89150000000089d85a5bc38bc031c0c3')),
        (0x9d,bytes.fromhex('a40f16020ae423160202')),
        (0x91,bytes.fromhex('0201226c6f7437705f636f6e6669677572655f6d757369635f63616c6c6261636b735f325f0000000000186c6f7437705f6d757369635f636f6e666967325f656e645f8000000000')),
        (0x88,bytes.fromhex('809f6d61746833383772')),
        (0x88,bytes.fromhex('809f656d75333837')),
        (0x8a,bytes.fromhex('00')),
    ]

DISPATCH_ERROR_PUBLIC='lot7p_music_dispatch_error_message_'
DISPATCH_ERROR_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 49, 'symbol': '_lot7p_music_error', 'define': 'MUSIC_ERROR', 'target_source': 'src/game/start_music_fade.asm'}, {'kind': 'abs32', 'offset': 70, 'symbol': '_lot7p_dispatch_error_ok', 'define': 'MUSIC_OK_MESSAGE', 'target_source': 'src/game/shared_data.asm'}, {'kind': 'abs32', 'offset': 76, 'symbol': '_lot7p_dispatch_error_driver', 'define': 'MUSIC_DRIVER_ERROR_MESSAGE', 'target_source': 'src/game/shared_data.asm'}, {'kind': 'abs32', 'offset': 82, 'symbol': '_lot7p_dispatch_error_device', 'define': 'INVALID_MUSIC_DEVICE_MESSAGE', 'target_source': 'src/game/shared_data.asm'}, {'kind': 'abs32', 'offset': 88, 'symbol': '_lot7p_dispatch_error_file', 'define': 'INVALID_MUSIC_FILE_MESSAGE', 'target_source': 'src/game/shared_data.asm'}, {'kind': 'abs32', 'offset': 94, 'symbol': '_lot7p_dispatch_error_4', 'define': 'MUSIC_ERROR_MESSAGE_4', 'target_source': 'src/game/shared_data.asm'}, {'kind': 'abs32', 'offset': 100, 'symbol': '_lot7p_dispatch_error_5', 'define': 'MUSIC_ERROR_MESSAGE_5', 'target_source': 'src/game/shared_data.asm'}, {'kind': 'abs32', 'offset': 106, 'symbol': '_lot7p_dispatch_error_unknown', 'define': 'UNKNOWN_MUSIC_ERROR_MESSAGE', 'target_source': 'src/game/shared_data.asm'}])
DISPATCH_ERROR_OBJECT_CODE=bytes.fromhex('3000000030000000450000004b00000051000000570000005d0000006300000083c00283f80777412eff248500000000a10000000083c00283f807772c2eff248500000000b800000000c3b800000000c3b800000000c3b800000000c3b800000000c3b800000000c3b800000000c39031c0c3')
DISPATCH_ERROR_TEMPLATE=bytes.fromhex('000000000000000000000000000000000000000000000000000000000000000083c00283f80777412eff248500000000a10000000083c00283f807772c2eff248500000000b800000000c3b800000000c3b800000000c3b800000000c3b800000000c3b800000000c3b800000000c390')

def dispatch_error_record_shape():
    """Pin both CODE chunks, both publics and all eighteen relocation roles."""
    shape=fade_record_shape(DISPATCH_ERROR_PUBLIC,DISPATCH_ERROR_BINDINGS[0].symbol)
    shape[8]=(0x99,bytes.fromhex('6973000000070201'))
    shape[20]=(0x8c,b''.join(bytes([len(b.symbol)])+b.symbol.encode('ascii')+b'\0' for b in DISPATCH_ERROR_BINDINGS))
    shape[21]=(0xa1,b'\1'+bytes(4)+DISPATCH_ERROR_OBJECT_CODE[:110])
    shape[22]=(0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e42c140201e431160201e441140201e446160202e44c160203e452160204e458160205e45e160206e464160207e46a160208'))
    public=DISPATCH_ERROR_PUBLIC.encode('ascii');end=b'lot7p_dispatch_error_end_'
    shape[23]=(0x91,b'\2\1'+bytes([len(public)])+public+(32).to_bytes(4,'little')+b'\0'+bytes([len(end)])+end+(112).to_bytes(4,'little')+b'\0')
    shape.insert(23,(0xa1,b'\1'+(110).to_bytes(4,'little')+DISPATCH_ERROR_OBJECT_CODE[110:]))
    return shape


SELECT_MUSIC_PUBLIC='lot7p_select_music_device_'
SELECT_MUSIC_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 36, 'symbol': '_lot7p_music_device', 'define': 'MUSIC_DEVICE', 'target_source': 'src/game/set_music_control.asm'}, {'kind': 'abs32', 'offset': 54, 'symbol': '_lot7p_music_configuration', 'define': 'MUSIC_CONFIGURATION', 'target_source': 'src/game/start_music_fade.asm'}, {'kind': 'rel32', 'offset': 59, 'symbol': 'lot7p_configure_music_callbacks_0_', 'define': 'FUNCTION_247BC', 'target_source': 'src/game/configure_music_callbacks_0.asm'}, {'kind': 'abs32', 'offset': 66, 'symbol': '_lot7p_music_configuration', 'define': 'MUSIC_CONFIGURATION', 'target_source': 'src/game/start_music_fade.asm'}, {'kind': 'rel32', 'offset': 71, 'symbol': 'lot7p_configure_music_callbacks_1_', 'define': 'FUNCTION_24870', 'target_source': 'src/game/configure_music_callbacks_1.asm'}, {'kind': 'abs32', 'offset': 78, 'symbol': '_lot7p_music_configuration', 'define': 'MUSIC_CONFIGURATION', 'target_source': 'src/game/start_music_fade.asm'}, {'kind': 'rel32', 'offset': 83, 'symbol': 'lot7p_configure_music_callbacks_2_', 'define': 'FUNCTION_24910', 'target_source': 'src/game/configure_music_callbacks_2.asm'}, {'kind': 'abs32', 'offset': 101, 'symbol': '_lot7p_music_error', 'define': 'MUSIC_ERROR', 'target_source': 'src/game/start_music_fade.asm'}])
SELECT_MUSIC_OBJECT_CODE=bytes.fromhex('35000000350000003500000041000000410000004d00000059000000590000005389d3a30000000083f807772c2eff248500000000ba00000000e8000000005bc3ba00000000e8000000005bc3b800000000e8000000005bc3ba02000000b8ffffffff8915000000005bc39031c0c3')
SELECT_MUSIC_TEMPLATE=bytes.fromhex('00000000000000000000000000000000000000000000000000000000000000005389d3a30000000083f807772c2eff248500000000ba00000000e8000000005bc3ba00000000e8000000005bc3b800000000e8000000005bc3ba02000000b8ffffffff8915000000005bc390')

def select_music_record_shape():
    """Close 111 compiler bytes, both publics and seventeen fixup roles."""
    shape=fade_record_shape(SELECT_MUSIC_PUBLIC,SELECT_MUSIC_BINDINGS[0].symbol)
    shape[8]=(0x99,bytes.fromhex('696f000000070201'))
    externals=[SELECT_MUSIC_BINDINGS[i].symbol for i in (0,1,2,4,6,7)]
    shape[20]=(0x8c,b''.join(bytes([len(s)])+s.encode('ascii')+b'\0' for s in externals))
    shape[21]=(0xa1,b'\1'+bytes(4)+SELECT_MUSIC_OBJECT_CODE)
    shape[22]=(0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e424160201e431140201e436160202a43b160203e442160202a447160204e44e160202a453160205e465160206'))
    public=SELECT_MUSIC_PUBLIC.encode('ascii');end=b'lot7p_select_music_end_'
    shape[23]=(0x91,b'\2\1'+bytes([len(public)])+public+(32).to_bytes(4,'little')+b'\0'+bytes([len(end)])+end+(108).to_bytes(4,'little')+b'\0')
    shape.insert(4,(0x88,bytes.fromhex('80e9000000000d433a5c6d757369636366672e68')))
    return shape


MUSIC_OPERATION04_PUBLIC='lot7p_music_operation_04_'
MUSIC_OPERATION04_BINDINGS=tuple(Mixed32Binding(**b) for b in [{'kind': 'abs32', 'offset': 36, 'symbol': '_lot7p_music_device', 'define': 'MUSIC_DEVICE', 'target_source': 'src/game/set_music_control.asm'}, {'kind': 'rel32', 'offset': 54, 'symbol': 'lot7p_backend_stop_loop_state_', 'define': 'FUNCTION_2BB60', 'target_source': 'src/game/audio_backend_dispatch_2b608.asm'}, {'kind': 'rel32', 'offset': 61, 'symbol': 'lot7p_backend_music_operation_04_', 'define': 'FUNCTION_2BBB8', 'target_source': 'src/game/audio_backend_dispatch_2b608.asm'}, {'kind': 'abs32', 'offset': 81, 'symbol': '_lot7p_music_error', 'define': 'MUSIC_ERROR', 'target_source': 'src/game/start_music_fade.asm'}, {'kind': 'abs32', 'offset': 99, 'symbol': '_lot7p_music_error', 'define': 'MUSIC_ERROR', 'target_source': 'src/game/start_music_fade.asm'}])
MUSIC_OPERATION04_OBJECT_CODE=bytes.fromhex('35000000350000003500000035000000350000003500000057000000570000005389c3a10000000083f807772a2eff248500000000e80000000089d8e80000000085c07422bb03000000b8feffffff891d000000005bc3ba02000000b8feffffff8915000000005bc38d400031c0c3')
MUSIC_OPERATION04_TEMPLATE=bytes.fromhex('00000000000000000000000000000000000000000000000000000000000000005389c3a10000000083f807772a2eff248500000000e80000000089d8e80000000085c07422bb03000000b8feffffff891d000000005bc3ba02000000b8feffffff8915000000005bc38d4000')

def music_operation04_record_shape():
    """Pin all 111 compiler bytes, both publics and all fourteen fixup roles."""
    shape=fade_record_shape(MUSIC_OPERATION04_PUBLIC,MUSIC_OPERATION04_BINDINGS[0].symbol)
    shape[8]=(0x99,bytes.fromhex('696f000000070201'))
    externals=(MUSIC_OPERATION04_BINDINGS[0].symbol,MUSIC_OPERATION04_BINDINGS[1].symbol,
               MUSIC_OPERATION04_BINDINGS[2].symbol,MUSIC_OPERATION04_BINDINGS[3].symbol)
    shape[20]=(0x8c,b''.join(bytes([len(s)])+s.encode('ascii')+b'\0' for s in externals))
    shape[21]=(0xa1,b'\1'+bytes(4)+MUSIC_OPERATION04_OBJECT_CODE)
    shape[22]=(0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e410140201e414140201e418140201e41c140201e424160201e431140201a436160202a43d160203e451160204e463160204'))
    public=MUSIC_OPERATION04_PUBLIC.encode('ascii');end=b'lot7p_music_dispatch_end_'
    shape[23]=(0x91,b'\2\1'+bytes([len(public)])+public+(32).to_bytes(4,'little')+b'\0'+bytes([len(end)])+end+(108).to_bytes(4,'little')+b'\0')
    return shape


DMA_ERROR_PUBLIC='lot7p_dma_error_message_'
DMA_ERROR_BINDINGS=tuple(Mixed32Binding('abs32',site,symbol,define,source) for site,symbol,define,source in (
    (31,'_lot7p_dma_error','DMA_ERROR','src/game/runtime_file_and_opl_data.asm'),
    (50,'_lot7p_dma_ok_message','DMA_OK_MESSAGE','src/game/shared_data.asm'),
    (56,'_lot7p_dma_invalid_channel_message','DMA_INVALID_CHANNEL_MESSAGE','src/game/shared_data.asm'),
    (62,'_lot7p_dma_reserved_channel_message','DMA_RESERVED_CHANNEL_MESSAGE','src/game/shared_data.asm'),
    (68,'_lot7p_dma_unknown_error_message','DMA_UNKNOWN_ERROR_MESSAGE','src/game/shared_data.asm'),
))
DMA_ERROR_OBJECT_CODE=bytes.fromhex('1e00000031000000370000003d0000004083f803772d2eff248500000000a1000000004083f803771a2eff248500000000b800000000c3b800000000c3b800000000c3b800000000c38d400031c0c3')
_dma_error_template=bytearray(DMA_ERROR_OBJECT_CODE[:76])
for _site,_delta in DmaErrorFragment.internal_targets:_dma_error_template[_site:_site+4]=bytes(4)
DMA_ERROR_TEMPLATE=bytes(_dma_error_template)
del _dma_error_template,_site,_delta

def music_error_record_shape():
    shape=fade_record_shape(MUSIC_ERROR_PUBLIC,MUSIC_ERROR_BINDINGS[0].symbol)
    shape[8]=(0x99,bytes.fromhex('6921010000070201'))
    code=bytearray(MUSIC_ERROR_TEMPLATE)
    for site,delta in MusicErrorFragment.internal_targets:code[site:site+4]=delta.to_bytes(4,'little')
    code+=bytes.fromhex('8d40005589e531c089ec5dc3')
    records=shape[:20]
    groups=((0,156,0,7),(156,54,7,13),(210,54,13,19),(264,25,19,20))
    for start,size,first,last in groups:
        records.append((0x8c,b''.join(bytes([len(b.symbol)])+b.symbol.encode('ascii')+b'\0' for b in MUSIC_ERROR_BINDINGS[first:last])))
        records.append((0xa1,b'\1'+start.to_bytes(4,'little')+code[start:start+size]))
        fixes=b''.join(bytes([0xe4,site-start,0x14,2,1]) for site,_ in MusicErrorFragment.internal_targets if start<=site<start+size)
        fixes+=b''.join(bytes([0xe4,b.offset-start,0x16,2,i+1]) for i,b in enumerate(MUSIC_ERROR_BINDINGS) if start<=b.offset<start+size)
        records.append((0x9d,fixes))
    name=MUSIC_ERROR_PUBLIC.encode('ascii');end=b'lot7p_music_error_end_'
    records.append((0x91,b'\2\1'+bytes([len(name)])+name+(76).to_bytes(4,'little')+b'\0'+bytes([len(end)])+end+(280).to_bytes(4,'little')+b'\0'))
    return records+shape[24:]


def dma_error_record_shape():
    shape=fade_record_shape(DMA_ERROR_PUBLIC,DMA_ERROR_BINDINGS[0].symbol)
    shape[8]=(0x99,bytes.fromhex('694f000000070201'))
    shape[20]=(0x8c,b''.join(bytes([len(b.symbol)])+b.symbol.encode('ascii')+b'\0' for b in DMA_ERROR_BINDINGS))
    shape[21]=(0xa1,b'\1'+bytes(4)+DMA_ERROR_OBJECT_CODE)
    shape[22]=(0x9d,bytes.fromhex('e400140201e404140201e408140201e40c140201e41a140201e41f160201e42d140201e432160202e438160203e43e160204e444160205'))
    name=b'lot7p_dma_error_end_'
    raw=DMA_ERROR_PUBLIC.encode('ascii')
    shape[23]=(0x91,b'\2\1'+bytes([len(raw)])+raw+(16).to_bytes(4,'little')+b'\0'+bytes([len(name)])+name+(76).to_bytes(4,'little')+b'\0')
    return shape

DMA_VALIDATE_PUBLIC='lot7p_dma_validate_channel_'
DMA_VALIDATE_TEMPLATE=bytes.fromhex('535231d231db85c07c0583f8077e07bb01000000eb11c1e00583b80000000000750abb02000000baffffffff891d0000000089d05a5bc390')
DMA_VALIDATE_BINDINGS=(
    Mixed32Binding(**{'kind': 'abs32', 'offset': 27, 'symbol': '_lot7p_dma_channels', 'define': 'DMA_CHANNELS', 'target_source': 'src/game/dma_channel_descriptors.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 46, 'symbol': '_lot7p_dma_error', 'define': 'DMA_ERROR', 'target_source': 'src/game/runtime_file_and_opl_data.asm'}),
)

DMA_PORT_UNITS = {
    "dma_program_transfer": (
        "lot7p_dma_program_transfer_",
        (Mixed32Binding("rel32", 12, DMA_VALIDATE_PUBLIC, "DMA_VALIDATE_CHANNEL", "src/game/dma_validate_channel.asm"),
         replace(DMA_VALIDATE_BINDINGS[0], offset=42)),
        "8f55c388e532e299fe144f96db0342eec3a2e4b307a4cc1520b65fa740b05e1e", 216),
    "dma_current_address": (
        "lot7p_dma_current_address_",
        (Mixed32Binding("rel32", 6, DMA_VALIDATE_PUBLIC, "DMA_VALIDATE_CHANNEL", "src/game/dma_validate_channel.asm"),
         replace(DMA_VALIDATE_BINDINGS[0], offset=21)),
        "3b91d836b152bed3625771acfa553875f0fe3cb1563af573208ac6429c1c1d7b", 92),
    "dma_remaining_count": (
        "lot7p_dma_remaining_count_",
        (replace(DMA_VALIDATE_BINDINGS[0], offset=34), replace(DMA_VALIDATE_BINDINGS[0], offset=51),
         replace(DMA_VALIDATE_BINDINGS[1], offset=97)),
        "e8af96f2098de98658829c41f04b68f97673f1c38d7c90f017b350e0dfe5284f", 107),
}


def dma_port_records(code):
    publics, bindings = [], []
    start = 0
    for symbol, operands, _, size in DMA_PORT_UNITS.values():
        publics.append((symbol, start))
        bindings.extend(replace(b, offset=start+b.offset) for b in operands)
        start += size
    return framed_external_records(publics[0][0], code, bindings, None, (b"C:\\LEAF.C",),
                                   (172, 347), exports=publics[1:])


def extract_dma_port(blob, symbol, bindings):
    records = read_legacy_flat_records(blob, (b"C:\\LEAF.C",))
    code = b"".join(d[5:] for t, d in records if t == 0xa1 and d[:1] == b"\1")
    if len(code) != 415 or records != dma_port_records(code):
        raise ValueError("Wrong DMA port module or relocation records")
    selected = None
    start = 0
    for public, operands, digest, size in DMA_PORT_UNITS.values():
        part = code[start:start+size]
        if sha256(part).hexdigest() != digest:
            raise ValueError("Wrong DMA port function")
        if public == symbol and operands == bindings:
            selected = Mixed32Fragment(part, bindings)
        start += size
    if selected is None:
        raise ValueError("Wrong DMA port public or bindings")
    return selected


def dma_validate_record_shape():
    shape=fade_record_shape(DMA_VALIDATE_PUBLIC,DMA_VALIDATE_BINDINGS[0].symbol)
    shape[8]=(0x99,bytes.fromhex('693b000000070201'))
    shape[20]=(0x8c,b''.join(bytes([len(b.symbol)])+b.symbol.encode('ascii')+b'\0' for b in DMA_VALIDATE_BINDINGS))
    shape[21]=(0xa1,b'\1'+bytes(4)+DMA_VALIDATE_TEMPLATE+bytes.fromhex('31c0c3'))
    shape[22]=(0x9d,bytes.fromhex('e41b160201e42e160202'))
    name=b'lot7p_dma_validate_end_'
    shape[23]=(0x91,shape[23][1]+bytes([len(name)])+name+(56).to_bytes(4,'little')+b'\0')
    return shape

VOICE_STARTUP_PUBLIC='lot7p_voice_support_35cbc_'
VOICE_STARTUP_TEMPLATE=bytes.fromhex('5589e5c605000000000131c0a000000000e80000000084c0740925ff00000089ec5dc331c0a000000000e80000000084c0740925ff00000089ec5dc3b800000000e80000000085c07409b80800000089ec5dc3a30000000089ec5dc3')
VOICE_STARTUP_BINDINGS=(
    Mixed32Binding(**{'kind': 'abs32', 'offset': 5, 'symbol': '_lot7p_voice_startup_active', 'define': 'STATE_36EC', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 13, 'symbol': '_lot7p_voice_selector_first', 'define': 'STATE_F5DA9', 'target_source': 'src/game/music_operation_316d0.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 18, 'symbol': 'lot7p_voice_configure_first_', 'define': 'FUNCTION_35C70', 'target_source': 'src/game/voice_support_35c70.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 38, 'symbol': '_lot7p_voice_selector_second', 'define': 'STATE_F5DAA', 'target_source': 'src/game/music_operation_316d0.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 43, 'symbol': 'lot7p_voice_configure_second_', 'define': 'FUNCTION_35C94', 'target_source': 'src/game/voice_support_35c94.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 61, 'symbol': 'lot7p_voice_startup_callback_', 'define': 'CODE_35EE4', 'target_source': 'src/game/voice_support_35ee4.asm'}),
    Mixed32Binding(**{'kind': 'rel32', 'offset': 66, 'symbol': 'lot7p_voice_support_355dc_', 'define': 'FUNCTION_355DC', 'target_source': 'src/game/voice_support_355dc.asm'}),
    Mixed32Binding(**{'kind': 'abs32', 'offset': 84, 'symbol': '_lot7p_voice_startup_state', 'define': 'STATE_336C', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm'}),
)

def voice_startup_record_shape():
    shape=fade_record_shape(VOICE_STARTUP_PUBLIC,VOICE_STARTUP_BINDINGS[0].symbol)
    shape[8]=(0x99,bytes.fromhex('6969000000070201'))
    symbols=[b.symbol for b in VOICE_STARTUP_BINDINGS]
    shape[20]=(0x8c,b''.join(bytes([len(x)])+x.encode('ascii')+b'\0' for x in symbols[:7]))
    def fixes(group,base):return (0x9d,b''.join(bytes([0xe4 if b.kind=='abs32' else 0xa4,b.offset-base,0x16,2,symbols.index(b.symbol)+1]) for b in group))
    shape[21]=(0xa1,b'\1'+bytes(4)+VOICE_STARTUP_TEMPLATE[:70]);shape[22]=fixes(VOICE_STARTUP_BINDINGS[:7],0)
    shape[23:23]=[(0x8c,bytes([len(symbols[7])])+symbols[7].encode('ascii')+b'\0'),(0xa1,b'\1'+(70).to_bytes(4,'little')+VOICE_STARTUP_TEMPLATE[70:]+bytes.fromhex('8d442000')+VOICE_PAIR_END_CODE),fixes(VOICE_STARTUP_BINDINGS[7:],70)]
    name=b'lot7p_voice_startup_end_'
    shape[26]=(0x91,shape[26][1]+bytes([len(name)])+name+(96).to_bytes(4,'little')+b'\0')
    return shape

VOICE_INSTALLER_TEMPLATES={
    '355dc':bytes.fromhex('5589e5535289c389c2b800000000e80000000085c07417b80000000089dae80000000085c07407b808000000eb0231c08d65f85a5b5dc390'),
    '35614':bytes.fromhex('5589e5535289c389c2b800000000e80000000085c07417b80000000089dae80000000085c07407b808000000eb0231c08d65f85a5b5dc390'),
    '3564c':bytes.fromhex('5589e5535289c389c2b800000000e80000000085c07417b80000000089dae80000000085c07407b808000000eb0231c08d65f85a5b5dc390'),
    '35684':bytes.fromhex('5589e583f8017517b800000000e80000000085c0742ab80800000089ec5dc383f8027517b800000000e80000000085c0740eb80800000089ec5dc3b80d00000089ec5dc3'),
}
VOICE_INSTALLER_BINDINGS={
    '355dc':(Mixed32Binding(**{'kind': 'abs32', 'offset': 10, 'symbol': '_lot7p_voice_callback_words', 'define': 'VOICE_CALLBACK_SLOT_0', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm', 'symbol_addend': 4}),Mixed32Binding(**{'kind': 'rel32', 'offset': 15, 'symbol': 'lot7p_set_voice_callback_', 'define': 'SET_VOICE_CALLBACK', 'target_source': 'src/game/set_voice_callback.asm', 'symbol_addend': 0}),Mixed32Binding(**{'kind': 'abs32', 'offset': 24, 'symbol': '_lot7p_voice_callback_words', 'define': 'VOICE_CALLBACK_SLOT_1', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm', 'symbol_addend': 8}),Mixed32Binding(**{'kind': 'rel32', 'offset': 31, 'symbol': 'lot7p_set_voice_callback_', 'define': 'SET_VOICE_CALLBACK', 'target_source': 'src/game/set_voice_callback.asm', 'symbol_addend': 0})),
    '35614':(Mixed32Binding(**{'kind': 'abs32', 'offset': 10, 'symbol': '_lot7p_voice_callback_words', 'define': 'VOICE_CALLBACK_SLOT_2', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm', 'symbol_addend': 12}),Mixed32Binding(**{'kind': 'rel32', 'offset': 15, 'symbol': 'lot7p_set_voice_callback_', 'define': 'SET_VOICE_CALLBACK', 'target_source': 'src/game/set_voice_callback.asm', 'symbol_addend': 0}),Mixed32Binding(**{'kind': 'abs32', 'offset': 24, 'symbol': '_lot7p_voice_callback_words', 'define': 'VOICE_CALLBACK_SLOT_3', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm', 'symbol_addend': 16}),Mixed32Binding(**{'kind': 'rel32', 'offset': 31, 'symbol': 'lot7p_set_voice_callback_', 'define': 'SET_VOICE_CALLBACK', 'target_source': 'src/game/set_voice_callback.asm', 'symbol_addend': 0})),
    '3564c':(Mixed32Binding(**{'kind': 'abs32', 'offset': 10, 'symbol': '_lot7p_voice_callback_words', 'define': 'STATE_3310', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm', 'symbol_addend': 20}),Mixed32Binding(**{'kind': 'rel32', 'offset': 15, 'symbol': 'lot7p_set_voice_callback_', 'define': 'SET_VOICE_CALLBACK', 'target_source': 'src/game/set_voice_callback.asm', 'symbol_addend': 0}),Mixed32Binding(**{'kind': 'abs32', 'offset': 24, 'symbol': '_lot7p_voice_callback_words', 'define': 'STATE_3314', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm', 'symbol_addend': 24}),Mixed32Binding(**{'kind': 'rel32', 'offset': 31, 'symbol': 'lot7p_set_voice_callback_', 'define': 'SET_VOICE_CALLBACK', 'target_source': 'src/game/set_voice_callback.asm', 'symbol_addend': 0})),
    '35684':(Mixed32Binding(**{'kind': 'abs32', 'offset': 9, 'symbol': '_lot7p_voice_callback_words', 'define': 'STATE_3318', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm', 'symbol_addend': 28}),Mixed32Binding(**{'kind': 'rel32', 'offset': 14, 'symbol': 'lot7p_set_voice_callback_alternate_', 'define': 'SET_VOICE_CALLBACK_ALTERNATE', 'target_source': 'src/game/set_voice_callback_alternate.asm', 'symbol_addend': 0}),Mixed32Binding(**{'kind': 'abs32', 'offset': 37, 'symbol': '_lot7p_voice_callback_words', 'define': 'STATE_331C', 'target_source': 'src/game/runtime_voice_music_fpu_data.asm', 'symbol_addend': 32}),Mixed32Binding(**{'kind': 'rel32', 'offset': 42, 'symbol': 'lot7p_set_voice_callback_alternate_', 'define': 'SET_VOICE_CALLBACK_ALTERNATE', 'target_source': 'src/game/set_voice_callback_alternate.asm', 'symbol_addend': 0})),
}

VOICE_CALLBACK_WRAPPER_TEMPLATE=bytes.fromhex('5589e55289c2b800000000e80000000085c07405b8080000008d65fc5a5dc390')
VOICE_CALLBACK_WRAPPER_BINDINGS={
    '356c8':(Mixed32Binding('abs32',7,'_lot7p_voice_callback_words','STATE_3324','src/game/runtime_voice_music_fpu_data.asm',40),Mixed32Binding('rel32',12,'lot7p_set_voice_callback_alternate_','SET_VOICE_CALLBACK_ALTERNATE','src/game/set_voice_callback_alternate.asm',0)),
    '356e8':(Mixed32Binding('abs32',7,'_lot7p_voice_callback_words','STATE_3320','src/game/runtime_voice_music_fpu_data.asm',36),Mixed32Binding('rel32',12,'lot7p_set_voice_callback_alternate_','SET_VOICE_CALLBACK_ALTERNATE','src/game/set_voice_callback_alternate.asm',0)),
    '35708':(Mixed32Binding('abs32',7,'_lot7p_voice_callback_words','STATE_32FC','src/game/runtime_voice_music_fpu_data.asm',0),Mixed32Binding('rel32',12,'lot7p_set_voice_callback_alternate_','SET_VOICE_CALLBACK_ALTERNATE','src/game/set_voice_callback_alternate.asm',0)),
}

VOICE_CALLBACK_OFFSETS = {
    "355dc": 0, "35614": 56, "3564c": 112, "35684": 168,
    "356c8": 236, "356e8": 268, "35708": 300,
}
VOICE_CALLBACK_EXPORTS = {f"lot7p_voice_support_{role}_": site for role, site in VOICE_CALLBACK_OFFSETS.items()}
VOICE_CALLBACK_SLOTS = {**VOICE_INSTALLER_BINDINGS, **VOICE_CALLBACK_WRAPPER_BINDINGS}


def callback_slots_record_shape():
    """Watcom 9.5b emits seven adjacent callback entries and a final alignment companion."""
    code, operands = bytearray(), []
    for role, start in VOICE_CALLBACK_OFFSETS.items():
        if len(code) != start:
            raise ValueError("Incorrect callback installer boundary")
        code.extend(VOICE_INSTALLER_TEMPLATES.get(role, VOICE_CALLBACK_WRAPPER_TEMPLATE))
        for binding in VOICE_CALLBACK_SLOTS[role]:
            site = start + binding.offset
            operands.append(replace(binding, offset=site))
            code[site:site+4] = binding.symbol_addend.to_bytes(4, "little")
    first, *others = VOICE_CALLBACK_EXPORTS.items()
    records = framed_external_records(first[0], bytes(code), operands, "lot7p_callback_slots_end_",
                                      (b"C:\\LEAF.C",), (174,), exports=others)
    # Six entries fit the first PUBDEF. Watcom flushes it before it
    # assigns the alternate setter's external ordinal in the second block.
    tag, publics = records[26]
    cut = 2 + sum(len(name) + 6 for name in list(VOICE_CALLBACK_EXPORTS)[:6])
    records[26] = (tag, publics[:2] + publics[cut:])
    records.insert(23, (tag, publics[:cut]))
    return records


VOICE_INIT_PUBLIC='lot7p_initialize_voice_callbacks_'
VOICE_INIT_TEMPLATE=bytes.fromhex('5589e55231d28915000000008915000000008915000000008915000000008915000000008915000000008915000000008915000000008915000000008915000000008915000000008915000000008915000000008d65fc5a5dc38bc0')
VOICE_INIT_BINDINGS=(
    Mixed32Binding('abs32',8,'_lot7p_voice_callback_words','STATE_32FC','src/game/runtime_voice_music_fpu_data.asm',0),
    Mixed32Binding('abs32',14,'_lot7p_voice_callback_words','STATE_3300','src/game/runtime_voice_music_fpu_data.asm',4),
    Mixed32Binding('abs32',20,'_lot7p_voice_callback_words','STATE_3304','src/game/runtime_voice_music_fpu_data.asm',8),
    Mixed32Binding('abs32',26,'_lot7p_voice_callback_words','STATE_3308','src/game/runtime_voice_music_fpu_data.asm',12),
    Mixed32Binding('abs32',32,'_lot7p_voice_callback_words','STATE_330C','src/game/runtime_voice_music_fpu_data.asm',16),
    Mixed32Binding('abs32',38,'_lot7p_voice_callback_words','STATE_3310','src/game/runtime_voice_music_fpu_data.asm',20),
    Mixed32Binding('abs32',44,'_lot7p_voice_callback_words','STATE_3314','src/game/runtime_voice_music_fpu_data.asm',24),
    Mixed32Binding('abs32',50,'_lot7p_voice_callback_words','STATE_3318','src/game/runtime_voice_music_fpu_data.asm',28),
    Mixed32Binding('abs32',56,'_lot7p_voice_callback_words','STATE_331C','src/game/runtime_voice_music_fpu_data.asm',32),
    Mixed32Binding('abs32',62,'_lot7p_voice_callback_words','STATE_3320','src/game/runtime_voice_music_fpu_data.asm',36),
    Mixed32Binding('abs32',68,'_lot7p_voice_callback_words','STATE_3324','src/game/runtime_voice_music_fpu_data.asm',40),
    Mixed32Binding('abs32',74,'_lot7p_voice_io_state','STATE_F5DBC','src/game/music_operation_316d0.asm',0),
    Mixed32Binding('abs32',80,'_lot7p_voice_interrupt_depth','STATE_32F8','src/game/runtime_voice_music_fpu_data.asm',0),
)

def voice_init_record_shape():
    shape=fade_record_shape(VOICE_INIT_PUBLIC,VOICE_INIT_BINDINGS[0].symbol)
    symbols=list(dict.fromkeys(b.symbol for b in VOICE_INIT_BINDINGS))
    shape[8]=(0x99,bytes.fromhex('6965000000070201'))
    shape[20]=(0x8c,b''.join(bytes([len(x)])+x.encode('ascii')+b'\0' for x in symbols))
    raw=bytearray(VOICE_INIT_TEMPLATE)
    for b in VOICE_INIT_BINDINGS:raw[b.offset:b.offset+4]=b.symbol_addend.to_bytes(4,'little')
    shape[21]=(0xa1,b'\1'+bytes(4)+raw+VOICE_PAIR_END_CODE)
    shape[22]=(0x9d,b''.join(bytes([0xe4,b.offset,0x16,2,symbols.index(b.symbol)+1]) for b in VOICE_INIT_BINDINGS))
    name=b'lot7p_voice_init_end_'
    shape[23]=(0x91,shape[23][1]+bytes([len(name)])+name+(92).to_bytes(4,'little')+b'\0')
    return shape

def patch_validator_record_shape():
    shape=fade_record_shape(PATCH_VALIDATOR_PUBLIC,PATCH_VALIDATOR_BINDINGS[0].symbol)
    symbols=list(dict.fromkeys(b.symbol for b in PATCH_VALIDATOR_BINDINGS))
    shape[8]=(0x99,bytes.fromhex('69f1000000070201'))
    shape[20]=(0x8c,b''.join(bytes([len(x)])+x.encode('ascii')+b'\0' for x in symbols))
    def fixes(group,base):
        return (0x9d,b''.join(bytes([0xe4 if b.kind=='abs32' else 0xa4,b.offset-base,0x16,2,symbols.index(b.symbol)+1]) for b in group))
    shape[21]=(0xa1,b'\1'+bytes(4)+PATCH_VALIDATOR_TEMPLATE[:145])
    shape[22]=fixes(PATCH_VALIDATOR_BINDINGS[:9],0)
    shape[23:23]=[(0xa1,b'\1'+(145).to_bytes(4,'little')+PATCH_VALIDATOR_TEMPLATE[145:]+VOICE_PAIR_END_CODE),fixes(PATCH_VALIDATOR_BINDINGS[9:],145)]
    raw=b'lot7p_patch_validator_end_'
    shape[25]=(0x91,shape[25][1]+bytes([len(raw)])+raw+(232).to_bytes(4,'little')+b'\0')
    return shape

PATCH_IO_PUBLICS={'open': 'lot7p_patch_file_open_', 'close': 'lot7p_patch_file_close_'}
PATCH_IO_TEMPLATES={'open': b'U\x89\xe5SR\x83\xec\x04\x8d]\xf41\xd2\xe8\x00\x00\x00\x00f\xa3\x00\x00\x00\x00f\x85\xc0u\x05\x8bE\xf4\xeb\x03\x98\xf7\xd8\x8de\xf8Z[]\xc3', 'close': b'U\x89\xe5\xe8\x00\x00\x00\x00f\xa3\x00\x00\x00\x00f\x85\xc0t\x05\xb8\x10\x00\x00\x00\x89\xec]\xc3'}
PATCH_IO_BINDINGS={
'open':(Mixed32Binding('rel32',14,'lot7p_dos_open_','FUNCTION_3AE47','src/game/dos_close_open_helpers.asm'),Mixed32Binding('abs32',20,'_lot7p_patch_file_error','PATCH_FILE_ERROR','src/game/validate_patch_file.asm'),),
'close':(Mixed32Binding('rel32',4,'lot7p_dos_close_','FUNCTION_3AE38','src/game/dos_close_open_helpers.asm'),Mixed32Binding('abs32',10,'_lot7p_patch_file_error','PATCH_FILE_ERROR','src/game/validate_patch_file.asm'),),
}

def patch_io_record_shape(role):
    bs=PATCH_IO_BINDINGS[role];code=PATCH_IO_TEMPLATES[role]
    shape=fade_record_shape(PATCH_IO_PUBLICS[role],bs[0].symbol)
    shape[8]=(0x99,b"\x69"+len(code).to_bytes(4,"little")+bytes.fromhex("070201"))
    raw=bs[1].symbol.encode("ascii");shape[20]=(0x8c,shape[20][1]+bytes([len(raw)])+raw+b"\0")
    shape[21]=(0xa1,b"\1"+bytes(4)+code)
    shape[22]=(0x9d,bytes([0xa4,bs[0].offset,0x16,2,1,0xe4,bs[1].offset,0x16,2,2]))
    return shape

PATCH_SEEK_PUBLIC='lot7p_patch_file_seek_'
PATCH_SEEK_END_PUBLIC='lot7p_patch_seek_end_'
PATCH_SEEK_BINDING=Rel32Binding(4,'lot7p_seek_handle_','SEEK_HANDLE','src/game/seek_handle.asm')
PATCH_SEEK_TEMPLATE=bytes.fromhex('5589e5e80000000085c07d09b81000000089ec5dc331c089ec5dc390')

HANDLE_LENGTH_PUBLIC='lot7p_handle_length_'
HANDLE_LENGTH_TEMPLATE=bytes.fromhex('535152565789c1bb0100000031d2e80000000089c683f8ff741dbb0200000089c831d2e80000000089f289c731db89c8e80000000089f85f5e5a595bc3')
HANDLE_LENGTH_BINDINGS=tuple(Mixed32Binding('rel32',site,'lot7p_seek_handle_',
    'SEEK_HANDLE','src/game/seek_handle.asm') for site in (15,36,49))


def handle_length_record_shape():
    """Pin the full 61-byte module and all three TARGET-frame seek operands."""
    shape=radix_digit_record_shape()
    shape[6]=(0x99,bytes.fromhex('293d000000060201'))
    raw=HANDLE_LENGTH_BINDINGS[0].symbol.encode('ascii')
    shape[17]=(0x8c,bytes([len(raw)])+raw+b'\0')
    shape[18]=(0xa1,bytes.fromhex('800100000000')+HANDLE_LENGTH_TEMPLATE)
    shape[19]=(0x9d,bytes.fromhex('a40f5601a4245601a4315601'))
    raw=HANDLE_LENGTH_PUBLIC.encode('ascii')
    shape[20]=(0x91,b'\0\1'+bytes([len(raw)])+raw+bytes(5))
    return shape


def patch_seek_record_shape():
    """Pin the full 37-byte flat module before excluding its framed companion."""
    shape=fade_record_shape(PATCH_SEEK_PUBLIC,PATCH_SEEK_BINDING.symbol)
    shape[8]=(0x99,bytes.fromhex('6925000000070201'))
    shape[21]=(0xa1,b'\1'+bytes(4)+PATCH_SEEK_TEMPLATE+VOICE_PAIR_END_CODE)
    shape[22]=(0x9d,bytes.fromhex('a404160201'))
    raw=PATCH_SEEK_END_PUBLIC.encode('ascii')
    shape[23]=(0x91,shape[23][1]+bytes([len(raw)])+raw+(28).to_bytes(4,'little')+b'\0')
    return shape


def integer_wrapper_record_shape():
    """The complete two-public module; both entries share one call/return tail."""
    shape=radix_digit_record_shape()
    shape[6]=(0x99,bytes.fromhex('2912000000060201'))
    raw=INTEGER_WRAPPER_BINDING.symbol.encode('ascii')
    shape[17]=(0x8c,bytes([len(raw)])+raw+b'\0')
    shape[18]=(0xa1,bytes.fromhex('800100000000')+INTEGER_WRAPPER_TEMPLATE)
    shape[19]=(0x9d,bytes.fromhex('a4045601'))
    raw=INTEGER_WRAPPER_PUBLIC.encode('ascii');signed=INTEGER_WRAPPER_SIGNED_PUBLIC.encode('ascii')
    shape[20]=(0x91,b'\0\1'+bytes([len(raw)])+raw+bytes(5)+
               bytes([len(signed)])+signed+INTEGER_WRAPPER_SIGNED_OFFSET.to_bytes(4,'little')+b'\0')
    return shape


def radix_digit_record_shape():
    """The complete observed 9.01 small-model module and TARGET-frame call."""
    def named(value):
        raw=value.encode('ascii')
        return bytes([len(raw)])+raw
    return [
        (0x80,bytes.fromhex('064c4541462e43')),
        (0x88,bytes.fromhex('80a1')),
        (0x88,bytes.fromhex('809b33734f63')),
        (0x88,bytes.fromhex('80fe44010243')),
        (0x96,bytes.fromhex('0004434f4445044441544103425353064447524f5550')),
        (0x96,bytes.fromhex('055f54455854')),
        (0x99,bytes.fromhex('2950000000060201')),
        (0x88,bytes.fromhex('80fe4f01')),
        (0x96,bytes.fromhex('05434f4e5354')),
        (0x99,bytes.fromhex('a900000000070301')),
        (0x96,bytes.fromhex('06434f4e535432')),
        (0x99,bytes.fromhex('a900000000080301')),
        (0x96,bytes.fromhex('055f44415441')),
        (0x99,bytes.fromhex('a900000000090301')),
        (0x96,bytes.fromhex('045f425353')),
        (0x99,bytes.fromhex('a9000000000a0401')),
        (0x9a,bytes.fromhex('05ff02ff03ff04ff05')),
        (0x8c,named(RADIX_DIGIT_BINDING.symbol)+b'\0'),
        (0xa1,bytes.fromhex('800100000000')+RADIX_DIGIT_TEMPLATE),
        (0x9d,bytes.fromhex('a4195601')),
        (0x91,b'\0\1'+named(RADIX_DIGIT_PUBLIC)+bytes(5)),
        (0x88,bytes.fromhex('809f6d6174683372')),
        (0x8a,b'\0')]

STRING_INTEGER_PUBLIC='lot7p_runtime_platform_373f0_'
STRING_INTEGER_TEMPLATE=bytes.fromhex('56575589e583ec105089d789de894df085d2740289028b55ec8a02fec00fb6c0f6800000000002740342ebed8a028845f83c2b74043c2d75014285f67529803a307513807a01787406807a01587507be10000000eb11803a307507be08000000eb05be0a00000083fe027c0583fe247e12e800000000c7000d00000031c0e9a500000083fe107514803a30750f807a01787406807a0158750383c202c645fc008955f431db31c08a02e80000000039f07d1289d90fafde01c339cb7304c645fc0142ebe13b55f475038b55ec85ff74028917837df001751481fb00000080720c7506807df82d7404c645fc01807dfc00742ce800000000c7000e000000837df0007507b8ffffffffeb1e807df82d7507b800000080eb11b8ffffff7feb0a807df82d7502f7db89d889ec5d5f5ec3')
STRING_INTEGER_BINDINGS=(
    Mixed32Binding('abs32',34,'_lot7p_character_class','STATE_14A0','src/game/shared_data.asm'),
    Mixed32Binding('rel32',114,'lot7p_errno_address_','FUNCTION_26546','src/game/errno_address.asm'),
    Mixed32Binding('rel32',170,'lot7p_runtime_platform_37530_','FUNCTION_37530','src/game/runtime_platform_37530.asm'),
    Mixed32Binding('rel32',243,'lot7p_errno_address_','FUNCTION_26546','src/game/errno_address.asm'),
)

def string_integer_record_shape():
    """Pin both LEDATA fragments, PUBDEF placement and their external contexts."""
    shape=radix_digit_record_shape()
    shape[6]=(0x99,bytes.fromhex('292e010000060201'))
    externals=[]
    for b in STRING_INTEGER_BINDINGS:
        if b.symbol not in externals:externals.append(b.symbol)
    shape[17]=(0x8c,b''.join(bytes([len(s)])+s.encode('ascii')+b'\0' for s in externals))
    shape[18]=(0xa1,bytes.fromhex('800100000000')+STRING_INTEGER_TEMPLATE[:174])
    shape[19]=(0x9d,bytes.fromhex('e4225601a4725602a4aa5603'))
    raw=STRING_INTEGER_PUBLIC.encode('ascii')
    shape[20]=(0x91,b'\0\1'+bytes([len(raw)])+raw+bytes(5))
    shape[21:21]=[(0xa1,bytes.fromhex('8001ae000000')+STRING_INTEGER_TEMPLATE[174:]),
                  (0x9d,bytes.fromhex('a4455602'))]
    return shape


VOICE_ADDRESS_HALF_PUBLIC='lot7p_voice_support_35a80_'
VOICE_ADDRESS_HALF_END_PUBLIC='lot7p_voice_address_half_end_'
VOICE_ADDRESS_HALF_TEMPLATE=bytes.fromhex('5589e55289c225ffff030081e20000fcffd1f809d08d65fc5a5dc390')


def voice_address_half_record_shape():
    """Pin all 37 bytes and both publics before excluding the 9-byte companion."""
    shape=fade_record_shape(VOICE_ADDRESS_HALF_PUBLIC,'unused')
    shape[8]=(0x99,bytes.fromhex('6925000000070201'))
    shape[21]=(0xa1,b'\1'+bytes(4)+VOICE_ADDRESS_HALF_TEMPLATE+VOICE_PAIR_END_CODE)
    raw=VOICE_ADDRESS_HALF_END_PUBLIC.encode('ascii')
    shape[23]=(0x91,shape[23][1]+bytes([len(raw)])+raw+(28).to_bytes(4,'little')+b'\0')
    del shape[22]  # No FIXUPP or EXTDEF exists in this arithmetic-only module.
    del shape[20]
    return shape


NOTE_FIELD_SOURCES = (b"C:\\gf1note.h", b"C:\\LEAF.C")


def note_field_record_shape(symbol, external):
    """The 9.5b setter binds the same packed channel field as GF1NOTE."""
    raw = bytearray(NOTE_FIELD_TEMPLATE)
    raw[18:22] = (6).to_bytes(4, "little")
    body = [(0x8c, named_record(external) + b"\0"),
            (0xa1, b"\1" + bytes(4) + raw),
            (0x9d, bytes.fromhex("e412160201")),
            (0x91, b"\2\1" + named_record(symbol) + bytes(5))]
    return flat_records(len(raw), 0x69, NOTE_FIELD_SOURCES, body)


def cancel_fade_record_shape(symbol, pointer, remover):
    shape = fade_record_shape(symbol, pointer)
    raw = remover.encode('ascii')
    if not 1 <= len(raw) <= 255:
        raise ValueError("Invalid task-removal external")
    shape[8] = (0x99, bytes.fromhex('691e000000070201'))
    shape[20] = (0x8c, shape[20][1]+bytes([len(raw)])+raw+b'\0')
    shape[21] = (0xa1, b'\1'+bytes(4)+CANCEL_FADE_TEMPLATE)
    shape[22] = (0x9d, bytes.fromhex('e404160201a411160202e417160201'))
    return shape


FIXED_POINT_TEMPLATE = bytes.fromhex("51565589e583ec0489c189de8955fc85d27d09f75dfc8d4801c6002d837e08ff7507c7460804000000bb0a00000031c089ca668b45fee80000000089cb8d5101803900740489d1ebf4837e08007428c6012e31c089d1eb1766c745fe00006b55fc0a8955fc8a55fe80c230408811413b46087ce4c60100f645fd80744a39d975318d4b01c603318d4101803930750489c1ebf480392e7511c601308d4801c6002e803930750341ebf8c6013041c60100eb154980392e7501498039397404fe01eb05c60130ebb689ec5d5e59c3")


OUTPUT_SPECIFIER_TEMPLATE = bytes.fromhex("515689d631c9884b1789dac6431620e800000000894b0489c28038307222803839771d6b4b040a31d28a1083ea3001d140894b04803830722380383976e5eb1c80382a75178306048b168b52fc89530485d27d07f75b04804b140840c74308ffffffff80382e754340c743080000000080382a75198306048b168b52fc89530885d27d07c74308ffffffff40eb1d803830721880383977136b4b080a31d28a1083ea3001d140894b08ebe38a088d500180f94e7217763a80f96c7209761c80f9777417eb3280f9687417eb2b80f9467226761680f94c7419eb1d40804b1420eb1689d0804b1410eb0e89d0804b1480eb0689d0804b14405e59c3")


CHARACTER_WRITER_TEMPLATE = bytes.fromhex("535189c3f6420c027519e800000000c70004000000b8ffffffff804a0c20e973000000837a0800750789d0e800000000b90004000083fb0a7533b900060000f6420c407528804a0d108b02c6000dff02ff42048b42043b4214751289d0e80000000085c07407b8ffffffffeb29804a0d108b028818ff02ff4204854a0c75088b42043b4214750b89d0e80000000085c075d431c088d8595bc3")


SCAN_SPECIFIER_TEMPLATE = bytes.fromhex("53515589e583ec04804a1001806210fb806210f7806210ef806210df806210bf8062107fc7420cffffffff80382a750540806210fe31db8a18895dfc8a5dfcfec30fb6dbf6830000000020742931db6bdb0a8b4dfc83e9304001cb31c98a08894dfc8a4dfcfec10fb6c9f681000000002075dc895a0c8d580180384e750889d8804a1008eb0b803846750689d8804a10048a088d580180f9687210761580f96c7225761680f9777411eb1c80f94c7411eb1589d8804a1010eb0d40804a1020eb0689d8804a104089ec5d595bc3")


ASCII_INTEGER_TEMPLATE = bytes.fromhex("5351528a10fec20fb6d2f6820000000002740340ebed8a0880f92b740580f92d75014031db8a10fec20fb6d2f6820000000020740f6bdb0a31d28a1001d34083eb30ebe180f92d7502f7db89d85a595bc3")


SCAN_WHITESPACE_TEMPLATE = bytes.fromhex("53515289c331c989d8ff1389c2fec00fb6c0f6800000000002740341ebe9f6431002750789d089daff530489c85a595bc3")


SCAN_WRAPPER_TEMPLATE = bytes.fromhex(
    "5589e583ec14c745ec000000008945f48d45ecc745f000000000e80000000089ec5dc3")


FORMAT_BUFFER_TEMPLATE = bytes.fromhex("535152565589e583ec048b75188d45208b551c8945fcb9000000008d5dfc89f0e8000000008d1c06c6030089ec5d5e5a595bc3")


FORMAT_STREAM_TEMPLATE = bytes.fromhex("5156575589e583ec0489c68b780c83e73080600ccf897dfc837808007505e80000000031fff6460d04740d80660dfbbf01000000804e0d01b90000000089f0e80000000089c285ff740f80660dfe89f0804e0d04e800000000f6460c207405baffffffff8b5dfc89d0095e0c89ec5d5f5e59c3")


PRINT_TEMPLATE = bytes.fromhex("53525589e583ec048d5d14b800000000895dfc8b55108d5dfce80000000089ec5d5a5bc3")


OPEN_STREAM_TEMPLATE = bytes.fromhex("5331dbe8000000005bc3")


CLOSE_STREAM_TEMPLATE = bytes.fromhex("535289c285c07410e80000000089c389d0e800000000eb05bbffffffff89d85a5bc3")


TELL_STREAM_TEMPLATE = bytes.fromhex("535289c28b4010e80000000089c383f8ff7416837a04007410f6420d1074078b420401d8eb032b42045a5bc3")


ALLOCATE_STREAM_TEMPLATE = bytes.fromhex("5289c2e800000000837a14007525f6420d027409c7421486000000eb16f6420d047409c7421401000000eb07c74214001000008b4214e80000000089420885c0751780620df88d4218804a0d04894208c7421401000000eb04804a0c088b42088902c74204000000005ac3")


STREAM_MODE_TEMPLATE = bytes.fromhex("5289c2f6400d20751a8b4010e80000000085c0740e804a0d20f6420d077504804a0d025ac3")


TEXT_BYTE_TEMPLATE = bytes.fromhex("535289c2ff4804837804007d09e80000000089c3eb0a8b00ff0231db8a0088c389d883fb0d751bff4a04837a04007d0989d0e800000000eb098b02ff028a000fb6c083f81a7509b8ffffffff804a0c105a5bc3")


UNBUFFERED_BYTE_TEMPLATE = bytes.fromhex("5289c2e80000000085c07507b8ffffffffeb0dff4a04ff028b028a40ff0fb6c05ac3")


READ_BYTE_TEMPLATE = bytes.fromhex("5289c2f6400c017516e800000000c70004000000b8ffffffff804a0c20eb19ff4804837804007d07e800000000eb098b008a000fb6c0ff02f6420c40752e83f80d751bff4a04837a04007d0989d0e800000000eb098b028a000fb6c0ff0283f81a7509b8ffffffff804a0c105ac3")


REFILL_STREAM_TEMPLATE = bytes.fromhex("53515289c1837808007505e800000000f6410d207410f6410d06740ab800200000e80000000080610cfb8b410889018b410c25002400003d00240000752483791000751ec7410400000000e80000000083f8ff742a8b118802c7410401000000eb1df6410d047407bb01000000eb038b59148b118b4110e800000000894104837904007f13750680490c10eb0b80490c20c74104000000008b41045a595bc3")


FLUSH_STREAM_TEMPLATE = bytes.fromhex("5351525689c131f6f6400c027515e800000000c70004000000b8ffffffffe983000000f6400d10744280600deff6400c020f846100000083780800745b8b58048b50088b4010e8000000003b41047412e800000000c7000c000000beffffffffeb3283f8ff753189c6eb2983780800742780600cef8b400485c0741189c2bb01000000f7da8b4110e80000000083f8ff750689c680490c208b4108890189f0c74104000000005e5a595bc3")


READ_ITEMS_TEMPLATE = bytes.fromhex("56575589e583ec045052f6410c017516e800000000c7000400000031c080490c20e9dd0000000fafda85db750789d8e9cf00000083790800750789c8e800000000c745fc00000000f6410c400f848c00000089de8379040074228b790439f7760289f78b45f8017dfc89fb8b1129fee8000000000139017df829790485f60f84770000003b71147306f6410d04743f89f3f6410d04750d81fe00020000760580e7fe30db8b55f88b4110e80000000083f8ff750680490c20eb4185c0750680490c10eb370145f80145fc29c6eb8689c8e80000000085c07422e976ffffff8b75f88d141e89c8e8000000008806f6410c30750846ff45fc39d675e98b45fc31d2f775f489ec5d5f5ec3")

WRITE_ITEMS_TEMPLATE = bytes.fromhex("56575589e583ec1089c78955f089def6410c027516e800000000c7000400000031c080490c20e9290100000faff285f6750789f0e91b01000083790800750789c8e8000000008b410cc745f80000000083e03080610ccf8945f4f6410c400f84930000008975fc83790400753d8b45fc3b4114723589c66681e600fe85f6750289c689fa89f38b4110e80000000039f07411e800000000c7000c00000080490c20eb3e83feff7539ebf38b71142b71043b75fc76038b75fc89fa89f38b01e800000000013101710480490d108b41043b41147406f6410d04740789c8e8000000000175f801f72975fc744ef6410c200f8472ffffffeb4231dbf6410d04740d80610dfbbb0100000080490d0131c089ca8a07e80000000047f6410c307508ff45f83b75f875e685db740f80610dfe89c880490d04e800000000f6410c207407c745f8000000008b45f431d209410c8b45f8f775f089ec5d5f5ec3")

SEEK_STREAM_TEMPLATE = bytes.fromhex("5156575589e583ec0489c189def6400c020f846700000085db752485d27d20f6400d107405e800000000e800000000c70009000000b8ffffffffe93b010000f6410d10740989c8e800000000eb1483fe0175032b51048b41088901c741040000000080610cef89f38b4110e80000000083f8ff0f85ff000000e9fc000000837808007505e80000000083790400750df6410d20750789c8e800000000f6410c040f85a800000083fe01751585d27e113b51047d0c011131c0295104e9ba00000089c8e80000000089c78945fc83f8ff0f8455ffffff83fe01720c761383fe02741be944ffffff85f67409e93bffffff01c231f685d27d22e92effffff89f38b4110e80000000083f8ff0f846b0000008b4110e80000000089c289d780610cef2b7dfc3b79047d278b41082b0139c77c1e83fe0275108b55fc8b411031db035104e800000000013931c0297904eb2c8b41088901c741040000000083fe027506f6410c04741380610cfb89f38b4110e80000000083f8ff740231c089ec5d5f5e59c3")



SET_DOS_ERROR_TEMPLATE = bytes.fromhex("535289c288c30fb6c0a30000000081fa000100007339803d0000000003721980fa507504b30eeb1080fa227204b313eb0780fa207202b30580fb137602b3130fb6c3660fbe80000000000fbfd0eb09c1ea0881e2ff000000e8000000008910b8ffffffff5a5bc3")


GET_HANDLE_FLAGS_TEMPLATE = bytes.fromhex("535289c23b0500000000720431c0eb3883f8057f2b89c3a100000000c1e302f644030140751a804c03014089d0e80000000085c0740aa100000000804c180120a1000000008b04905a5bc3")


ALLOCATE_SLOT_TEMPLATE = bytes.fromhex("5352ba00000000eb41f6420c037538b808000000e80000000085c0750fe800000000c7000500000031d2eb178950048b1d000000008918a300000000c7420c0300000089d0eb4283c21a81fa0000000072b7b822000000e80000000085c0741c8d5008c7420c034000008950048b1d000000008918a300000000ebc7e800000000c7000500000031c05a5bc3")


OPEN_HANDLE_TEMPLATE = bytes.fromhex("5689c689d080610cfce80000000009410c31c08a02e80000000088c23c72752d31c0f6410c027405b802000000f6410c40740580cc02eb0380cc016a00535056e80000000083c410894110eb51f6410c010f95c00fb6c083c02180fa6175040c10eb020c40f6410c40740580cc02eb0380cc016880010000535056e80000000083c41089411080fa61751383f8ff740ebb0200000089c831d2e800000000837910ff750b89c8e80000000031c0eb1431c089410489410889411489c8e80000000089c85ec3")


OPEN_SHARED_TEMPLATE = bytes.fromhex("515689c631c0e80000000089c185c0740789f0e8000000005e59c3")


RELEASE_SLOT_TEMPLATE = bytes.fromhex("535289c3ba000000008b0285c074123b5804740489c2ebf18b18891ae8000000005a5bc3")


TEMP_NAME_TEMPLATE = bytes.fromhex("5351565789c189d7e800000000ba0400000089c389cec6017401caeb1089d883e00fc1eb04e80000000088024a39f275ec89f8c1f80483e00fc641055fe80000000088410689f883e00fe800000000884107c641082ec6410974c6410a6dc6410b70c6410c005f5e595bc3")


PARSE_MODE_TEMPLATE = bytes.fromhex("5351525589e583ec0489c231c08a0231dbe8000000008845fc3c72741a3c7774163c617412e800000000c7000900000031c0e97700000089d80c03807a012b752089c30c40807a02627412807a02747442813d0000000000020000753689c3eb3289d980c940807a0162750d89cb807a022b751f80c903eb18807a01747506807a022bebd6813d0000000000020000750289cb807dfc77750580cb02eb0e807dfc61750580cb82eb0380cb0189d889ec5d5a595bc3")


FLUSH_MASKED_TEMPLATE = bytes.fromhex("53515289c18b150000000031dbeb168b420485480c740c43f6400d107405e8000000008b1285d275e689d85a595bc3")


CLOSE_INTERNAL_TEMPLATE = bytes.fromhex("535152565589e583ec1089c1a10000000085c0750ab8ffffffffe9740000003b480474048b00ebe983790c0074e731f6f6410d10740989c8e80000000089c689c8e80000000089c283f8ff740a8b411031dbe8000000008b4110e80000000009c6f6410c08740f8b4108e800000000c7410800000000f6410d08741531d28d45f08a5119e8000000008d45f0e80000000089f089ec5d5e5a595bc3")

# Observed Watcom 9.01 records: CODE offset, payload size, declared externals.
SPLIT_MIXED_LAYOUTS = {
    (55,): ((0, 172, 1), (172, 33, 1)),
    (16,): ((0, 171, 1), (171, 79, 1)),
    (70, 108): ((0, 171, 1), (171, 34, 1)),
    (10, 22, 65, 124, 154, 167, 189): ((0, 171, 5), (171, 26, 6)),
    (18, 38, 83, 135): ((0, 172, 3), (172, 9, 3)),
    (38, 43, 72, 108, 133, 152, 195, 258, 275, 321, 367): ((0, 171, 5), (171, 175, 7), (346, 39, 7)),
    (22, 66, 138, 147, 191, 221, 275, 309): ((0, 173, 3), (173, 171, 6), (344, 2, 6)),
    (17, 61, 112, 171, 209, 231): ((0, 175, 4), (175, 90, 6)),
}


def extract_mixed_leaf(blob, symbol, declarations):
    bindings = mixed32_bindings(declarations)
    if symbol in ("lot7p_play_fli_", "lot7p_dispatch_fli_chunks_"):
        return extract_fli(blob, symbol, bindings)
    for stem, (public, operands, _, _) in GAME_AUDIO.items():
        if symbol == public or bindings == operands:
            return extract_game_audio(blob, stem, symbol, bindings)
    for stem, (public, operands, _, _) in AUDIO_SERVICES.items():
        if symbol == public or bindings == operands:
            return extract_audio_service(blob, stem, symbol, bindings)
    for stem, (public, operands, _, _) in FX_DISPATCH_UNITS.items():
        if symbol == public or bindings == operands:
            return extract_fx_dispatch(blob, stem, symbol, bindings)
    if any(symbol == public or bindings == operands for public, operands, _, _ in DMA_PORT_UNITS.values()):
        return extract_dma_port(blob, symbol, bindings)
    if symbol in (PITCH_PUBLIC, PITCH_SCALE_PUBLIC) or bindings in (PITCH_BINDINGS, PITCH_SCALE_BINDINGS):
        return extract_pitch(blob, symbol, bindings)
    if symbol in MOUSE_PUBLICS or bindings in MOUSE_OPERANDS:
        return extract_mouse(blob, symbol, bindings)
    if symbol in SPACEWARE_PUBLICS or bindings in SPACEWARE_OPERANDS:
        return extract_spaceware(blob, symbol, bindings)
    if symbol in PROLOGUE_PUBLICS or bindings in PROLOGUE_OPERANDS:
        return extract_prologue(blob, symbol, bindings)
    if symbol in SUPPORT_PUBLICS or bindings in SUPPORT_OPERANDS:
        return extract_support(blob, symbol, bindings)
    if symbol in MATH_PUBLICS or bindings in MATH_OPERANDS:
        return extract_math_module(blob, symbol, bindings)
    if symbol in ENGINE_PUBLICS or bindings in ENGINE_OPERANDS:
        return extract_engine_module(blob, symbol, bindings)
    if symbol in DOS_PUBLICS or bindings in DOS_OPERANDS:
        return extract_dos_service(blob, symbol, bindings)
    if symbol in GF1_MODULES or any(bindings == b for _, b, _ in GF1_MODULES.values()):
        return extract_gf1(blob, symbol, bindings)
    if symbol in VOICE_MIXED_MODULES or any(bindings == b for _, b, _ in VOICE_MIXED_MODULES.values()):
        return extract_voice_memory(blob, symbol, bindings)
    if symbol in VOICE_CONFIG_PUBLICS or bindings in (VOICE_CONFIG_FIRST_BINDINGS,VOICE_CONFIG_SECOND_BINDINGS):
        stem=VOICE_CONFIG_PUBLICS.get(symbol)
        if stem is None:raise ValueError('Wrong voice configuration public')
        expected,data,cls,shape=(VOICE_CONFIG_FIRST_BINDINGS,VOICE_CONFIG_FIRST_TEMPLATE,VoiceConfigFirstFragment,voice_config_first_record_shape) if stem=='voice_support_35c70' else (VOICE_CONFIG_SECOND_BINDINGS,VOICE_CONFIG_SECOND_TEMPLATE,VoiceConfigSecondFragment,voice_config_second_record_shape)
        if bindings!=expected:raise ValueError('Wrong voice configuration public/bindings')
        check_legacy_flat_records(blob,shape())
        return cls(data,bindings)
    if symbol==CLOSE_STREAMS_BODY_PUBLIC or bindings==CLOSE_STREAMS_BODY_BINDINGS:
        if symbol!=CLOSE_STREAMS_BODY_PUBLIC or bindings!=CLOSE_STREAMS_BODY_BINDINGS:
            raise ValueError("Wrong canonical shared close-helper roles")
        check_legacy_flat_records(blob,close_streams_body_record_shape())
        return Mixed32Fragment(CLOSE_STREAMS_BODY_TEMPLATE,bindings)
    if symbol==STANDARD_INIT_PUBLIC or bindings==STANDARD_INIT_BINDINGS:
        if symbol!=STANDARD_INIT_PUBLIC or bindings!=STANDARD_INIT_BINDINGS:
            raise ValueError("Wrong canonical standard-stream initializer roles")
        check_legacy_flat_records(blob,standard_init_record_shape())
        return Mixed32Fragment(STANDARD_INIT_TEMPLATE,bindings)
    if symbol==REOPEN_STREAM_PUBLIC or bindings==REOPEN_STREAM_BINDINGS:
        if symbol!=REOPEN_STREAM_PUBLIC or bindings!=REOPEN_STREAM_BINDINGS:
            raise ValueError("Wrong canonical reopen-stream roles")
        check_legacy_flat_records(blob,reopen_stream_record_shape())
        return Mixed32Fragment(REOPEN_STREAM_TEMPLATE,bindings)
    if bindings==ENVIRONMENT_BINDINGS:
        if symbol!=ENVIRONMENT_PUBLIC:raise ValueError('Wrong environment lookup public')
        check_legacy_flat_records(blob,environment_record_shape())
        return Mixed32Fragment(ENVIRONMENT_TEMPLATE,bindings)
    if bindings==MUSIC_ERROR_BINDINGS:
        if symbol!=MUSIC_ERROR_PUBLIC:raise ValueError('Wrong music error-message public')
        check_legacy_flat_records(blob,music_error_record_shape())
        return MusicErrorFragment(MUSIC_ERROR_TEMPLATE,bindings)
    if symbol==FX11_PUBLIC or bindings==FX11_BINDINGS:
        if symbol!=FX11_PUBLIC or bindings!=FX11_BINDINGS:raise ValueError('Wrong FX11 public/bindings')
        check_legacy_flat_records(blob,fx11_record_shape())
        return Fx11Fragment(FX11_TEMPLATE,bindings)
    if symbol==FX05_PUBLIC or bindings==FX05_BINDINGS:
        if symbol!=FX05_PUBLIC or bindings!=FX05_BINDINGS:raise ValueError('Wrong FX05 public/bindings')
        check_legacy_flat_records(blob,fx05_record_shape())
        return Fx05Fragment(FX05_TEMPLATE,bindings)
    if symbol==FX04_PUBLIC or bindings==FX04_BINDINGS:
        if symbol!=FX04_PUBLIC or bindings!=FX04_BINDINGS:raise ValueError('Wrong FX04 public/bindings')
        check_legacy_flat_records(blob,fx04_record_shape())
        return Fx04Fragment(FX04_TEMPLATE,bindings)
    if symbol==FX09_PUBLIC or bindings==FX09_BINDINGS:
        if symbol!=FX09_PUBLIC or bindings!=FX09_BINDINGS:raise ValueError('Wrong FX09 public/bindings')
        check_legacy_flat_records(blob,fx09_record_shape())
        return Fx09Fragment(FX09_TEMPLATE,bindings)
    if symbol==FX01_PUBLIC or bindings==FX01_BINDINGS:
        if symbol!=FX01_PUBLIC or bindings!=FX01_BINDINGS:raise ValueError('Wrong FX01 public/bindings')
        check_legacy_flat_records(blob,fx01_record_shape())
        return Fx01Fragment(FX01_TEMPLATE,bindings)
    if symbol==FX12_PUBLIC or bindings==FX12_BINDINGS:
        if symbol!=FX12_PUBLIC or bindings!=FX12_BINDINGS:raise ValueError('Wrong FX12 public/bindings')
        check_legacy_flat_records(blob,fx12_record_shape())
        return Fx12Fragment(FX12_TEMPLATE,bindings)
    if symbol==FX10_PUBLIC or bindings==FX10_BINDINGS:
        if symbol!=FX10_PUBLIC or bindings!=FX10_BINDINGS:raise ValueError('Wrong FX10 public/bindings')
        check_legacy_flat_records(blob,fx10_record_shape())
        return Fx10Fragment(FX10_TEMPLATE,bindings)
    if symbol==FX03_PUBLIC or bindings==FX03_BINDINGS:
        if symbol!=FX03_PUBLIC or bindings!=FX03_BINDINGS:raise ValueError('Wrong FX03 public/bindings')
        check_legacy_flat_records(blob,fx03_record_shape())
        return Fx03Fragment(FX03_TEMPLATE,bindings)
    if symbol==MUSIC_REGISTER_PUBLIC or bindings==MUSIC_REGISTER_BINDINGS:
        if symbol!=MUSIC_REGISTER_PUBLIC or bindings!=MUSIC_REGISTER_BINDINGS:raise ValueError('Wrong music registration roles')
        check_legacy_flat_records(blob,music_register_record_shape())
        return Mixed32Fragment(MUSIC_REGISTER_TEMPLATE,bindings)
    if symbol==MUSIC_CONFIG1_PUBLIC or bindings==MUSIC_CONFIG1_BINDINGS:
        if symbol!=MUSIC_CONFIG1_PUBLIC or bindings!=MUSIC_CONFIG1_BINDINGS:raise ValueError('Wrong optional music installer roles')
        check_legacy_flat_records(blob,music_config1_record_shape(),(b'C:\\musiccfg.h',b'C:\\LEAF.C'))
        return Mixed32Fragment(MUSIC_CONFIG1_TEMPLATE,bindings)
    if symbol==MUSIC_CONFIG2_PUBLIC or bindings==MUSIC_CONFIG2_BINDINGS:
        if symbol!=MUSIC_CONFIG2_PUBLIC or bindings!=MUSIC_CONFIG2_BINDINGS:raise ValueError('Wrong music installer roles')
        check_legacy_flat_records(blob,music_config2_record_shape(),(b'C:\\musiccfg.h',b'C:\\LEAF.C'))
        return Mixed32Fragment(MUSIC_CONFIG2_TEMPLATE,bindings)
    if bindings==DISPATCH_ERROR_BINDINGS:
        if symbol!=DISPATCH_ERROR_PUBLIC:raise ValueError('Wrong dispatch-error public')
        check_legacy_flat_records(blob,dispatch_error_record_shape())
        return DispatchErrorFragment(DISPATCH_ERROR_TEMPLATE,bindings)
    if bindings==SELECT_MUSIC_BINDINGS:
        if symbol!=SELECT_MUSIC_PUBLIC:raise ValueError('Wrong music selector public')
        check_legacy_flat_records(blob,select_music_record_shape(),(b'C:\\musiccfg.h',b'C:\\LEAF.C'))
        return SelectMusicFragment(SELECT_MUSIC_TEMPLATE,bindings)
    if bindings==MUSIC_OPERATION04_BINDINGS:
        if symbol!=MUSIC_OPERATION04_PUBLIC:raise ValueError('Wrong music-operation04 public')
        check_legacy_flat_records(blob,music_operation04_record_shape())
        return MusicOperation04Fragment(MUSIC_OPERATION04_TEMPLATE,bindings)
    if bindings==DMA_ERROR_BINDINGS:
        if symbol!=DMA_ERROR_PUBLIC:raise ValueError('Wrong DMA error-message public')
        check_legacy_flat_records(blob,dma_error_record_shape())
        return DmaErrorFragment(DMA_ERROR_TEMPLATE,bindings)
    if bindings==DMA_VALIDATE_BINDINGS:
        if symbol!=DMA_VALIDATE_PUBLIC:raise ValueError("Wrong DMA validator public")
        check_legacy_flat_records(blob,dma_validate_record_shape())
        return Mixed32Fragment(DMA_VALIDATE_TEMPLATE,bindings)
    if bindings==VOICE_STARTUP_BINDINGS:
        if symbol!=VOICE_STARTUP_PUBLIC:raise ValueError("Wrong voice startup public")
        check_legacy_flat_records(blob,voice_startup_record_shape())
        return Mixed32Fragment(VOICE_STARTUP_TEMPLATE,bindings)
    for role, canonical in VOICE_CALLBACK_SLOTS.items():
        if bindings == canonical:
            if symbol != f"lot7p_voice_support_{role}_":
                raise ValueError("Wrong callback installer public")
            check_legacy_flat_records(blob, callback_slots_record_shape())
            code = VOICE_INSTALLER_TEMPLATES.get(role, VOICE_CALLBACK_WRAPPER_TEMPLATE)
            return Mixed32Fragment(code, bindings)
    if bindings==VOICE_INIT_BINDINGS:
        if symbol!=VOICE_INIT_PUBLIC:raise ValueError('Wrong voice initializer public')
        check_legacy_flat_records(blob,voice_init_record_shape())
        return Mixed32Fragment(VOICE_INIT_TEMPLATE,bindings)
    if bindings==PATCH_VALIDATOR_BINDINGS:
        if symbol!=PATCH_VALIDATOR_PUBLIC:raise ValueError("Wrong validator public")
        check_legacy_flat_records(blob,patch_validator_record_shape())
        return Mixed32Fragment(PATCH_VALIDATOR_TEMPLATE,bindings)
    for role,canonical in PATCH_IO_BINDINGS.items():
        if bindings==canonical:
            if symbol!=PATCH_IO_PUBLICS[role]:raise ValueError("Wrong patch IO public")
            check_legacy_flat_records(blob,patch_io_record_shape(role))
            return Mixed32Fragment(PATCH_IO_TEMPLATES[role],bindings)
    if bindings==HANDLE_LENGTH_BINDINGS:
        if symbol!=HANDLE_LENGTH_PUBLIC:
            raise ValueError('File length requires its canonical public')
        check_legacy_flat_records(blob,handle_length_record_shape())
        return Mixed32Fragment(HANDLE_LENGTH_TEMPLATE,bindings)
    if bindings==STRING_INTEGER_BINDINGS:
        if symbol!=STRING_INTEGER_PUBLIC:
            raise ValueError('Integer parser requires its canonical public')
        check_legacy_flat_records(blob,string_integer_record_shape())
        return Mixed32Fragment(STRING_INTEGER_TEMPLATE,bindings)
    if tuple((b.kind,b.offset,b.symbol_addend) for b in bindings)==(('abs32',18,6),):
        check_legacy_flat_records(blob, note_field_record_shape(symbol, bindings[0].symbol), NOTE_FIELD_SOURCES)
        return Mixed32Fragment(NOTE_FIELD_TEMPLATE,bindings)
    if tuple((b.kind,b.offset) for b in bindings)==(('abs32',10),('abs32',18)):
        check_legacy_flat_records(blob,runtime_error_string_record_shape(symbol,bindings))
        return Mixed32Fragment(RUNTIME_ERROR_STRING_TEMPLATE,bindings)
    if tuple((b.kind,b.offset) for b in bindings)==(('rel32',13),('rel32',20)):
        check_legacy_flat_records(blob,voice_pair_record_shape(symbol,bindings[0].symbol))
        return Mixed32Fragment(VOICE_PAIR_TEMPLATE,bindings)
    if symbol in VOICE_FRAME_CALL_PUBLICS and tuple((b.kind,b.offset) for b in bindings)==(('rel32',4),):
        check_legacy_flat_records(blob,voice_frame_call_record_shape(symbol,bindings[0].symbol))
        return Mixed32Fragment(VOICE_FRAME_CALL_TEMPLATE,bindings)
    if tuple((b.kind,b.offset) for b in bindings)==(('rel32',1),):
        check_legacy_flat_records(blob,music_tail_record_shape(symbol,bindings[0].symbol))
        return Mixed32Fragment(MUSIC_TAIL_TEMPLATE,bindings)
    if tuple((b.kind,b.offset) for b in bindings)==(('rel32',2),('abs32',12)):
        check_legacy_flat_records(blob,reset_music_record_shape(symbol,bindings))
        return Mixed32Fragment(RESET_MUSIC_TEMPLATE,bindings)
    if tuple((b.kind,b.offset) for b in bindings) in (
            (('abs32',20),('rel32',27)),(('abs32',2),('rel32',9))):
        check_legacy_flat_records(blob,music_control_record_shape(symbol,bindings))
        return Mixed32Fragment(MUSIC_SET_TEMPLATE if bindings[0].offset==20 else MUSIC_GET_TEMPLATE,bindings)
    if tuple(b.offset for b in bindings) == (9,24,30,58,74,97,115,121,132,147,152,157,162,172,188):
        check_legacy_flat_records(blob,start_fade_record_shape(symbol,bindings))
        return Mixed32Fragment(START_FADE_TEMPLATE,bindings)
    if tuple(b.offset for b in bindings) == (8,14,22,28,37,42,49,55,63,77,86,91):
        check_legacy_flat_records(blob,tick_module_record_shape(symbol,bindings))
        return Mixed32Fragment(FADE_TICK_TEMPLATE,bindings)
    if tuple((item.kind, item.offset) for item in bindings) == (
            ('abs32', 4), ('rel32', 17), ('abs32', 23)):
        check_legacy_flat_records(blob, cancel_fade_record_shape(
            symbol, bindings[0].symbol, bindings[1].symbol))
        return Mixed32Fragment(CANCEL_FADE_TEMPLATE, bindings)
    data = _read_leaf(blob, symbol, bindings, mixed=True)
    templates = {(55,): (FIXED_POINT_TEMPLATE,), (16,): (OUTPUT_SPECIFIER_TEMPLATE,), (11, 44, 94, 138): (CHARACTER_WRITER_TEMPLATE,), (70, 108): (SCAN_SPECIFIER_TEMPLATE,), (12, 46): (ASCII_INTEGER_TEMPLATE,), (20,): (SCAN_WHITESPACE_TEMPLATE,), (23, 33): (FORMAT_BUFFER_TEMPLATE,), (9, 22, 27): (SCAN_WRAPPER_TEMPLATE,),
                 (31, 57, 64, 85): (FORMAT_STREAM_TEMPLATE,), (12, 26): (PRINT_TEMPLATE,),
                 (4,): (OPEN_STREAM_TEMPLATE, UNBUFFERED_BYTE_TEMPLATE),
                 (9, 18): (CLOSE_STREAM_TEMPLATE,), (8,): (TELL_STREAM_TEMPLATE,),
                 (13,): (STREAM_MODE_TEMPLATE,), (4, 55): (ALLOCATE_STREAM_TEMPLATE,),
                 (14, 51): (TEXT_BYTE_TEMPLATE,), (10, 41, 79): (READ_BYTE_TEMPLATE,),
                 (12, 34, 76, 120): (REFILL_STREAM_TEMPLATE,),
                 (15, 71, 81, 137): (FLUSH_STREAM_TEMPLATE,),
                 (17, 61, 112, 171, 209, 231): (READ_ITEMS_TEMPLATE,),
                 (22, 66, 138, 147, 191, 221, 275, 309): (WRITE_ITEMS_TEMPLATE,),
                 (38, 43, 72, 108, 133, 152, 195, 258, 275, 321, 367): (SEEK_STREAM_TEMPLATE,),
                 (18, 38, 83, 135): (PARSE_MODE_TEMPLATE,),
                 (7, 31): (FLUSH_MASKED_TEMPLATE,),
                 (10, 24, 70, 89): (SET_DOS_ERROR_TEMPLATE,),
                 (6, 24, 46, 55, 65): (GET_HANDLE_FLAGS_TEMPLATE,),
                 (3, 21, 30, 49, 56, 76, 88, 111, 118, 125): (ALLOCATE_SLOT_TEMPLATE,),
                 (10, 22, 65, 124, 154, 167, 189): (OPEN_HANDLE_TEMPLATE,),
                 (7, 20): (OPEN_SHARED_TEMPLATE,),
                 (5, 29): (RELEASE_SLOT_TEMPLATE,),
                 (9, 38, 62, 75): (TEMP_NAME_TEMPLATE,),
                 (13, 57, 66, 83, 91, 107, 133, 141): (CLOSE_INTERNAL_TEMPLATE,)}
    if data not in templates[tuple(item.offset for item in bindings)]:
        raise ValueError("Only observed zero-addend mixed instruction templates are qualified")
    return Mixed32Fragment(data, bindings)


def _read_leaf(blob, symbol, bindings, leaf_segment=("_TEXT", "CODE"), expected_size=None, *, absolute=False, target_relative=False, mixed=False):
    """Allow one public contiguous leaf in an explicitly selected storage segment.

    Relocation-free callers retain the original rejection of EXTDEF/FIXUPP.
    Qualified callers accept only observed OMF32 location9 external forms:
    FLAT-relative calls or TARGET-frame absolute/relative operands, with no
    extra displacement, thread, or addend.
    """
    if sum((absolute, target_relative, mixed)) > 1:
        raise ValueError("Cannot mix qualified external extraction modes")
    if expected_size is not None and (leaf_segment != ("_DATA", "DATA") or
            type(expected_size) is not int or not 1 <= expected_size <= DATA_LEAF_LIMIT):
        raise ValueError("Expected DATA size must be a positive bounded integer")
    binding_symbols = list(dict.fromkeys(item.symbol for item in bindings)) if mixed else []
    split_layout = SPLIT_MIXED_LAYOUTS.get(tuple(item.offset for item in bindings)) if mixed else None
    external_batches = [(i, count) for i, (_, _, count) in enumerate(split_layout or ())
                        if i == 0 or count != split_layout[i-1][2]]
    expected_declarations = {0x80: 1, 0x8c: len(external_batches) if split_layout else 1, 0x91: 1}
    strict_character_writer = ((mixed and tuple(item.offset for item in bindings) in ((11, 44, 94, 138), (16,), (55,))) or
                               (target_relative and bindings[0].offset in (13, 17)))
    writer_comments = []
    initialized_bytes = 0
    names, segments, publics, chunks = [""], [], [], []
    public_groups = []
    groups, externals, fixups = [None], [None], []
    declarations = {0x80: 0, 0x8c: 0, 0x91: 0}
    cursor, ended, context, previous_tag = 0, False, None, None

    def index(data, at):
        value = data[at]
        if value & 0x80:
            return ((value & 0x7f) << 8) | data[at+1], at+2
        return value, at+1

    def name(data, at):
        count = data[at]
        if at+1+count > len(data):
            raise ValueError("Truncated OMF name")
        return data[at+1:at+1+count].decode("ascii"), at+1+count

    try:
        while cursor < len(blob):
            if ended or cursor+3 > len(blob):
                raise ValueError("Truncated OMF or bytes after MODEND")
            record_start, tag = cursor, blob[cursor]
            size = int.from_bytes(blob[cursor+1:cursor+3], "little")
            end = cursor+3+size
            if size < 1 or end > len(blob) or sum(blob[cursor:end]) & 255:
                raise ValueError("Invalid OMF record length/checksum")
            data = blob[cursor+3:end-1]
            cursor = end
            if bindings is not None:
                if record_start == 0 and tag != 0x80:
                    raise ValueError("Qualified module must start with THEADR")
                if tag in declarations:
                    declarations[tag] += 1
                    if declarations[tag] > expected_declarations[tag]:
                        raise ValueError("Duplicate qualified module declaration record")
            if tag == 0x80:  # THEADR
                if bindings is not None:
                    value, at = name(data, 0)
                    if not value or at != len(data):
                        raise ValueError("Invalid qualified THEADR name")
            elif tag == 0x88:  # COMENT attributes and class
                if strict_character_writer:
                    writer_comments.append(data)
                if bindings is not None and len(data) < 2:
                    raise ValueError("Truncated qualified COMENT header")
            elif tag == 0x96:  # LNAMES
                at = 0
                while at < len(data):
                    value, at = name(data, at)
                    names.append(value)
            elif tag == 0x99:  # SEGDEF32
                if data[0] >> 5 == 0 or not data[0] & 1 or data[0] & 2:
                    raise ValueError("Unsupported segment attributes")
                length = int.from_bytes(data[1:5], "little")
                segment_name, at = index(data, 5)
                kind, at = index(data, at)
                overlay, at = index(data, at)
                if at != len(data):
                    raise ValueError("Unexpected SEGDEF32 payload")
                if ((mixed and tuple(item.offset for item in bindings) in ((70, 108), (11, 44, 94, 138), (16,), (55,))) or
                        (target_relative and bindings[0].offset in (13, 17, 34))):
                    expected_attributes = 0x29 if not segments else 0xa9
                    if data[0] != expected_attributes or names[overlay]:
                        raise ValueError("Unexpected qualified segment attributes or overlay")
                segments.append((length, names[segment_name], names[kind], names[overlay]))
            elif tag == 0x91:  # PUBDEF32
                group, at = index(data, 0)
                segment, at = index(data, at)
                if segment == 0:
                    raise ValueError("Absolute public is not a leaf")
                while at < len(data):
                    value, at = name(data, at)
                    if at+4 > len(data):
                        raise ValueError("Truncated public offset")
                    offset = int.from_bytes(data[at:at+4], "little")
                    type_index, at = index(data, at+4)
                    if (bindings is not None or leaf_segment == ("_DATA", "DATA")) and type_index != 0:
                        raise ValueError("Unsupported qualified public type index")
                    publics.append((value, segment, offset))
                    public_groups.append(group)
                if bindings is not None and len(publics) != 1:
                    raise ValueError("Expected one nonempty qualified PUBDEF32")
            elif tag == 0xa1:  # LEDATA32
                segment, at = index(data, 0)
                if at+4 > len(data):
                    raise ValueError("Truncated LEDATA32 offset")
                offset = int.from_bytes(data[at:at+4], "little")
                payload = data[at+4:]
                if split_layout:
                    position = len(chunks)
                    if (position >= len(split_layout) or segment != 1 or
                            (offset, len(payload), len(externals)-1) != split_layout[position]):
                        raise ValueError("Unexpected split CODE record placement or external prefix")
                if expected_size is not None and len(payload) > expected_size-initialized_bytes:
                    raise ValueError("Initialized DATA exceeds the expected leaf bound")
                chunks.append((segment, offset, payload))
                initialized_bytes += len(payload)
                context = segment, offset, len(payload)
            elif tag == 0xa3 and leaf_segment == ("_DATA", "DATA") and expected_size is not None:
                # Qualified Watcom LIDATA32 shape: flat repetitions of one zero byte.
                segment, at = index(data, 0)
                if at+12 != len(data) or data[at+8:] != b"\0\0\x01\0":
                    raise ValueError("Only flat zero-byte LIDATA32 runs are qualified")
                offset = int.from_bytes(data[at:at+4], "little")
                repeat = int.from_bytes(data[at+4:at+8], "little")
                if (not 1 <= segment <= len(segments) or
                        segments[segment-1][:3] != (expected_size, "_DATA", "DATA")):
                    raise ValueError("LIDATA32 does not target the bounded DATA leaf")
                if (not repeat or offset > expected_size or repeat > expected_size-offset or
                        repeat > expected_size-initialized_bytes):
                    raise ValueError("LIDATA32 expansion exceeds the initialized DATA bound")
                chunks.append((segment, offset, bytes(repeat)))
                initialized_bytes += repeat
                context = None
            elif tag == 0x9a:  # GRPDEF; only binding mode needs its frame semantics
                if bindings is not None:
                    group_name, at = index(data, 0)
                    members = []
                    while at < len(data):
                        if data[at] != 0xff:
                            raise ValueError("Unsupported group member")
                        member, at = index(data, at+1)
                        if not 1 <= member <= len(segments):
                            raise ValueError("Unknown group segment")
                        members.append(member)
                    groups.append((names[group_name], tuple(members)))
            elif tag == 0x8c and bindings is not None:  # EXTDEF
                if not data:
                    raise ValueError("Expected a nonempty qualified EXTDEF")
                at = 0
                while at < len(data):
                    value, at = name(data, at)
                    type_index, at = index(data, at)
                    if not value or type_index != 0 or value in externals:
                        raise ValueError("Unsupported external declaration")
                    externals.append(value)
                if split_layout:
                    batch = external_batches[declarations[0x8c]-1]
                    if (len(chunks) != batch[0] or
                            externals != [None]+binding_symbols[:batch[1]]):
                        raise ValueError("Unexpected split external declaration batch")
            elif tag == 0x9d and bindings is not None:  # qualified FIXUPP32 form
                if context is None or previous_tag != 0xa1:
                    raise ValueError("FIXUPP32 has no LEDATA context")
                if mixed:
                    segment, offset, count = context
                    local_bindings = [item for item in bindings
                                      if offset <= item.offset and item.offset+4 <= offset+count]
                    symbols = binding_symbols[:split_layout[len(chunks)-1][2]] if split_layout else binding_symbols
                    if (not local_bindings or
                            any(not 0 <= item.offset-offset <= 255 for item in local_bindings)):
                        raise ValueError("Unsupported mixed LEDATA operand context")
                    expected = b"".join(bytes((0xe4 if item.kind == "abs32" else 0xa4,
                                               item.offset-offset, 0x56, binding_symbols.index(item.symbol)+1))
                                        for item in local_bindings)
                    if data != expected or externals != [None]+symbols:
                        raise ValueError("Unsupported wrapper FIXUPP32 sequence")
                    fixups.extend((segment, item.offset, item.symbol) for item in local_bindings)
                elif absolute or target_relative:
                    operand = 36 if absolute else bindings[0].offset
                    encoded = bytes((0xe4 if absolute else 0xa4, operand, 0x56, 1))
                    if data != encoded or len(externals) != 2:
                        raise ValueError("Unsupported TARGET-frame FIXUPP32 form")
                    segment, offset, count = context
                    if operand+4 > count:
                        raise ValueError("External operand lies outside LEDATA")
                    fixups.append((segment, offset+operand, externals[1]))
                else:
                    at = 0
                    while at < len(data):
                        op = data[at]
                        # 0xa4..0xa7: FIXUP, self-relative, 32-bit offset location9.
                        if op & 0xfc != 0xa4 or at+3 > len(data) or data[at+2] != 0x16:
                            raise ValueError("Unsupported rel32 FIXUPP32 form")
                        local = ((op & 3) << 8) | data[at+1]
                        frame, at = index(data, at+3)
                        target, at = index(data, at)
                        if (frame != 2 or frame >= len(groups) or groups[frame] != ("FLAT", ()) or
                                target != 1 or target >= len(externals)):
                            raise ValueError("Unknown or non-FLAT external frame/target")
                        segment, offset, count = context
                        if local+4 > count:
                            raise ValueError("Relative operand lies outside LEDATA")
                        fixups.append((segment, offset+local, externals[target]))
            elif tag == 0x8a:
                if data != b"\0":
                    raise ValueError("Unexpected OMF entry point")
                ended = True
            elif tag not in (0x80, 0x88):
                raise ValueError(f"Unsupported OMF record {tag:#x}; no declared binder")
            previous_tag = tag
        code_segments = [i+1 for i, (_, value, kind, _) in enumerate(segments)
                         if (value, kind) == leaf_segment]
        if strict_character_writer and writer_comments != [bytes.fromhex(value) for value in (
                "80a1", "809b33734f63", "80fe44010243", "80fe4f01", "809f6d6174683372")]:
            raise ValueError("Unexpected qualified COMENT sequence")
        if not ended or len(code_segments) != 1:
            raise ValueError(f"Expected one complete {leaf_segment[1]} leaf")
        code_index = code_segments[0]
        length = segments[code_index-1][0]
        if expected_size is not None and length != expected_size:
            raise ValueError("Declared DATA length differs from the expected leaf size")
        if expected_size is None and length > len(blob):
            raise ValueError(f"Initialized {leaf_segment[1]} size exceeds object payload")
        if publics != [(symbol, code_index, 0)] or any(
                size for i, (size, _, _, _) in enumerate(segments, 1) if i != code_index):
            raise ValueError("Unexpected public, nonzero entry offset, or data segment")
        code, written = bytearray(length), bytearray(length)
        for segment, offset, payload in chunks:
            if segment != code_index or offset+len(payload) > length:
                raise ValueError(f"LEDATA outside the {leaf_segment[1]} leaf")
            if any(written[offset:offset+len(payload)]):
                raise ValueError("Overlapping LEDATA")
            code[offset:offset+len(payload)] = payload
            written[offset:offset+len(payload)] = b"\1" * len(payload)
        if not length or not all(written):
            raise ValueError(f"Uninitialized {leaf_segment[1]} bytes")
        if bindings is not None:
            valid_chunks = ([(segment, offset, len(payload)) for segment, offset, payload in chunks] ==
                            [(code_index, offset, count) for offset, count, _ in split_layout]
                            if split_layout else len(chunks) == 1 and chunks[0][:2] == (code_index, 0))
            if (not valid_chunks or len(externals) != (len(binding_symbols)+1 if mixed else 2) or
                    declarations != expected_declarations):
                raise ValueError("Unexpected qualified external module shape")
            if absolute or target_relative or mixed:
                members = (2, 3, 4) if target_relative and (bindings[0].offset == 13 or
                        (bindings[0].offset == 8 and len(segments) == 4)) else (2, 3, 4, 5)
                expected_segments = [(0, "CONST", "DATA", ""), (0, "CONST2", "DATA", ""),
                                     (0, "_DATA", "DATA", "")]
                if len(members) == 4:
                    expected_segments.append((0, "_BSS", "BSS", ""))
                if (code_index != 1 or public_groups != [0] or
                        groups != [None, ("DGROUP", members)] or
                        segments[1:] != expected_segments):
                    raise ValueError("Unexpected qualified TARGET-frame module shape")
            elif len(groups) != 3 or public_groups != [2]:
                raise ValueError("Unexpected qualified relative module shape")
            expected = sorted((code_index, item.offset, item.symbol) for item in bindings)
            if sorted(fixups) != expected or set(externals[1:]) != {item.symbol for item in bindings}:
                raise ValueError("OMF external sites/symbols differ from declarations")
            for item in bindings:
                if item.offset+4 > length or code[item.offset:item.offset+4] != bytes(4):
                    raise ValueError("Unsupported external operand bounds/addend")
        return bytes(code)
    except (IndexError, UnicodeDecodeError) as error:
        raise ValueError("Malformed OMF index or name") from error
