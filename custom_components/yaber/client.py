"""Local Android 9 Yaber NL5H00X controls. No arbitrary shell service."""
import re
import time
from xml.etree import ElementTree as ET

from adb_shell.adb_device import AdbDeviceTcp
from .commands import INTENTS, KEYS, SOURCES

PLAYER = "com.newlink.nlsource/"
POWER = "com.zhiying.powerservice/"
MENU = "com.zhiying.sourceui/"


def button(xml, resource, label):
    if "<hierarchy" not in xml or "</hierarchy>" not in xml:
        raise ValueError("Missing dialog")
    root = ET.fromstring(xml[xml.index("<hierarchy"):xml.index("</hierarchy>")+12])
    rows = [n for n in root.iter("node") if n.get("resource-id") == resource
            and n.get("text", "").casefold() == label.casefold() and n.get("enabled") == "true"]
    if len(rows) != 1:
        raise ValueError("No unique matching button")
    if resource.startswith(POWER[:-1]+":") and not any(
        n.get("text", "").strip().lower() == "shutdown the projector?" for n in root.iter("node")
    ):
        raise ValueError("Wrong power dialog")
    x, y, right, bottom = map(int, re.findall(r"\d+", rows[0].get("bounds", "")))
    if not (x < right and y < bottom):
        raise ValueError("Invalid button")
    return (x + right) // 2, (y + bottom) // 2


class Projector:
    def __init__(self, host):
        self.dev = AdbDeviceTcp(host, 5555, default_transport_timeout_s=4)

    def shell(self, command):
        return self.dev.shell(command).strip()

    def focus(self):
        return self.shell("dumpsys window windows | grep mCurrentFocus")

    def video(self):
        return self.shell("logcat -d -v epoch -s SourcePlayerMainActivity:D | grep -E 'HDMI0000C3.*onVideo(Available|Unavailable)' | tail -1")

    def tap(self, package, name, label):
        x, y = button(self.shell("uiautomator dump /dev/tty"), package[:-1]+":id/"+name, label)
        if package not in self.focus():
            raise ValueError("Dialog closed")
        self.shell(f"input tap {x} {y}")

    def execute(self, action):
        try:
            if not self.dev.connect(auth_timeout_s=3) or self.shell("getprop ro.product.model") != "NL5H00X":
                raise ValueError("Not a supported Yaber")
            if action == "status":
                return self.status()
            if action == "off":
                if POWER not in self.focus():
                    if "mWakefulness=Awake" not in self.shell("dumpsys power | grep mWakefulness="):
                        raise ValueError("Not awake")
                    self.shell("input keyevent KEYCODE_POWER")
                    time.sleep(2)
                if POWER not in self.focus():
                    raise ValueError("No shutdown dialog")
                self.tap(POWER, "ok", "Ok")
                return
            if POWER in self.focus():
                raise ValueError("Shutdown in progress")
            if action in KEYS:
                self.shell("input keyevent KEYCODE_" + KEYS[action])
                return
            if action in INTENTS:
                _, intent, package = INTENTS[action]
                result = self.shell(f"am start -W -a {intent} -p {package}")
                if "Status: ok" not in result:
                    raise ValueError("Activity not available")
                return
            if action in ("mute_on", "mute_off"):
                desired = action == "mute_on"
                if self.audio()["muted"] is None:
                    raise ValueError("Mute state unknown")
                if self.audio()["muted"] != desired:
                    self.shell("input keyevent KEYCODE_VOLUME_MUTE")
                    time.sleep(.4)
                if self.audio()["muted"] != desired:
                    raise ValueError("Mute not confirmed")
                return
            if isinstance(action, int) and not isinstance(action, bool) and 0 <= action <= 100:
                self.shell(f"media volume --stream 3 --set {action}")
                if self.audio()["volume"] != action:
                    raise ValueError("Volume not confirmed")
                return
            for source, key in SOURCES.items():
                if action == key:
                    return self.select(source)
            raise ValueError("Unknown command")
        finally:
            self.dev.close()

    def audio(self):
        raw = self.shell("media volume --stream 3 --get; dumpsys audio | grep -A2 '^- STREAM_MUSIC:'")
        volume = re.search(r"volume is (\d+) in range \[0\.\.100\]", raw)
        muted = re.search(r"Muted: (true|false)", raw)
        return {"volume": int(volume[1]) if volume else None,
                "muted": muted[1] == "true" if muted else None}

    def status(self):
        focus = self.focus()
        source = "Menü" if "hisilauncher" in focus else None
        signal = None
        if PLAYER in focus:
            current = self.shell("dumpsys tv_input | grep 'inputId:'")
            if "HDMI0000C3" in current:
                source = "HDMI 1"
                event = self.video()
                signal = "onVideoAvailable" in event if event else None
            elif "HiCvbsTvInputService" in current:
                source = "AV"
            elif "HiHdmiTvInputService" in current:
                source = "HDMI 2"
        app = re.search(r"u\d+ ([\w.]+)/", focus)
        return {"source": source, "video": signal, "dialog": POWER in focus,
                "app": app[1] if app else None, **self.audio()}

    def select(self, source):
        before = self.video() if source == "HDMI 1" else None
        if PLAYER in self.focus():
            self.shell("input keyevent KEYCODE_HOME")
            time.sleep(1.5)
        self.shell("am start -W -a com.zhiying.SOURCE_UI")
        self.tap(MENU, "source_name", source.replace(" ", ""))
        for _ in range(12):
            time.sleep(1)
            if source == "HDMI 1":
                event = self.video()
                if event == before or "onVideoAvailable" not in event:
                    continue
            status = self.status()
            if status["source"] == source and (source != "HDMI 1" or status["video"]):
                return
        raise ValueError(f"{source} not confirmed, check signal")
