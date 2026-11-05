"""T009: immutable workbook storage and its failure modes (docs/failure-migration.md)."""
from __future__ import annotations

import errno
import hashlib
import shutil

import pytest

from app.storage import workbooks
from app.storage.workbooks import (
    InvalidStorageKey,
    SourceHashMismatch,
    SourceMissing,
    StorageUnavailable,
    WorkbookStore,
)
from tests.harness import fixture_workbook

DATA = b"PK fake workbook bytes"
SHA = hashlib.sha256(DATA).hexdigest()


@pytest.fixture
def store(tmp_path):
    return WorkbookStore(tmp_path / "volume")


def stored_files(store):
    return [p for p in store.root.rglob("*") if p.is_file()]


def test_put_returns_a_content_hash_key_and_reads_back(store):
    stored = store.put(DATA)
    assert stored.key == SHA and stored.sha256 == SHA and stored.size == len(DATA)
    assert store.read(stored.key, SHA) == DATA


def test_official_template_round_trips_byte_for_byte(store):
    data = fixture_workbook("軟工期末專案_單題_範例.xlsx").read_bytes()
    stored = store.put(data)
    assert store.read(stored.key, stored.sha256) == data


def test_same_content_reuses_one_file(store):
    assert store.put(DATA).key == store.put(DATA).key
    assert len(stored_files(store)) == 1


def test_stored_file_is_read_only(store):
    stored = store.put(DATA)
    with pytest.raises(PermissionError):
        store.path_for(stored.key).write_bytes(b"overwrite")


def test_put_never_replaces_a_damaged_existing_source(store):
    stored = store.put(DATA)
    path = store.path_for(stored.key)
    path.chmod(0o600)
    path.write_bytes(b"tampered")
    with pytest.raises(SourceHashMismatch):
        store.put(DATA)
    assert path.read_bytes() == b"tampered"


def test_missing_source_is_reported_not_recreated(store):
    stored = store.put(DATA)
    path = store.path_for(stored.key)
    path.chmod(0o600)
    path.unlink()
    with pytest.raises(SourceMissing):
        store.read(stored.key, SHA)
    assert not path.exists()


def test_changed_source_is_rejected(store):
    stored = store.put(DATA)
    path = store.path_for(stored.key)
    path.chmod(0o600)
    path.write_bytes(b"tampered")
    with pytest.raises(SourceHashMismatch):
        store.read(stored.key, SHA)


def test_read_rejects_a_different_expected_hash(store):
    stored = store.put(DATA)
    with pytest.raises(SourceHashMismatch):
        store.read(stored.key, "0" * 64)


@pytest.mark.parametrize(
    "key",
    ["../secret", "..\\secret", "C:\\Windows\\x", "/etc/passwd", "abc", "G" * 64, SHA.upper(), SHA + "/x", ""],
)
def test_keys_cannot_escape_the_volume(store, key):
    with pytest.raises(InvalidStorageKey):
        store.read(key, SHA)


def test_disk_full_leaves_no_partial_file_and_keeps_existing_sources(store, monkeypatch):
    kept = store.put(b"existing source")

    def no_space(_fd):
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr(workbooks.os, "fsync", no_space)
    with pytest.raises(StorageUnavailable):
        store.put(DATA)
    monkeypatch.undo()

    assert [p.name for p in stored_files(store)] == [kept.key]
    assert store.read(kept.key, kept.sha256) == b"existing source"
    with pytest.raises(SourceMissing):
        store.read(SHA, SHA)


def test_failed_rename_leaves_no_partial_file(store, monkeypatch):
    def fail(*_args):
        raise OSError(errno.EIO, "I/O error")

    monkeypatch.setattr(workbooks.os, "replace", fail)
    with pytest.raises(StorageUnavailable):
        store.put(DATA)
    monkeypatch.undo()
    assert stored_files(store) == []


def test_ensure_ready_creates_the_volume_and_checks_it_is_writable(store):
    store.ensure_ready()
    assert store.root.is_dir()
    assert stored_files(store) == []


def test_ensure_ready_fails_clearly_when_the_volume_is_a_file(tmp_path):
    blocked = tmp_path / "file"
    blocked.write_bytes(b"x")
    with pytest.raises(StorageUnavailable):
        WorkbookStore(blocked).ensure_ready()


def test_restored_copy_reads_back_and_detects_damage(store, tmp_path):
    """Backup drill from docs/backup-restore-runbook.md."""
    stored = store.put(DATA)
    backup = tmp_path / "backup"
    shutil.copytree(store.root, backup)

    restored = WorkbookStore(backup)
    assert restored.read(stored.key, stored.sha256) == DATA
    assert restored.verify_all({stored.key: stored.sha256}) == []

    path = restored.path_for(stored.key)
    path.chmod(0o600)
    path.unlink()
    assert restored.verify_all({stored.key: stored.sha256}) == [stored.key]
