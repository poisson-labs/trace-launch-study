"""Version B: the study's policy over ``sealed_b.toml``, locked by digest.

``sealed_b.toml`` is the sealed file: it alone names the stage whose failure rate is doubled,
and nothing here prints its contents. The digest is the pre-registration's; the file is
hashed over its raw bytes before anything is read from it.
"""

import hashlib
import tomllib
from pathlib import Path

from trace_launch_study.policy import make_target

HERE = Path(__file__).resolve().parent
SEALED = HERE / "sealed_b.toml"
SEALED_SHA256 = "a83ebe9cd0c3fa6b7c7e5c7e22d2dc660c93b1b72ac0e33278f093b84fb4d691"

_raw = SEALED.read_bytes()
_found = hashlib.sha256(_raw).hexdigest()
if _found != SEALED_SHA256:
    raise RuntimeError(
        f"{SEALED.name} hashes to {_found}, but this registry carries {SEALED_SHA256}: the file "
        "was edited after it was locked, or the registry is stale"
    )
version_b = make_target(tomllib.loads(_raw.decode("utf-8"))["stages"])
