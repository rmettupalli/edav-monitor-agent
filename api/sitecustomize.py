import os

# Suppress a globally installed third-party Pydantic plugin that is broken in this
# local Python environment and is not used by this application.
os.environ.setdefault("PYDANTIC_DISABLE_PLUGINS", "logfire-plugin")
