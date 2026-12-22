Import("env")
import os
import subprocess
import time
import sys
import serial
import serial.tools.list_ports

NORMAL_PORT = "COM3"
BOOTLOADER_PORT = "COM4"
TIMEOUT_S = 20

def get_ports():
    return [p.device for p in serial.tools.list_ports.comports()]

def wait_for_port(port, timeout=TIMEOUT_S):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if port in get_ports():
            return round(timeout - (deadline - time.time()), 1)
        time.sleep(0.3)
    return None

def before_upload(source, target, env):
    ports = get_ports()
    if BOOTLOADER_PORT in ports:
        print(f"\n[pre-upload] {BOOTLOADER_PORT} already in bootloader mode - ready!")
        return
    if NORMAL_PORT in ports:
        print(f"\n[pre-upload] Triggering bootloader via 1200bps touch on {NORMAL_PORT}...")
        try:
            ser = serial.Serial()
            ser.port = NORMAL_PORT
            ser.baudrate = 1200
            ser.dtr = False
            ser.open()
            time.sleep(0.1)
            ser.close()
        except Exception as e:
            # Native USB CDC often throws here but the touch still works - continue waiting
            print(f"[pre-upload] Touch sent (port closed with: {e})")
        print(f"[pre-upload] Waiting for {BOOTLOADER_PORT}...")
        elapsed = wait_for_port(BOOTLOADER_PORT)
        if elapsed is not None:
            print(f"[pre-upload] {BOOTLOADER_PORT} appeared after {elapsed}s - ready!")
            time.sleep(0.5)
        else:
            print(f"[pre-upload] ERROR: {BOOTLOADER_PORT} did not appear within {TIMEOUT_S}s!")
    else:
        print(f"[pre-upload] ERROR: Neither {NORMAL_PORT} nor {BOOTLOADER_PORT} found!")

def esptool_watchdog_reset(env):
    """Reset the chip out of the ROM loader without pressing RST.

    `flash-id` with --after watchdog-reset only resets; nothing is written.
    Verified on the board: loader on COM9 -> app back on COM8. The OSError(22)
    at the end of the esptool run is expected (the USB port re-enumerates).
    """
    port = (env.subst("$UPLOAD_PORT") or "").strip()
    if not port:
        print("[post-upload] no $UPLOAD_PORT, skipping watchdog reset")
        return False
    py = env.subst("$PYTHONEXE")
    pkg = ""
    try:
        pkg = env.PioPlatform().get_package_dir("tool-esptoolpy") or ""
    except Exception as e:
        print(f"[post-upload] cannot locate tool-esptoolpy: {e}")
    esptool = os.path.join(pkg, "esptool.py") if pkg else ""
    if not esptool or not os.path.exists(esptool):
        print("[post-upload] esptool.py not found, skipping watchdog reset")
        return False
    cmd = [py, esptool, "--chip", "esp32s3", "--port", port,
           "--before", "no-reset", "--after", "watchdog-reset", "flash-id"]
    print(f"\n[post-upload] resetting chip via esptool watchdog-reset on {port} (no RST press)")
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        out = (res.stdout or "") + (res.stderr or "")
    except Exception as e:
        print(f"[post-upload] watchdog reset failed to run: {e}")
        return False
    for line in out.strip().splitlines()[-3:]:
        print(f"[post-upload]   {line}")
    return "watchdog" in out.lower()

def after_upload(source, target, env):
    reset_ok = esptool_watchdog_reset(env)
    if reset_ok:
        print("[post-upload] Flash done! Chip was reset by watchdog - no RST press needed.")
    else:
        print("[post-upload] Flash done! Press RST on the board if the app does not start.")
    print(f"[post-upload] Waiting for {NORMAL_PORT} to appear (max {TIMEOUT_S}s)...")
    elapsed = wait_for_port(NORMAL_PORT)
    if elapsed is not None:
        print(f"[post-upload] {NORMAL_PORT} appeared after {elapsed}s - opening monitor!")
    else:
        print(f"[post-upload] WARNING: {NORMAL_PORT} did not appear within {TIMEOUT_S}s. Try pressing RST.")

env.AddPreAction("upload", before_upload)
env.AddPostAction("upload", after_upload)
