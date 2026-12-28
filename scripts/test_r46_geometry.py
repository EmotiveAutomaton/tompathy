"""Actor identities in the masked workstation archive. No clip access."""

import pytest
from r46_geometry import actor_key


def test_preserve_opaque_prefix_across_different_utterances():
    key = "s" + "0123456789abcdef" + "89abcdef"
    a = actor_key("crema", f"one/{key}_first.wav")
    assert a == ("crema", key)
    assert a == actor_key("crema", f"two/{key}_second.wav")
    assert a != actor_key("crema", f"one/{key[:-1]}0_first.wav")


def test_same_actor_in_speech_and_song():
    assert actor_key("song", "b-08.wav") == actor_key("speech", "a-08.wav")
    assert actor_key("song", "b-08.wav") == ("ravdess", "08")


@pytest.mark.parametrize(
    "tag,member",
    [
        ("crema", "1234_clip.wav"),
        ("crema", "x" + "0" * 23 + "_clip.wav"),
        ("crema", "x" + "0" * 24 + ".wav"),
        ("crema", "x" + "g" * 24 + "_clip.wav"),
        ("song", "clip-8.wav"),
        ("speech", "08.wav"),
        ("care", "clip-08.wav"),
    ],
)
def test_fail_closed_on_unbound_keys(tag, member):
    with pytest.raises(ValueError, match="Unrecognized actor key"):
        actor_key(tag, member)
