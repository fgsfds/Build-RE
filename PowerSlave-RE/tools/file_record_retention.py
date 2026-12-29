"""File literal retention with the whole bounded delimiter allocation unknown."""
from dataclasses import dataclass
from functools import lru_cache
from plain_text_data import restored_blocks
from remaining_literal_data import literals
from file_input_data import fields as file_fields
from pointer_bank_data import RELEASES,require
from xmidi_record_retention import Field,simulate

SOURCE='file_record_retention.asm'
KIND='file_record_retention'

@dataclass(frozen=True)
class Group:
    offset:int
    body:bytes
    provenance:tuple

def semantic_fields(release):
    require(release in RELEASES,'Unknown file retention release')
    blocks=restored_blocks(release);base=min(b.offset for b in blocks if b.module=='file_lib.c');end=base+432;fields=[]
    for b in blocks:
        at=b.offset
        for _,text in b.strings:
            body=text.encode('ascii')+b'\0'
            if base<=at<at+len(body)<=end:fields.append((at,body,'asciiz'))
            at+=len(body)
    fields += [(f.origin,f.body,'asciiz') for f in literals(release,'asciiz') if base<=f.origin<f.origin+len(f.body)<=end]
    fields += [(f.origin,f.body,'separator' if f.selector==3 else 'asciiz') for f in file_fields(release,'file_util_fields') if base<=f.origin<f.origin+len(f.body)<=end]
    fields=tuple(Field(a-base,b,k) for a,b,k in sorted(set(fields)))
    require(len(fields)==12 and fields[0].offset==0 and fields[-1].offset+len(fields[-1].body)==430 and
            sum(f.kind=='separator' for f in fields)==1 and
            sum(len(f.body) for f in fields if f.kind=='asciiz')==411,'File partial stream inventory differs')
    return base,fields

def derived_bytes(release):
    base,fields=semantic_fields(release);records,outputs,erased=simulate(fields)
    known={a:p for a,p in outputs.items() if p is not None};unknown=tuple(a for a,p in outputs.items() if p is None)
    require(len(records)==3 and len(known)==9 and sum(bool(p.value) for p in known.values())==8 and
            len(unknown)==6 and len(erased)==4,'File derived inventory differs')
    return base,known,unknown,erased

@lru_cache(maxsize=3)
def groups(release):
    base,derived,_,_=derived_bytes(release);result=[];positions=[]
    def append():
        if positions:result.append(Group(base+positions[0],bytes(derived[a].value for a in positions),tuple(derived[a] for a in positions)))
    for at in sorted(derived):
        if positions and at!=positions[-1]+1:append();positions=[]
        positions.append(at)
    append();return tuple(result)

def selected(variant,part):
    require(type(variant) is int and 0<=variant<len(RELEASES),'Invalid file variant')
    rows=groups(RELEASES[variant]);require(type(part) is int and 0<=part<len(rows),'Invalid file group')
    return rows[part]

def nasm_source(variant,part):
    return '; Generated prior complete literal writes; delimiter allocation stays unknown.\n    db '+', '.join(str(v) for v in selected(variant,part).body)+'\n'

def verify_span(span,code=None):
    b=span.get('bindings',{});require(set(b)=={'CODE_ORG','TEXT_VARIANT','FILE_RETENTION_PART'},'File bindings differ')
    row=selected(b['TEXT_VARIANT'],b['FILE_RETENTION_PART']);origin=span.get('object_relative_offset',span.get('offset'))
    expected=[dict(offset=0,size=len(row.body),kind=KIND)]
    require(span.get('source')==SOURCE and span.get('object')==3 and origin==row.offset and b['CODE_ORG']==origin and
            span.get('size')==len(row.body) and span.get('data_ranges')==expected and span.get('relocations')==[] and
            (code is None or code==row.body),'File retention context, extent or body differs')
    delta=span['offset']-origin;require(delta>=0 and delta%4096==0,'Invalid file physical context')
    return expected
