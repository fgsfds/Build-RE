"""Consumer-proved IFF identifiers, INI paths and complete Miles error fields."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES,require


@dataclass(frozen=True)
class ProtocolField:
    origin: int
    selector: int
    label: str
    role: str
    text: str

    @property
    def body(self):
        return self.text.encode('ascii')+(b'' if self.role=='tag' else b'\0')

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,MILES_PROTOCOL_TEXT_FIELD=self.selector)


def protocol_fields(release):
    require(release in RELEASES,'Unknown Miles protocol release')
    result=tuple(ProtocolField(origin,index,*field) for index,(origin,field) in
                 enumerate(zip(ORIGINS[release],FIELDS)))
    require(len(result)==25 and sum(len(f.body) for f in result)==619 and
            sha256(b''.join(f.body for f in result)).hexdigest()==BYTE_PIN and
            sha256(pack('<25I',*(f.origin for f in result))).hexdigest()==ORIGIN_PINS[release],
            'Miles field contents/order/placement differ from independent original pins')
    return result


def verify_fields(span,row,code=None):
    models=protocol_fields(row.get('release'))
    selector=row.get('field')
    require(type(selector) is int and 0<=selector<len(models),'Unknown Miles protocol field')
    model=models[selector]
    origin=span.get('object_relative_offset',span['offset'])
    expected=dict(offset=0,size=len(model.body),kind='miles_protocol_text_fields',release=row['release'],field=selector)
    require(span.get('object')==3 and span['source']=='miles_protocol_text.s' and
            origin==model.origin and span['size']==len(model.body) and span.get('bindings')==model.bindings and
            row==expected and span.get('data_ranges')==[expected] and not span['relocations'] and
            (code is None or code==model.body),
            'Miles fields, extent, bindings, fixups or full-span classification differ')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid physical-object page context')

FIELDS = (('dig_driver_allocation_failed', 'copy', 'Could not allocate memory for driver\n'),
 ('dig_driver_type_required', 'copy', '.DIG driver required\n'),
 ('dig_hardware_missing', 'copy', 'Digital sound hardware not found\n'),
 ('dig_dma_allocation_failed', 'copy', 'Could not allocate DMA buffers\n'),
 ('dig_sample_allocation_failed', 'copy', 'Could not allocate SAMPLE structures\n'),
 ('dig_timer_handles_exhausted', 'copy', 'Out of timer handles\n'),
 ('dig_driver_file_missing', 'copy', 'Driver file not found\n'),
 ('dig_ini_path', 'ini', 'DIG.INI'),
 ('dig_sample_handles_exhausted', 'copy', 'Out of sample handles\n'),
 ('xmi_catalog_group_tag', 'tag', 'CAT '),
 ('xmi_group_type', 'tag', 'XMID'),
 ('xmi_note_queue_overflow', 'copy', 'Internal note queue overflow\n'),
 ('xmi_driver_allocation_failed', 'copy', 'Could not allocate memory for driver\n'),
 ('xmi_driver_type_required', 'copy', '.MDI driver required\n'),
 ('xmi_hardware_missing', 'copy', 'XMIDI sound hardware not found\n'),
 ('xmi_sequence_allocation_failed', 'copy', 'Could not allocate SEQUENCE structures\n'),
 ('xmi_driver_file_missing', 'copy', 'Driver file not found\n'),
 ('xmi_ini_path', 'ini', 'MDI.INI'),
 ('xmi_sequence_handles_exhausted', 'copy', 'Out of sequence handles\n'),
 ('xmi_sequence_invalid', 'copy', 'Invalid XMIDI sequence\n'),
 ('xmi_branch_chunk_tag', 'tag', 'RBRN'),
 ('xmi_event_chunk_tag', 'tag', 'EVNT'),
 ('xmi_timbre_list_unavailable', 'copy', 'No timbres loaded\n'),
 ('xmi_init_timbre_install_failed', 'format', 'Driver could not install timbre bank %u, patch %u\n'),
 ('xmi_api_timbre_install_failed', 'format', 'Driver could not install timbre bank %u, patch %u\n'))
ORIGINS = dict(zip(RELEASES,((23540,
  23580,
  23604,
  23640,
  23708,
  23748,
  23772,
  23796,
  23836,
  23868,
  23876,
  23884,
  23916,
  23956,
  23980,
  24056,
  24120,
  24144,
  24184,
  24212,
  24244,
  24252,
  24260,
  24280,
  24332),
 (23048,
  23088,
  23112,
  23148,
  23216,
  23256,
  23280,
  23304,
  23344,
  23376,
  23384,
  23392,
  23424,
  23464,
  23488,
  23564,
  23628,
  23652,
  23692,
  23720,
  23752,
  23760,
  23768,
  23788,
  23840),
 (24096,
  24136,
  24160,
  24196,
  24264,
  24304,
  24328,
  24352,
  24392,
  24424,
  24432,
  24440,
  24472,
  24512,
  24536,
  24612,
  24676,
  24700,
  24740,
  24768,
  24800,
  24808,
  24816,
  24836,
  24888))))
BYTE_PIN = '3ecf07e6992f6f73d9d5f3321318142bc66cf2fc86c4b9e63709314637d43190'
ORIGIN_PINS = dict(zip(RELEASES,('474e20e1bb9d267b7853398384dacb7fb3e5dd7d8338d4aae9cf82de8a16e0f1',
 'a85fa741af3b7882d560f01a37a83cb5acb87694628840de16b4c167f73b44bb',
 '8de88557f07b4e664bcf88f3fb93b3e9bd69e0fa6dfe573cf53811d179780a41')))
