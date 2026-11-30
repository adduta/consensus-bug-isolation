import pytest

from scripts.check_redisraft_isolation_raw import normalize_artifact_hashes


def test_platform_separator_changes_preserve_hash_identity():
    assert normalize_artifact_hashes({'0\\tlc_0.log': 'original'}) == {
        '0/tlc_0.log': 'original'}
    assert normalize_artifact_hashes({'0\\tlc_0.log': 'changed'}) != {
        '0/tlc_0.log': 'original'}
    assert normalize_artifact_hashes(None) is None


def test_colliding_artifact_names_are_not_silently_merged():
    with pytest.raises(ValueError, match='Duplicate normalized'):
        normalize_artifact_hashes({'0/tlc_0.log': 'a', '0\\tlc_0.log': 'a'})
