"""Tiny random models and synthetic records only. No corpus or cache reads."""

from types import SimpleNamespace

import pytest
import r46_transfer as transfer
import torch


def test_real_cpu_cache_and_mask_with_two_architectures():
    from transformers import (
        LlamaConfig,
        LlamaForCausalLM,
        Qwen2Config,
        Qwen2ForCausalLM,
    )

    torch.set_num_threads(1)
    torch.manual_seed(1446)
    for config, cls in [
        (LlamaConfig, LlamaForCausalLM),
        (Qwen2Config, Qwen2ForCausalLM),
    ]:
        cfg = config(
            vocab_size=16,
            hidden_size=16,
            intermediate_size=32,
            num_hidden_layers=1,
            num_attention_heads=2,
            num_key_value_heads=2,
        )
        model = cls(cfg).cpu().eval()
        with pytest.MonkeyPatch.context() as m:
            m.setattr(transfer, "LIMIT", 6)
            args = ([[1, 2], [1, 2, 3, 4]], [191, 192], 0, 11, lambda: None)
            forward = transfer.sample(model, *args)
            assert all(t and max(t) < 11 for t in forward)
            assert forward == transfer.sample(model, *args)
            assert (
                forward[0]
                == transfer.sample(model, [[1, 2]], [191], 0, 11, lambda: None)[0]
            )


def test_finished_row_receives_no_extra_tokens():
    def model(**kwargs):
        x = torch.zeros((2, 1, 5))
        x[:, 0, 4] = 10000
        x[0, 0, 0] = 500
        x[1, 0, 1 if kwargs["past_key_values"] is None else 0] = 500
        return SimpleNamespace(logits=x, past_key_values=True)

    assert transfer.sample(model, [[1], [1, 1]], [17, 18], 0, 4, lambda: None) == [
        [0],
        [1, 0],
    ]


def test_no_more_tokens_after_owner_stop():
    def check():
        raise RuntimeError("fixture stop")

    with pytest.raises(RuntimeError, match="fixture stop"):
        transfer.sample(None, [[1]], [9], 0, 4, check)


def test_changed_row_changed_seeds_and_short_generation_are_rejected():
    class Tok:
        def __len__(self):
            return 12

        def decode(self, tokens, skip_special_tokens):
            return "".join(str(i) for i in tokens if i != 0)

    spec = {"eos": 0}
    ids = [[1], [2], [3], [4]]
    req = {k: ("prompt", i) for i, k in enumerate(transfer.g.SAFE)}
    x = {
        "binding": transfer.g.h(spec),
        "index": 123,
        "seconds": 0.1,
        "requests": transfer.g.h(list(req.items())),
        "tokensIn": transfer.g.h(ids),
        "lengths": dict.fromkeys(req, 1),
        "values": {
            k: {"ids": [1, 0], "textPin": transfer.lane.string_pin("1")} for k in req
        },
    }

    def verify(index=123):
        return transfer.verify_menu(x, spec, "smol", 269, index, req, ids, Tok())

    assert verify() == (0, 4, 0, 0, 8)
    with pytest.raises(AssertionError):
        verify(124)
    with pytest.raises(AssertionError):
        transfer.verify_menu(
            x, spec, "smol", 269, 123, dict(req, ac=("prompt", 99)), ids, Tok()
        )
    x["values"]["ac"]["ids"] = [1]
    with pytest.raises(AssertionError):
        verify()


def test_no_repeated_or_short_roster():
    row = (268, {"id": "fake"}, False)
    with pytest.raises(ValueError, match="Repeated"):
        transfer.menus([row] * 1198, 268)
    with pytest.raises(ValueError, match="Unexpected"):
        transfer.menus([row], 268)
