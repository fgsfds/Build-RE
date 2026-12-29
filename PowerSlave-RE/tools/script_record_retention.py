"""Derive script literal record tails from semantic writes and reservation rules."""
from dataclasses import dataclass
from functools import lru_cache
from plain_text_data import restored_blocks
from diagnostics_state_data import diagnostics
from pointer_bank_data import RELEASES,require

SOURCE='script_record_retention.asm'
KIND='script_record_retention'
PAYLOAD=192-5
RESERVATION=16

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
    require(release in RELEASES,'Unknown script release')
    fields=[]
    for block in restored_blocks(release):
        if block.module!='scriplib.c':continue
        at=block.offset
        for _,text in block.strings:
            body=text.encode('ascii')+b'\0';fields.append((at,body));at+=len(body)
    fields += [(f.origin,f.body) for f in diagnostics(release) if f.selector>=28]
    fields=sorted(fields);base=fields[0][0]
    relative=tuple((a-base,b) for a,b in fields)
    require(len(relative)==21 and sum(len(b) for _,b in relative)==813 and
            relative[-1][0]+len(relative[-1][1])==842,'Script semantic stream differs')
    return base,relative

def record_schedule(fields):
    start=position=high=0;records=[]
    def flush():
        nonlocal start,high
        if high>start:records.append((start,high))
        start=position;high=start
    for origin,body in fields:
        require(position<=origin and origin-position<=3 and origin%4==0 and
                body.endswith(b'\0') and b'\0' not in body[:-1],
                'Script literal origin, termination or minimal alignment differs')
        position=origin;remaining=len(body);first=True
        while remaining:
            count=min(29 if first else 40,remaining);first=False
            if position-start+RESERVATION>PAYLOAD:flush()
            for _ in range(count):
                if position-start+1>PAYLOAD:flush()
                position+=1;high=max(high,position)
            remaining-=count
    flush()
    return tuple(records)

def derived_bytes(release):
    base,fields=semantic_fields(release);records=record_schedule(fields)
    known={a+i:v for a,b in fields for i,v in enumerate(b)}
    require(len(known)==813,'Script semantic fields overlap')
    buffer=[None]*PAYLOAD;derived={};unknown=[]
    for lo,hi in records:
        require(0<hi-lo<=PAYLOAD,'Script record exceeds payload')
        for a in range(lo,hi):
            if a in known:buffer[a-lo]=PriorWrite(known[a],a,lo)
        for a in range(lo,hi):
            if a in known:continue
            previous=buffer[a-lo]
            if previous is None:unknown.append(a);continue
            require(previous.record_start<lo,'Script byte has no prior semantic write')
            derived[a]=previous
    require(len(records)==5 and len(derived)==22 and len(unknown)==7 and
            sum(bool(p.value) for p in derived.values())==21,'Script derived inventory differs')
    return base,derived,tuple(unknown)

@lru_cache(maxsize=3)
def groups(release):
    base,derived,_=derived_bytes(release);result=[];positions=[]
    def append():
        if positions:result.append(Group(base+positions[0],bytes(derived[a].value for a in positions),tuple(derived[a] for a in positions)))
    for a in sorted(derived):
        if positions and a!=positions[-1]+1:append();positions=[]
        positions.append(a)
    append()
    return tuple(result)

def selected(variant,part):
    require(type(variant) is int and 0<=variant<len(RELEASES),'Invalid script variant')
    rows=groups(RELEASES[variant])
    require(type(part) is int and 0<=part<len(rows),'Invalid script group')
    return rows[part]

def nasm_source(variant,part):
    return '; Generated from prior semantic writes and computed record schedule.\n    db '+', '.join(str(v) for v in selected(variant,part).body)+'\n'

def verify_span(span,code=None):
    b=span.get('bindings',{})
    require(set(b)=={'CODE_ORG','TEXT_VARIANT','SCRIPT_RETENTION_PART'},'Script bindings differ')
    row=selected(b['TEXT_VARIANT'],b['SCRIPT_RETENTION_PART'])
    origin=span.get('object_relative_offset',span.get('offset'))
    expected=[dict(offset=0,size=len(row.body),kind=KIND)]
    require(span.get('source')==SOURCE and span.get('object')==3 and origin==row.offset and b['CODE_ORG']==origin and
            span.get('size')==len(row.body) and span.get('data_ranges')==expected and span.get('relocations')==[] and
            (code is None or code==row.body),'Script retention context, extent or body differs')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid script physical context')
    return expected
