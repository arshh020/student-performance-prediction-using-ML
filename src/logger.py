import logging
import os
from datetime import datetime

# The original built logs_path by joining cwd + "logs" + the log FILENAME and
# then passed that whole thing to os.makedirs, so it created a DIRECTORY named
# e.g. 08_23_2026_06_44_01.log and buried the real log file inside it. Fixed.
LOG_FILE = f"{datetime.now().strftime('%m_%d_%Y_%H_%M_%S')}.log"
LOGS_DIR = os.path.join(os.getcwd(), "logs")
LOG_FILE_PATH = os.path.join(LOGS_DIR, LOG_FILE)

handlers = []

# File logging is best-effort. Container filesystems are often read-only or
# ephemeral, and an unhandled OSError here would kill the app at import time.
try:
    os.makedirs(LOGS_DIR, exist_ok=True)
    handlers.append(logging.FileHandler(LOG_FILE_PATH))
except OSError:
    pass

# Always log to stdout too, which is what Render/Docker log viewers capture.
handlers.append(logging.StreamHandler())

logging.basicConfig(
    format="[ %(asctime)s ] %(lineno)d %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=handlers,
)
