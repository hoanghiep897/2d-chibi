"""Cast registry. Add a new file in this folder and merge its CAST dict here."""

from .dc import CAST as DC
from .marvel import CAST as MARVEL

CAST = {**MARVEL, **DC}
GROUPS = {"marvel": tuple(MARVEL), "dc": tuple(DC)}
