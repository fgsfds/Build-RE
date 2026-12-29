"""Published gradient-file pointers and three named RGB tint state dwords."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES,require

GRADIENT_FILES = ('normal.rmp','nodim.rmp','torch.rmp','notorch.rmp','brite.rmp','redbrite.rmp','grnbrite.rmp')
GRADIENT_ORDER = GRADIENT_FILES+GRADIENT_FILES[:5]
ORIGINS = dict(zip(RELEASES,(26072,25872,26624)))
STRING_ORIGINS = dict(zip(RELEASES,((832,843,853,863,875,885,898),
                                  (840,851,861,871,883,893,906),
                                  (772,783,793,803,815,825,838))))
BYTE_PINS = dict(zip(RELEASES,('40fc355b4263b297213b61d9c2bfadac007980b272482375176909bf4e6f85e0',
    '92ecbc2d3ff8bea3a7d5cca97cf16b9c693f2fbd5d43034d065a760180cb5eaf',
    'd0499f76a567094f49ca492dfcf1cc31c100889312b2af6c2cea5788f30f08e2')))
ORIGIN_PIN = 'e2cc3b06ef5b480e0bf6bef8de77d91438e56f0b75c467875399219708479927'


@dataclass(frozen=True)
class PaletteFields:
    origin: int
    targets: tuple

    @property
    def body(self):
        addresses = dict(zip(GRADIENT_FILES,self.targets))
        return pack('<12I',*(addresses[name] for name in GRADIENT_ORDER))+pack('<3i',0,0,0)

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,**{'GRAD_'+name.replace('.','_'):target
                    for name,target in zip(GRADIENT_FILES,self.targets)})

    @property
    def relocations(self):
        addresses = dict(zip(GRADIENT_FILES,self.targets))
        return [[index*4,7,0,3,addresses[name],(self.origin+index*4)//4096]
                for index,name in enumerate(GRADIENT_ORDER)]


def palette_fields(release):
    require(release in RELEASES,'Unknown light palette release')
    model = PaletteFields(ORIGINS[release],STRING_ORIGINS[release])
    require(len(model.body) == 60 and sha256(model.body).hexdigest() == BYTE_PINS[release] and
            sha256(pack('<3I',*(ORIGINS[r] for r in RELEASES))).hexdigest() == ORIGIN_PIN,
            'Light palette fields/order/placement differ from independent original pins')
    return model


def verify_fields(span,row,code=None):
    model = palette_fields(row.get('release'))
    origin = span.get('object_relative_offset',span['offset'])
    expected = dict(offset=0,size=60,kind='light_palette_fields',release=row['release'])
    require(span.get('object') == 3 and span['source'] == 'light_palette_data.s' and
            origin == model.origin and span['size'] == 60 and span.get('bindings') == model.bindings and
            row == expected and span.get('data_ranges') == [expected] and (code is None or code == model.body),
            'Light palette fields, placement, bindings or whole-span classification differ')
    delta = span['offset']-origin
    require(delta >= 0 and delta%4096 == 0,'Invalid physical-object page context')
    expected_relocations = [record[:5]+[record[5]+delta//4096] for record in model.relocations]
    require(span['relocations'] == expected_relocations,'Light palette needs all exact six-field descriptors')
