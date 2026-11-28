"""Start QuizFlow on this computer, with its own PostgreSQL cluster. Nothing is installed globally.

Manual testing (data kept outside the repo, in ../../quizflow-local next to the repo folder):
    cd backend
    uv run python scripts/run_local.py
    then open http://127.0.0.1:8000/teacher and http://127.0.0.1:8000/

Options:
    --reset-teacher-password   print a new teacher password
    --build                    rebuild the frontend first
    --e2e                      throwaway data for the browser tests; the teacher password
                               comes from QUIZFLOW_E2E_TEACHER_PASSWORD
    --lan                      also listen on this computer's private network address, so phones
                               on the same Wi-Fi can open the join link / QR code (bonus BF-03).
                               Anyone on that network can then reach the login page.
"""
from __future__ import annotations

import argparse
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
REPO = BACKEND.parent
DIST = REPO / "frontend" / "dist"
sys.path.insert(0, str(BACKEND))

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from argon2 import PasswordHasher  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from app.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402
from app.services import netinfo  # noqa: E402

DB_USER = "quizflow"
DB_NAME = "quizflow"


def require(tool: str) -> str:
    path = shutil.which(tool)
    if path is None:
        sys.exit(f"找不到 {tool}，請確認 PostgreSQL 的 bin 資料夾在 PATH 中。")
    return path


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def check_http_port(host: str, port: int) -> None:
    """Reject a duplicate launcher before changing any local database or configuration."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind((host, port))
        except OSError:
            sys.exit(f"無法使用埠 {port}。若 QuizFlow 已在執行，請回原啟動視窗停止，或用 --port 選擇其他埠。")


def build_frontend(force: bool) -> None:
    if DIST.joinpath("index.html").exists() and not force:
        return
    npm = shutil.which("npm") or sys.exit("找不到 npm，無法建置前端。")
    frontend = REPO / "frontend"
    if not frontend.joinpath("node_modules").exists():
        subprocess.run([npm, "ci"], cwd=frontend, check=True)
    subprocess.run([npm, "run", "build"], cwd=frontend, check=True)


def load_config(data: Path, e2e: bool, reset_password: bool) -> tuple[dict, str | None]:
    """Secrets live in the data folder, never in the repo. Returns a teacher password to show, if new."""
    path = data / "config.json"
    config = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    previous_verifier = config.get("teacher_verifier")
    shown = None
    config.setdefault("db_password", secrets.token_urlsafe(24))
    config.setdefault("secret_key", secrets.token_urlsafe(48))
    config.setdefault("pg_port", free_port() if e2e else 54330)
    if e2e:
        password = os.environ.get("QUIZFLOW_E2E_TEACHER_PASSWORD") or sys.exit("QUIZFLOW_E2E_TEACHER_PASSWORD 未設定")
        config["teacher_verifier"] = PasswordHasher().hash(password)
    elif reset_password or not previous_verifier:
        shown = secrets.token_urlsafe(9)
        config["teacher_verifier"] = PasswordHasher().hash(shown)
    data.mkdir(parents=True, exist_ok=True)
    # Keep database credentials across failed starts, but commit a new
    # teacher password only once the server can actually announce it.
    persisted = config.copy()
    if shown:
        if previous_verifier:
            persisted["teacher_verifier"] = previous_verifier
        else:
            persisted.pop("teacher_verifier", None)
    save_config(data, persisted)
    return config, shown


def save_config(data: Path, config: dict) -> None:
    path = data / "config.json"
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(config, indent=2), encoding="utf-8")
    temporary.replace(path)


def start_postgres(data: Path, config: dict) -> tuple[Path, bool]:
    pgdata = data / "pgdata"
    if not pgdata.exists():
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as handle:
            handle.write(config["db_password"])
            pwfile = handle.name
        try:
            subprocess.run(
                [require("initdb"), "-D", str(pgdata), "-U", DB_USER, "--auth=scram-sha-256", f"--pwfile={pwfile}", "-E", "UTF8", "--locale=C"],
                check=True,
                stdout=subprocess.DEVNULL,
            )
        finally:
            os.unlink(pwfile)
    running = subprocess.run([require("pg_ctl"), "-D", str(pgdata), "status"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    started_here = running.returncode != 0
    if started_here:
        options = f"-p {config['pg_port']} -c listen_addresses=127.0.0.1"
        subprocess.run(
            [require("pg_ctl"), "-D", str(pgdata), "-w", "-l", str(data / "postgres.log"), "-o", options, "start"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return pgdata, started_here


def stop_postgres(pgdata: Path) -> None:
    subprocess.run([require("pg_ctl"), "-D", str(pgdata), "-w", "-m", "fast", "stop"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def prepare_database(config: dict) -> str:
    base = f"user={DB_USER} password={config['db_password']} host=127.0.0.1 port={config['pg_port']}"
    with psycopg.connect(f"{base} dbname=postgres", autocommit=True) as connection:
        exists = connection.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,)).fetchone()
        if not exists:
            connection.execute(f"CREATE DATABASE {DB_NAME}")
    url = f"postgresql+psycopg://{DB_USER}:{config['db_password']}@127.0.0.1:{config['pg_port']}/{DB_NAME}"
    alembic = Config(str(BACKEND / "alembic.ini"))
    alembic.set_main_option("script_location", str(BACKEND / "migrations"))
    alembic.attributes["database_url"] = url
    command.upgrade(alembic, "head")
    return url


class LocalServer(uvicorn.Server):
    """Announce the URLs only after app startup and socket binding succeed."""

    def __init__(self, config: uvicorn.Config, ready: Callable[[], None]) -> None:
        super().__init__(config)
        self.ready = ready

    async def startup(self, sockets: list[socket.socket] | None = None) -> None:
        await super().startup(sockets=sockets)
        if self.started:
            self.ready()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--e2e", action="store_true")
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--reset-teacher-password", action="store_true")
    parser.add_argument("--lan", action="store_true")
    args = parser.parse_args()

    origins = [f"http://127.0.0.1:{args.port}", f"http://localhost:{args.port}"]
    host, join_base = "127.0.0.1", None
    if args.lan:
        found = netinfo.lan_addresses()
        if found:
            host, join_base = "0.0.0.0", f"http://{found[0]}:{args.port}"
            origins += [f"http://{address}:{args.port}" for address in found]
        else:
            print("找不到區網位址（10.x、172.16-31.x、192.168.x），只在本機啟動，不提供 QR。")
    check_http_port(host, args.port)
    build_frontend(args.build)
    data = Path(tempfile.mkdtemp(prefix="quizflow-e2e-")) if args.e2e else REPO.parent / "quizflow-local"
    config, shown = load_config(data, args.e2e, args.reset_teacher_password)
    pgdata, started_postgres_here = start_postgres(data, config)
    try:
        url = prepare_database(config)
        settings = Settings(
            database_url=url,
            secret_key=config["secret_key"],
            teacher_password_verifier=config["teacher_verifier"],
            workbook_dir=str(data / "workbooks"),
            allowed_origins=tuple(origins),
            join_base_url=join_base,
            static_dir=str(DIST),
            # Optional native-Sheets login; see docs/GOOGLE-SHEETS-SETUP.md. Values come
            # from the shell, never from the repo.
            google_client_id=os.environ.get("QUIZFLOW_GOOGLE_CLIENT_ID") or None,
            google_client_secret=os.environ.get("QUIZFLOW_GOOGLE_CLIENT_SECRET") or None,
            google_redirect_uri=os.environ.get("QUIZFLOW_GOOGLE_REDIRECT_URI") or None,
            google_picker_api_key=os.environ.get("QUIZFLOW_GOOGLE_PICKER_API_KEY") or None,
            google_project_number=os.environ.get("QUIZFLOW_GOOGLE_PROJECT_NUMBER") or None,
        )
        def announce_ready() -> None:
            if shown:
                save_config(data, config)
            print(f"QuizFlow：教師端 http://127.0.0.1:{args.port}/teacher　學生端 http://127.0.0.1:{args.port}/", flush=True)
            print(f"資料位置：{data}", flush=True)
            if join_base:
                print(f"區網模式：手機請連 {join_base}/（同一個 Wi-Fi）；同網路的人都能看到登入頁", flush=True)
            if shown:
                print(f"教師密碼（只顯示這一次，請記下）：{shown}", flush=True)
            print("使用期間請保留這個視窗。要結束時，按 Ctrl+C。", flush=True)

        server_config = uvicorn.Config(create_app(settings), host=host, port=args.port, log_level="warning")
        LocalServer(server_config, announce_ready).run()
    finally:
        # An instance may reuse an already running isolated cluster. Never stop a
        # database this invocation did not start, even if HTTP startup fails.
        if started_postgres_here:
            stop_postgres(pgdata)
        if args.e2e:
            shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":
    main()
