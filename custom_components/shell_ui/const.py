"""Constantes da integração Shell UI."""

DOMAIN = "shell_ui"
PANEL_URL = "shell-ui"
STATIC_URL = "/shell_ui_static"

STORAGE_VERSION = 1
SIGNAL_CHANGED = f"{DOMAIN}_changed"
SIGNAL_NEW_SCRIPT = f"{DOMAIN}_new_script"
EVENT_FINISHED = f"{DOMAIN}_finished"

# "command" reproduz o shell_command com template: sem shell, só argumentos.
INTERPRETERS = ("bash", "sh", "python3", "command")

DEFAULT_TIMEOUT = 60
MAX_TIMEOUT = 86400
MAX_CONTENT = 100_000
MAX_OUTPUT = 256 * 1024
MAX_RUNS_PER_SCRIPT = 10
MAX_VERSIONS = 20
KILL_GRACE = 3
