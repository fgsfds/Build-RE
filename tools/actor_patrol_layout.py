"""Complete patrol objects and their control graphs under both Watcom kits."""
from typing import NamedTuple


class Patrol(NamedTuple):
    main: str
    symbol: str
    ENTRY: int
    LENGTH: int
    data_sites: int
    shape: tuple[int, int]  # basic blocks and direct transfers
    code: str
    records: str


# The two compilers agree on CODE and all symbolic fields before binding.
# Keep the physical order explicit for the independent link comparison.
UNITS = (
    Patrol('ptrl23', 'profile_two_mode_three_', 0x16aa8, 1651, 106, (98, 88),
           '9a14321ec683260483f160fa28d7f67031d331928f7f64636a0322e4ad598535',
           '49ce4788a1124de41a43c26da66f8fb8d1a0a027d209d1a6f514f7882e2e1ef6'),
    Patrol('ptrl24', 'profile_two_mode_four_', 0x1711b, 1641, 106, (95, 87),
           'a9bb841351969cdaeb936b869236844e16d0eee852e7d818af04cc041f04b301',
           'a97e33434099ed637b33b0f977e9dde284cd6430771897a8916fa51267a62045'),
    Patrol('ptrl25', 'profile_two_mode_five_', 0x17784, 1573, 95, (95, 87),
           '2eed42597f123e53d2dec106c0414cc96351751296b73deb1b7e465300a1f70f',
           'ef3e645cc5cf623970e1ce678b3fb66aa39a76e0a15a8f781dc441dc8c8d9696'),
    Patrol('ptrl15', 'profile_one_mode_five_', 0x17da9, 1573, 95, (95, 87),
           '54959d542a4288d337430dbe0afb884fe6825ada23c8479652d41b98057f79e4',
           'f1d80cfc99371f580f5ac2b0db9793338bb172157d8cda237f134eaacc1ea643'),
    Patrol('ptrl14', 'profile_one_mode_four_', 0x183ce, 1641, 106, (95, 87),
           'a90646f14501b3c8862328651c13e6cf597e01a44cacf64c17e28f0ee7176826',
           '56bac966973635ca3690c1f0799472660eb2f9749e12697087005cfab7b73410'),
    Patrol('ptrl13', 'profile_one_mode_three_', 0x18a37, 1651, 106, (98, 88),
           'a4eb01976a68e5ea6c68aca6f84477c38d782a6766cd50057a661fa1fedc2d1a',
           'fde73b67af034c7da921f7af912836b3caca8d57db882d9c0ebc1298a313aebc'),
    Patrol('ptrl16', 'profile_one_mode_six_', 0x190aa, 1544, 93, (96, 88),
           '1497381eff01ff9c664c722f2ea6b314509c89db3a2b79d7c9694fa3ceb3bfd7',
           '0468a89ac48a300bf264d9e7d6bcd766cc1b141604d19301a9912c7bb0a52e88'),
)
PATROLS = {p.symbol: p for p in UNITS}
