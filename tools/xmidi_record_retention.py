"""Retain only known literal writes; discard complete bounded XMIDI tag slots."""
from dataclasses import dataclass
from functools import lru_cache
from plain_text_data import restored_blocks
from miles_protocol_data import protocol_fields
from remaining_literal_data import literals
from pointer_bank_data import RELEASES,require

SOURCE='xmidi_record_retention.asm'
KIND='xmidi_record_retention'
PAYLOAD=192-5
MAX_REQUEST=16

@dataclass(frozen=True)
class Field:
    offset:int
    body:bytes
    kind:str

@dataclass(frozen=True)
class PriorWrite:
    value:int
    source_offset:int
    record_start:int

@dataclass(frozen=True)
class Group:
    offset:int
    body:bytes
    provenance:tuple

def semantic_fields(release):
    require(release in RELEASES,'Unknown XMIDI release')
    fixed=literals(release,'fixed');[form]=[f for f in fixed if f.body==b'FORM']
    base=form.origin;end=base+524;fields=[]
    for block in restored_blocks(release):
        at=block.offset
        for _,text in block.strings:
            body=text.encode('ascii')+b'\0'
            if base<=at<at+len(body)<=end:fields.append((at,body,'asciiz'))
            at+=len(body)
    fields += [(f.origin,f.body,'fixed' if f.role=='tag' else 'asciiz') for f in protocol_fields(release) if base<=f.origin<f.origin+len(f.body)<=end]
    fields += [(f.origin,f.body,'fixed' if bank=='fixed' else 'asciiz') for bank in ('asciiz','fixed') for f in literals(release,bank) if base<=f.origin<f.origin+len(f.body)<=end]
    fields=tuple(Field(a-base,b,k) for a,b,k in sorted(set(fields)))
    require(len(fields)==21 and fields[0].offset==0 and fields[-1].offset+len(fields[-1].body)==523 and
            sum(f.kind=='fixed' for f in fields)==6 and
            sum(len(f.body) for f in fields if f.kind=='asciiz')==455,'XMIDI semantic field inventory differs')
    return base,fields

def simulate(fields):
    start=position=high=0;records=[];buffer=[None]*PAYLOAD;outputs={};pending=[];erased=[]
    def flush():
        nonlocal start,high,pending
        if high>start:
            records.append((start,high))
            for at,p in pending:
                if at<high:outputs[at]=p
        start=position;high=start;pending=[]
    def reserve(count):
        if position-start+count>PAYLOAD:flush()
    def write(value,origin):
        nonlocal position,high
        reserve(1)
        buffer[position-start]=PriorWrite(value,origin,start)
        position+=1;high=max(high,position)
    for i,f in enumerate(fields):
        require(position<=f.offset,'Overlapping XMIDI semantic fields')
        if position<f.offset:
            require(f.offset-position<=3 and f.offset%4==0,'Unbounded XMIDI gap')
            for at in range(position,f.offset):
                require(at>=start,'Invalid XMIDI record gap')
                p=buffer[at-start] if at-start<PAYLOAD else None
                require(p is None or p.record_start<start,'XMIDI gap lacks prior semantic provenance')
                pending.append((at,p))
            position=f.offset
        if f.kind in ('fixed','separator'):
            prefix,extent=(4,8) if f.kind=='fixed' else (2,4)
            require(len(f.body)==prefix and i+1<len(fields),'Invalid bounded prefix')
            following=fields[i+1].offset
            require(following-f.offset==extent and following-start+MAX_REQUEST<=PAYLOAD,
                    'Unclassified slot might force a record flush')
            # Conservatively erase the entire slot, including its four already
            # known prefix bytes. No tag value or presumed NUL is a producer.
            for at in range(position,following):buffer[at-start]=None;erased.append(at)
            position=following
        else:
            require(f.kind=='asciiz' and f.body.endswith(b'\0') and b'\0' not in f.body[:-1],
                    'XMIDI field is not a complete terminated literal')
            consumed=0;first=True
            while consumed<len(f.body):
                count=min(29 if first else 40,len(f.body)-consumed);first=False
                reserve(MAX_REQUEST)
                for k in range(count):write(f.body[consumed+k],f.offset+consumed+k)
                consumed+=count
    flush()
    return tuple(records),outputs,tuple(erased)

def derived_bytes(release):
    base,fields=semantic_fields(release);records,outputs,erased=simulate(fields)
    known={a:p for a,p in outputs.items() if p is not None}
    unknown=tuple(a for a,p in outputs.items() if p is None)
    require(len(records)==3 and len(known)==11 and len(unknown)==9 and len(erased)==48 and
            all(p.value for p in known.values()),'XMIDI derived inventory differs')
    return base,known,unknown,erased

@lru_cache(maxsize=3)
def groups(release):
    base,derived,_,_=derived_bytes(release);result=[];positions=[]
    def append():
        if positions:result.append(Group(base+positions[0],bytes(derived[a].value for a in positions),tuple(derived[a] for a in positions)))
    for at in sorted(derived):
        if positions and at!=positions[-1]+1:append();positions=[]
        positions.append(at)
    append()
    return tuple(result)

def selected(variant,part):
    require(type(variant) is int and 0<=variant<len(RELEASES),'Invalid XMIDI variant')
    rows=groups(RELEASES[variant])
    require(type(part) is int and 0<=part<len(rows),'Invalid XMIDI group')
    return rows[part]

def nasm_source(variant,part):
    return '; Generated from prior complete literal writes only.\n    db '+', '.join(str(v) for v in selected(variant,part).body)+'\n'

def verify_span(span,code=None):
    b=span.get('bindings',{})
    require(set(b)=={'CODE_ORG','TEXT_VARIANT','XMIDI_RETENTION_PART'},'XMIDI bindings differ')
    row=selected(b['TEXT_VARIANT'],b['XMIDI_RETENTION_PART']);origin=span.get('object_relative_offset',span.get('offset'))
    expected=[dict(offset=0,size=len(row.body),kind=KIND)]
    require(span.get('source')==SOURCE and span.get('object')==3 and origin==row.offset and b['CODE_ORG']==origin and
            span.get('size')==len(row.body) and span.get('data_ranges')==expected and span.get('relocations')==[] and
            (code is None or code==row.body),'XMIDI body, origin, size or classification differs')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid XMIDI physical context')
    return expected
