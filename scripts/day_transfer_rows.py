"""Read the original feature rows in order from their locally verified transfer archive."""

import hashlib
import json
import tarfile
from contextlib import contextmanager


@contextmanager
def row_reader(path, archive_pin, prefix):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != archive_pin:
            raise ValueError("Transfer archive differs")
        f.seek(0)
        with tarfile.open(fileobj=f, mode="r|gz") as t:
            rows = (m for m in t if m.name.startswith(prefix))

            def take(name, expected):
                member = next(rows, None)
                if (
                    member is None
                    or member.name != name
                    or not member.isfile()
                    or member.size > 1_048_576
                ):
                    raise ValueError(
                        "Feature archive has a missing, oversized or out-of-order row"
                    )
                raw = t.extractfile(member).read()
                if hashlib.sha256(raw).hexdigest() != expected:
                    raise ValueError(
                        "Feature row differs from the original transfer inventory"
                    )
                return json.loads(raw)

            yield take
            if next(rows, None) is not None:
                raise ValueError("Unexpected trailing feature row")
