"""Suite-wide: the tests never read the repo's .env (harness/registry.py).

The keys a person keeps there are real. A test that expects a key to be
missing would otherwise find it and call the provider; the variable is
inherited by every harness/run.py a test starts.
"""
import os

os.environ["BENCHCAD_NO_DOTENV"] = "1"
