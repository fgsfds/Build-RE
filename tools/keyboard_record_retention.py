"""Derive only literal-proven record-buffer reuse; unknown state stays unknown."""
from dataclasses import dataclass
from keyboard_names import restored_names, VARIANTS, require
from watcom_data_alignment import KEYBOARD_CONST_ORIGINS, KEYBOARD_CONST_SIZE, KEYBOARD_RECORD_ENDS

SOURCE = 'keyboard_record_retention.asm'
KIND = 'keyboard_record_retention'
OMF_RECORD_CAPACITY = 192
OMF_CONST_HEADER_SIZE = 5

@dataclass(frozen=True)
class LiteralByte:
    value: int
    source_offset: int
    record_start: int

@dataclass(frozen=True)
class RetainedGroup:
    offset: int
    body: bytes
    provenance: tuple

def derived_bytes(release):
    require(release in VARIANTS,'Unknown keyboard retention release')
    base = KEYBOARD_CONST_ORIGINS[release]
    literals = {f.offset-base+i: value for f in restored_names(release).fields for i,value in enumerate(f.body)}
    require(all(0<=a<KEYBOARD_CONST_SIZE for a in literals),'Literal outside CONST')
    ends = (*KEYBOARD_RECORD_ENDS,KEYBOARD_CONST_SIZE)
    starts = (0, *((end+3)&~3 for end in KEYBOARD_RECORD_ENDS))
    buffer = [None]*(OMF_RECORD_CAPACITY-OMF_CONST_HEADER_SIZE)
    determined = {}; unknown = []
    for start,end in zip(starts,ends):
        require(0<end-start<=len(buffer),'Invalid record extent')
        for at,value in literals.items():
            if start<=at<end:buffer[at-start] = LiteralByte(value,at,start)
        for at in range(start,end):
            if at in literals:continue
            value = buffer[at-start]
            if value is None:unknown.append(at);continue
            require(value.record_start<start,'Retained byte lacks prior literal provenance')
            determined[at] = value
    require(len(determined)==37 and len(unknown)==134,'Symbolic keyboard extent differs')
    require(sum(bool(x.value) for x in determined.values())==25,'Retained nonzero extent differs')
    return base,determined,tuple(unknown)

def groups(release):
    base,derived,_ = derived_bytes(release);result=[];positions=[]
    for at in sorted(derived):
        if positions and at!=positions[-1]+1:
            result.append(RetainedGroup(base+positions[0],bytes(derived[a].value for a in positions),tuple(derived[a] for a in positions)))
            positions=[]
        positions.append(at)
    if positions:result.append(RetainedGroup(base+positions[0],bytes(derived[a].value for a in positions),tuple(derived[a] for a in positions)))
    return tuple(result)

def selected(variant,part):
    require(type(variant) is int and 0<=variant<len(VARIANTS),'Invalid retention variant')
    rows=groups(VARIANTS[variant])
    require(type(part) is int and 0<=part<len(rows),'Invalid retention part')
    return rows[part]

def nasm_source(variant,part):
    row=selected(variant,part)
    return '; Algorithmic prior-literal buffer reuse; no unknown initial bytes.\n    db '+', '.join(str(b) for b in row.body)+'\n'

def verify_span(span,code=None):
    bindings=span.get('bindings',{})
    require(set(bindings)=={'CODE_ORG','TEXT_VARIANT','RETENTION_PART'},'Retention bindings differ')
    row=selected(bindings['TEXT_VARIANT'],bindings['RETENTION_PART'])
    origin=span.get('object_relative_offset',span.get('offset'))
    expected=[dict(offset=0,size=len(row.body),kind=KIND)]
    require(span.get('source')==SOURCE and span.get('object')==3 and origin==row.offset and
            bindings['CODE_ORG']==origin and span.get('size')==len(row.body) and
            span.get('data_ranges')==expected and span.get('relocations')==[] and
            (code is None or code==row.body),'Retention origin/body/extent/classification differs')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid retention physical page context')
    return expected
