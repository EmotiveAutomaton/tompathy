import hashlib

import numpy as np
from w39_week42_need_auc import clear, need_code


def test_original_need_dictionary_codes():
    from day_need import NEEDS
    for expected, label in enumerate(NEEDS):
        assert need_code(label,NEEDS)==expected


def test_clear_uses_no_outputs_from_the_held_fold():
    rng = np.random.default_rng(11)
    writer = np.repeat([str(i) for i in range(35)], 3)
    plain = rng.normal(size=(105, 2))
    x = plain @ rng.normal(size=(2, 9)) + rng.normal(size=(105, 9))
    a = clear(x, plain, writer)
    order = sorted(
        set(writer),
        key=lambda k: hashlib.sha256(("R42:TP88:fold:" + k).encode()).digest(),
    )
    held = np.isin(writer, order[::5])
    alt = x.copy()
    alt[held] += 80
    np.testing.assert_allclose(clear(alt, plain, writer)[held] - a[held], 80)
    weight = rng.normal(size=(9, 2))
    np.testing.assert_allclose(clear(x @ weight, plain, writer), a @ weight, atol=1e-12)
