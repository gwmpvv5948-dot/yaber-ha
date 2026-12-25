"""Fixed intents and key codes for NL5H00X."""
SOURCES = {"HDMI 1": "hdmi", "HDMI 2": "hdmi2", "AV": "av"}
KEYS = {
    "up": "DPAD_UP", "down": "DPAD_DOWN", "left": "DPAD_LEFT",
    "right": "DPAD_RIGHT", "ok": "DPAD_CENTER", "back": "BACK",
    "home": "HOME", "menu": "MENU", "volume_up": "VOLUME_UP",
    "volume_down": "VOLUME_DOWN", "mute": "VOLUME_MUTE",
    "play_pause": "MEDIA_PLAY_PAUSE", "play": "MEDIA_PLAY",
    "pause": "MEDIA_PAUSE", "stop_media": "MEDIA_STOP",
    "next": "MEDIA_NEXT", "previous": "MEDIA_PREVIOUS",
    "rewind": "MEDIA_REWIND", "fast_forward": "MEDIA_FAST_FORWARD",
}
SETTINGS = "com.zhiying.settings"
AUTO = "com.zhiying.autofocus"
INTENTS = {
    "inputs": ("Quellenmenü", "com.zhiying.SOURCE_UI", "com.zhiying.sourceui"),
    "settings": ("Einstellungen", "android.settings.MAIN_SETTING", SETTINGS),
    "projection": ("Projektion", "android.settings.PROJECTION", SETTINGS),
    "focus": ("Motorfokus", "android.settings.motor_focus", SETTINGS),
    "keystone": ("Trapezkorrektur", "android.settings.keystone", SETTINGS),
    "autofocus": ("Autofokus starten", "com.zhiying.AUTO_FOCUS", AUTO),
    "auto_keystone": ("Automatische Trapezkorrektur starten", "com.zhiying.AUTO_KEYSTONE_CORRECT_USER", AUTO),
    "correction": ("Automatische Fokus- und Bildkorrektur", "com.zhiying.AUTO_FOCUS_CORRECTION", AUTO),
    "cast": ("Bildschirmübertragung", "com.newlink.cast", "com.newlink.cast"),
    "files": ("Dateimanager", "android.cmcc.settings.TV.MEMORY_CARD_SETTINGS", "com.newlink.filemanager"),
    "scale": ("Bildgröße", "android.intent.action.Scale", "com.newlink.hisetting"),
    "four_point": ("Vierpunktkorrektur", "android.intent.action.FourPoint", "com.newlink.hisetting"),
    "wifi": ("WLAN-Einstellungen", "android.settings.WIFI_SETTINGS", SETTINGS),
    "bluetooth": ("Bluetooth", "android.settings.BLUETOOTH_SETTINGS", "com.example.bluetoothsetting"),
    "apps": ("Apps", "android.settings.APPLICATION_SETTINGS", SETTINGS),
    "info": ("Geräteinformationen", "android.settings.DEVICE_INFO_SETTINGS", SETTINGS),
    "direction": ("Projektionsrichtung", "android.settings.projection_direction", SETTINGS),
    "other": ("Weitere Einstellungen", "android.settings.OTHER_SETTINGS", SETTINGS),
}
