"""Consumer-proved file/utility fields and named DOS input state."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES,require

FILE_FIELDS = (('file_close_error', 'asciiz', 'Unable to close file\n'),
 ('file_read_error',
  'asciiz',
  'File read failure read only %ld bytes out of %ld from file %s'),
 ('file_write_error',
  'asciiz',
  'File write failure writing %ld bytes to file %s'),
 ('environment_path_separator', 'asciiz', '\\'),
 ('filename_base_limit_error', 'asciiz', 'Filename base of %s > 8 chars'),
 ('directory_name_limit_error',
  'asciiz',
  'ERROR : Directory name can only be %d characters long.\n'),
 ('free_null_pointer_error',
  'asciiz',
  'SafeFree : Tried to free a freed pointer\n'),
 ('error_shutdown_active', 'uint32', 0))
INPUT_FIELDS = (('_nLocalPlayer', 'i32', 0),
 ('_nNetPlayerCount', 'i32', 0),
 ('_nNetMoves', 'i32', 0),
 ('_lLocalButtons', 'i32', 0),
 ('_lLocalCodes', 'i32', 0),
 ('_nInputStack', 'i16', 0),
 ('_lStartupTime', 'i32', 0))
ORIGINS = {'file_util_fields': {'exhumed-eu-retail': (18568,
                                            18592,
                                            18656,
                                            18704,
                                            18708,
                                            18740,
                                            16892,
                                            44712),
                      'powerslave-1996-09-24-modified': (19616,
                                                         19640,
                                                         19704,
                                                         19752,
                                                         19756,
                                                         19788,
                                                         17940,
                                                         45648),
                      'powerslave-us-retail': (19060,
                                               19084,
                                               19148,
                                               19196,
                                               19200,
                                               19232,
                                               17384,
                                               45144)},
 'input_state_fields': {'exhumed-eu-retail': (28552,
                                              28556,
                                              28564,
                                              28568,
                                              28572,
                                              28576,
                                              28580),
                        'powerslave-1996-09-24-modified': (29272,
                                                           29276,
                                                           29284,
                                                           29288,
                                                           29292,
                                                           29296,
                                                           29300),
                        'powerslave-us-retail': (28752,
                                                 28756,
                                                 28764,
                                                 28768,
                                                 28772,
                                                 28776,
                                                 28780)}}
BODY_PINS = {'file_util_fields': 'fdfbfa4d453551c47e30ee25856dd8d867b418489662ef039bd5c26daf6d54fb',
 'input_state_fields': '659d36ca563ba4622daabb36a71dafaf6060cdcbf89bb12e75426198496d272c'}
ORIGIN_PINS = {'file_util_fields': {'exhumed-eu-retail': 'cabb22daa9e13bd98dd74551a3b051fe460c72781612568749ae9f5aafa0cd90',
                      'powerslave-1996-09-24-modified': '6fb8cfc46695f1bd5fbf2d6bb8d6bbd93984c33ea80e5fb89be104be8153059b',
                      'powerslave-us-retail': '0ebc98e9ec422bd17449b82df895e2b5d9743c94b9a3a6ce86e23f2e15f12758'},
 'input_state_fields': {'exhumed-eu-retail': '632201f5646677a9ae4fc977e6acb94547c542dc06bba19edfae63ab26e3ef67',
                        'powerslave-1996-09-24-modified': 'a0b8aa2c254a067e80ad6393eeb3a43d175d821a9937c44c49d82e9c57c65c46',
                        'powerslave-us-retail': '1b984222ea875465fdcfaa4f41d4a34076a79d6a3a082ca2afe8095ad19281c8'}}

GROUPS = {
    'file_util_fields': ('file_util_fields.s','FILE_UTIL_FIELD',FILE_FIELDS,266),
    'input_state_fields': ('input_state_fields.s','INPUT_STATE_FIELD',INPUT_FIELDS,26),
}


@dataclass(frozen=True)
class Field:
    origin: int
    selector: int
    label: str
    body: bytes
    source: str
    selector_name: str

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,**{self.selector_name:self.selector})


def fields(release,kind):
    require(release in RELEASES and kind in GROUPS,'Unknown file/input field release or kind')
    source,selector,declarations,total=GROUPS[kind]
    result=[]
    for index,(origin,(label,datatype,value)) in enumerate(zip(ORIGINS[kind][release],declarations)):
        body=value.encode('ascii')+b'\0' if datatype=='asciiz' else pack({'uint32':'<I','i32':'<i','i16':'<h'}[datatype],value)
        result.append(Field(origin,index,label,body,source,selector))
    require(len(result)==len(declarations) and sum(len(f.body) for f in result)==total and
            sha256(b''.join(f.body for f in result)).hexdigest()==BODY_PINS[kind] and
            sha256(pack('<'+str(len(result))+'I',*(f.origin for f in result))).hexdigest()==ORIGIN_PINS[kind][release],
            'File/input declarations or placement differ from independent original pins')
    return tuple(result)


def verify_fields(span,row,code=None):
    kind=row.get('kind')
    models=fields(row.get('release'),kind)
    selector=row.get('field')
    require(type(selector) is int and 0<=selector<len(models),'Unknown file/input field selector')
    model=models[selector]
    origin=span.get('object_relative_offset',span['offset'])
    expected=dict(offset=0,size=len(model.body),kind=kind,release=row['release'],field=selector)
    require(span.get('object')==3 and span['source']==model.source and origin==model.origin and
            span['size']==len(model.body) and span.get('bindings')==model.bindings and row==expected and
            span.get('data_ranges')==[expected] and not span['relocations'] and
            (code is None or code==model.body),
            'File/input fields, extent, bindings, fixups or complete classification differ')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid physical-object page context')
