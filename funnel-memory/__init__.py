"""FunnelMemoryProvider — Hermes v0.20 memory provider.

Aggregates upstream search API, local soul/memory/index blocks, and the
distill_capsule pipeline into a single provider surface.
"""
import os
import subprocess
import sys
import urllib.parse
import urllib.request

HERMES_HOME = os.path.expanduser("~/.hermes")
MEMORY_SCRIPT = "/mnt/i/.hermes/scripts/memory/memory.py"
DISTILL_SCRIPT = "/mnt/i/.hermes/scripts/memory/distill_capsule.py"
SEARCH_API = "http://192.168.0.101:8791/api/search"

# Import the shared Memory class from the canonical memory module.
sys.path.insert(0, os.path.dirname(MEMORY_SCRIPT))
from memory import Memory  # noqa: E402


def _read(name):
    path = os.path.join(HERMES_HOME, name)
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


class FunnelMemoryProvider:
    """Memory provider funneling search + local files + distill pipeline."""

    def __init__(self, *args, **kwargs):
        self.memory = Memory()

    def prefetch(self, query):
        """Query the upstream search API; return text or empty string on failure."""
        if not query:
            return ""
        url = SEARCH_API + "?q=" + urllib.parse.quote(query)
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception:
            return ""

    def system_prompt_block(self):
        """Concatenate SOUL.md, MEMORY.md, INDEX.md into one prompt block."""
        parts = []
        for name in ("SOUL.md", "MEMORY.md", "INDEX.md"):
            content = _read(name).strip()
            if content:
                parts.append("# " + name + "\n\n" + content)
        return "\n\n---\n\n".join(parts)

    def on_session_end(self, session_data=None):
        """Run distill_capsule.py to distill the session into a memory capsule."""
        try:
            result = subprocess.run(
                ["python3", DISTILL_SCRIPT],
                check=False,
                timeout=30,
                capture_output=True,
            )
            if result.returncode != 0:
                sys.stderr.write(
                    "distill_capsule.py exited with code %s\n" % result.returncode
                )
                if result.stderr:
                    sys.stderr.write(result.stderr.decode("utf-8", errors="replace"))
        except subprocess.TimeoutExpired as e:
            sys.stderr.write(
                "distill_capsule.py timed out after 30s; skipping capsule distill\n"
            )
            if e.stderr:
                sys.stderr.write(e.stderr.decode("utf-8", errors="replace"))
        except Exception:
            pass

    def on_pre_compress(self, context=None):
        """Hook called before context compression. Return optional rescue text."""
        return self.system_prompt_block()

    def on_delegation(self, task=None):
        """Hook called when a task is delegated to a sub-agent."""
        return self.prefetch(task) if isinstance(task, str) else ""

    def on_memory_write(self, key=None, value=None, **kwargs):
        """Hook called on memory writes; persists via the Memory class."""
        try:
            self.memory.write_l1(value or "")
        except Exception:
            pass
        return True

    @property
    def backup_paths(self):
        """Paths to back up for this provider."""
        return [
            os.path.join(HERMES_HOME, "SOUL.md"),
            os.path.join(HERMES_HOME, "MEMORY.md"),
            os.path.join(HERMES_HOME, "INDEX.md"),
            MEMORY_SCRIPT,
        ]


PROVIDER = FunnelMemoryProvider
