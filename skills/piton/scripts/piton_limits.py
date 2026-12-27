# Generated from model/limits.json. Do not edit.
import re

TYPE = 128
WORKFLOW_KEY = 256
NAME = 128
DESCRIPTION = 2000
VERSION = 128
ALIAS = 64
SIGNAL_TYPE = 128
WAIT_KEY = 256
SIGNAL_ID = 256
CLAIM_TOKEN = 256
WORKER_ID = 128
HOSTNAME = 128
SDK = 64
SEARCH = 256
STATUS = 32
ON_FAILED = 32
STEPS = 256
DEPENDS_ON = 64
DEFINITIONS = 256
WORKFLOW_TYPES = 256
LIMIT = 200
MAX_RETRY = 100
LEASE_MS = 300000
WAIT_MS = 25000
TIMEOUT_MS = 86400000
SLEEP_MS = 31536000000
POLL_FALLBACK_MS = 31536000000
RETRY_BASE_MS = 31536000000
RETRY_MAX_MS = 31536000000
ELAPSED_MS = 31536000000

_UNSAFE = re.compile(
    r"[\U00000000-\U0000001F\U0000007F-\U000000A0\U000000AD\U0000034F\U00000600-\U00000605\U0000061C\U000006DD\U0000070F\U00000890-\U00000891\U000008E2\U0000115F-\U00001160\U000017B4-\U000017B5\U0000180B-\U0000180F\U00002000-\U0000200F\U00002028-\U0000202F\U0000205F-\U0000206F\U00002800\U00003000\U00003164\U0000FE00-\U0000FE0F\U0000FEFF\U0000FFA0\U0000FFF0-\U0000FFFB\U0000FFFD\U000110BD\U000110CD\U00013430-\U0001343F\U0001BCA0-\U0001BCA3\U0001D173-\U0001D17A\U000E0000-\U000E0FFF]"
)


def valid_text(field: str, value: str) -> bool:
    if field in ["description", "step.description"]:
        value = value.replace("\r\n", "").replace("\n", "")
    elif field in ["alias", "step.on_failed", "status"]:
        return not re.search(r"[^A-Za-z0-9_.-]", value)
    elif field == "version":
        return not re.search(r"[^A-Za-z0-9_.+-]", value)
    elif field in ["type", "step.name", "dependency name", "workflow_key", "wait_key", "signal_id"]:
        if value.strip(" ") != value:
            return False
        if field in ["type", "step.name", "dependency name"] and ("<" in value or ">" in value):
            return False
    elif "<" in value or ">" in value:
        return False
    return not _UNSAFE.search(value) and not re.search(r"[\ud800-\udfff]", value)
