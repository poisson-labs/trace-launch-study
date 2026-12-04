"""Version A: the study's policy over ``rates_a.toml``, locked by digest.

The digest is the Trace Launch Study pre-registration's. The file is hashed over its raw
bytes before anything is read from it; any edit, a comment included, refuses the import.
"""

import hashlib
import tomllib
from pathlib import Path

from trace_launch_study.policy import make_target

HERE = Path(__file__).resolve().parent
RATES = HERE / "rates_a.toml"
RATES_SHA256 = "10d5a391069e51fa2be57181bf87ef6fb41f295f96280170d78f751899248e8f"

_raw = RATES.read_bytes()
_found = hashlib.sha256(_raw).hexdigest()
if _found != RATES_SHA256:
    raise RuntimeError(
        f"{RATES.name} hashes to {_found}, but this registry carries {RATES_SHA256}: the file "
        "was edited after it was locked, or the registry is stale"
    )
version_a = make_target(tomllib.loads(_raw.decode("utf-8"))["stages"])
