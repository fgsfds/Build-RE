"""Generate only prior-semantic-write retention for zone and Miles records."""
from dataclasses import dataclass
from functools import lru_cache
from plain_text_data import restored_blocks
from diagnostics_state_data import diagnostics
from miles_protocol_data import protocol_fields
from remaining_literal_data import literals
from pointer_bank_data import RELEASES,require
from watcom_data_alignment import ARCHIVED_CONST_LAYOUTS

SOURCE='sdk_record_retention.asm'
KIND='sdk_record_retention'
# Independently archived CONST record extents, not byte-value tables.
RECORDS={
    'zone.c':((0,187),(187,374),(374,561),(561,737),(740,927),(927,1105),(1105,1207)),
    'ailss.c':((0,173),(173,360),(360,363)),
}
EXPECTED={'zone.c':(1176,28,0),'ailss.c':(345,11,7)}

@dataclass(frozen=True)
class PriorWrite:
    value:int
    source_offset:int
    record_start:int

@dataclass(frozen=True)
class Group:
    owner:str
    offset:int
    body:bytes
    provenance:tuple

def derived_bytes(release,owner):
    require(release in RELEASES and owner in RECORDS,'Unknown SDK retention context')
    [(name,base,extent)]=[r for r in ARCHIVED_CONST_LAYOUTS[release] if r[0]==owner]
    require(extent==RECORDS[owner][-1][1],'SDK contribution extent differs')
    fields=[(b.offset,b.body) for b in restored_blocks(release)]
    if owner=='zone.c':fields += [(f.origin,f.body) for f in diagnostics(release)]
    else:
        fields += [(f.origin,f.body) for f in protocol_fields(release)]
        fields += [(f.origin,f.body) for bank in ('asciiz','fixed') for f in literals(release,bank)]
    fields=sorted((a-base,body) for a,body in fields if base<=a<a+len(body)<=base+extent)
    known={a+i:value for a,body in fields for i,value in enumerate(body)}
    require(sum(len(body) for _,body in fields)==len(known),'Overlapping semantic SDK writes')
    eligible={a for (lo,body),(hi,_) in zip(fields,fields[1:])
        if body[-1]==0 and 0<hi-lo-len(body)<=3 and hi%4==0
        for a in range(lo+len(body),hi)}
    buffer=[None]*187;derived={};unknown=[]
    for start,end in RECORDS[owner]:
        require(0<end-start<=len(buffer),'Invalid SDK record extent')
        for at in range(start,end):
            if at in known:buffer[at-start]=PriorWrite(known[at],at,start)
            elif at not in eligible:buffer[at-start]=None
        for at in range(start,end):
            if at in known:continue
            previous=buffer[at-start]
            if previous is None:unknown.append(at);continue
            require(at in eligible and previous.record_start<start,'SDK byte lacks prior semantic provenance')
            derived[at]=previous
    require((len(known),len(derived),len(unknown))==EXPECTED[owner],'SDK known/derived/unknown extent differs')
    require(all(value.value for value in derived.values()),'Expected nonzero retained SDK bytes')
    return base,derived,tuple(unknown)

@lru_cache(maxsize=3)
def groups(release):
    result=[]
    for owner in RECORDS:
        base,derived,_=derived_bytes(release,owner);positions=[]
        def append():
            if positions:result.append(Group(owner,base+positions[0],bytes(derived[a].value for a in positions),tuple(derived[a] for a in positions)))
        for at in sorted(derived):
            if positions and at!=positions[-1]+1:append();positions=[]
            positions.append(at)
        append()
    require(sum(len(g.body) for g in result)==39,'SDK retained total differs')
    return tuple(result)

def selected(variant,part):
    require(type(variant) is int and 0<=variant<len(RELEASES),'Invalid SDK variant')
    rows=groups(RELEASES[variant])
    require(type(part) is int and 0<=part<len(rows),'Invalid SDK retention part')
    return rows[part]

def nasm_source(variant,part):
    return '; Generated prior-semantic-write retention only.\n    db '+', '.join(str(v) for v in selected(variant,part).body)+'\n'

def verify_span(span,code=None):
    b=span.get('bindings',{})
    require(set(b)=={'CODE_ORG','TEXT_VARIANT','SDK_RETENTION_PART'},'SDK bindings differ')
    row=selected(b['TEXT_VARIANT'],b['SDK_RETENTION_PART'])
    origin=span.get('object_relative_offset',span.get('offset'))
    expected=[dict(offset=0,size=len(row.body),kind=KIND)]
    require(span.get('source')==SOURCE and span.get('object')==3 and origin==row.offset and b['CODE_ORG']==origin and
        span.get('size')==len(row.body) and span.get('data_ranges')==expected and span.get('relocations')==[] and
        (code is None or code==row.body),'SDK retention origin/body/extent/classification differs')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid SDK retention physical context')
    return expected
