"""Cast registry. Add a new file in this folder and merge its CAST dict here."""

from .dc import CAST as DC
from .doi_thuong import CAST as DOI_THUONG
from .marvel import CAST as MARVEL

CAST = {**MARVEL, **DC, **DOI_THUONG}
GROUPS = {"marvel": tuple(MARVEL), "dc": tuple(DC), "doi_thuong": tuple(DOI_THUONG)}
