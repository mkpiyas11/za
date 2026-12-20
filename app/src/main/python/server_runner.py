import asyncio
import os
import shutil
import sys
import threading
import traceback

_started = False
_lock = threading.Lock()
_last_error = ""


def get_last_error():
    if not _last_error:
        return ""
    lines = _last_error.strip().splitlines()
    return lines[-1] + "\n\n" + "\n".join(lines[-10:])


def _seed_file(src_dir, dst_dir, filename):
    src = os.path.join(src_dir, filename)
    dst = os.path.join(dst_dir, filename)
    if os.path.isfile(src) and not os.path.exists(dst):
        try:
            shutil.copy2(src, dst)
        except Exception:
            pass


def _run(data_dir):
    global _last_error
    try:
        if not sys.argv:
            sys.argv = ["app.py"]
        os.environ["PORT"] = "20002"
        os.environ["HOME"] = data_dir
        os.makedirs(os.path.join(data_dir, "teams"), exist_ok=True)

        # Seed default users.json into writable app data dir on first launch
        src_dir = os.path.dirname(os.path.abspath(__file__))
        _seed_file(src_dir, data_dir, "users.json")

        import app as piy_app
        piy_app.WEB_HOST = "127.0.0.1"
        piy_app.WEB_PORT = 20002

        for attr, rel in (
            ("TEAMS_DIR", "teams"),
            ("ACCOUNTS_FILE", "accounts.json"),
            ("TOKEN_CACHE_FILE", "token_cache.json"),
            ("DEVICES_FILE", "devices.json"),
            ("GLORY_FILE", "glory.json"),
            ("CLAN_HISTORY_FILE", "clan_history.json"),
            ("USERS_FILE", "users.json"),
            ("COUPONS_FILE", "coupons.json"),
            ("NOTICES_FILE", "notices.json"),
        ):
            if hasattr(piy_app, attr):
                setattr(piy_app, attr, os.path.join(data_dir, rel))

        asyncio.run(piy_app.main())
    except BaseException:
        _last_error = traceback.format_exc()
        traceback.print_exc()


def start_in_thread(data_dir):
    global _started
    with _lock:
        if _started:
            return
        _started = True
        t = threading.Thread(target=_run, args=(data_dir,), daemon=True)
        t.start()
