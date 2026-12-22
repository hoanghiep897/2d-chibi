"""Cast registry. Add a new file in this folder and merge its CAST dict here."""

from .dc import CAST as DC
from .doi_thuong import CAST as DOI_THUONG
from .marvel import CAST as MARVEL
from .marvel2 import CAST as MARVEL2
from .marvel3 import CAST as MARVEL3

CAST = {**MARVEL, **MARVEL2, **MARVEL3, **DC, **DOI_THUONG}
GROUPS = {"marvel": tuple(MARVEL) + tuple(MARVEL2) + tuple(MARVEL3), "dc": tuple(DC), "doi_thuong": tuple(DOI_THUONG)}
