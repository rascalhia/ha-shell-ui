"""Constants for the Shell UI integration."""

DOMAIN = "shell_ui"
PANEL_URL = "shell-ui"
STATIC_URL = "/shell_ui_static"

STORAGE_VERSION = 1
SIGNAL_CHANGED = f"{DOMAIN}_changed"
SIGNAL_NEW_SCRIPT = f"{DOMAIN}_new_script"
EVENT_FINISHED = f"{DOMAIN}_finished"

# "command" mirrors shell_command with templates: no shell, arguments only.
INTERPRETERS = ("bash", "sh", "python3", "command")

DEFAULT_TIMEOUT = 60
MAX_TIMEOUT = 86400
MAX_CONTENT = 100_000
MAX_OUTPUT = 256 * 1024
MAX_RUNS_PER_SCRIPT = 10
# Per stream and run, for the outputs kept after a restart
MAX_SAVED_OUTPUT = 16 * 1024
MAX_VERSIONS = 20
# Home Assistant does not accept longer states
MAX_STATE = 255
MAX_SENSOR_OUTPUT = 4096
MAX_UNIT = 20
KILL_GRACE = 3
CHECK_TIMEOUT = 5
MAX_NOTIFICATION = 800
# Hiding shorter secrets would garble unrelated output
MIN_MASKED = 4

EXPORT_FORMAT = "shell_ui"
EXPORT_VERSION = 1
EXPORT_KEYS = (
    "id",
    "name",
    "description",
    "icon",
    "interpreter",
    "content",
    "timeout",
    "fields",
    "secrets",
    "parallel",
    "confirm",
    "notify",
    "keep_output",
    "sensor",
    "unit",
)
