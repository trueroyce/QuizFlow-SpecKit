
import socket
from types import SimpleNamespace

import pytest

from scripts import run_local
from scripts.run_local import check_http_port


def test_http_preflight_rejects_an_existing_listener():
    with socket.socket() as running:
        running.bind(("127.0.0.1", 0))
        running.listen()
        port = running.getsockname()[1]
        with pytest.raises(SystemExit, match=f"無法使用埠 {port}"):
            check_http_port("127.0.0.1", port)
        assert running.getsockname() == ("127.0.0.1", port)


def test_http_preflight_releases_its_probe_socket():
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]
    check_http_port("127.0.0.1", port)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", port))


def test_postgres_start_reports_an_existing_cluster_is_not_owned(tmp_path, monkeypatch):
    pgdata = tmp_path / "pgdata"
    pgdata.mkdir()
    monkeypatch.setattr(run_local, "require", lambda tool: tool)
    commands = []

    def already_running(command, **kwargs):
        commands.append(command)
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(run_local.subprocess, "run", already_running)
    assert run_local.start_postgres(tmp_path, {"pg_port": 54330}) == (pgdata, False)
    assert commands == [["pg_ctl", "-D", str(pgdata), "status"]]
