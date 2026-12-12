"""Providers and models a person adds without code: models.toml, and the API
keys in .env.

models.toml (repo root; BENCHCAD_MODELS or --models-file names another) has
two parts:

  [providers.<name>]   an OpenAI-compatible /chat/completions endpoint the
                       harness does not have built in. The model spec is then
                       <name>/<model id>, e.g. sarvam/sarvam-105b.
  [[models]]           the models tools/bench.py runs: a label, a spec, and
                       what to run it with.

.env (repo root, git-ignored) holds KEY=value lines. A variable already set in
the environment wins over the file; the file never prints or records a value.

Nothing here talks to a provider: harness/run.py turns a provider entry into a
Provider (register_providers), tools/bench.py runs the models.
"""
from __future__ import annotations

import os
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS_FILE = ROOT / "models.toml"
MODELS_FILE_ENV = "BENCHCAD_MODELS"
ENV_FILE = ROOT / ".env"
# Set to 1, .env is not read: the test suite sets it (tests/conftest.py), so
# a developer's real keys never reach a test that expects them to be missing.
NO_DOTENV = "BENCHCAD_NO_DOTENV"

# What a [providers.<name>] table may hold. Anything else is refused, so a
# misspelt option is an error and not a setting that silently does nothing.
PROVIDER_FIELDS = {
    "base_url",        # https://... the endpoint's /v1-style root (required)
    "key_env",         # the variable(s) holding the key, first set wins; [] = no key (a local server)
    "auth_header",     # also send the key in this header (e.g. api-subscription-key)
    "token_param",     # max_tokens (default) | max_completion_tokens: the name of the reply cap
    "max_tokens",      # the reply cap sent when --max-tokens is not given (thinking included)
    "context_tokens",  # the context window; the episode summarises its history before it fills
    "string_content",  # true (default): a turn with no image goes as a plain string, not a list of parts
    "stream_usage",    # true (default): ask for usage with stream_options.include_usage
    "images",          # false: the endpoint takes no images; a case that shows images is refused
    "extra_body",      # fields added to every request
    "effort",          # {level = {fields}}: the request fields each --effort level sends
    "session_header",  # a header sent with one id per episode, so the endpoint can keep its prompt cache
    "note",            # free text
}
TOKEN_PARAMS = ("max_tokens", "max_completion_tokens")
MODEL_FIELDS = {"name", "model", "enabled", "effort", "images", "max_tokens", "context_tokens",
                "rounds", "price", "price_as", "args", "note"}
# A price, per 1M tokens: input (uncached), cached (cache reads), output,
# cache_write (the provider's cache-write rate, where it bills one), currency,
# and from / until (YYYY-MM-DD, inclusive, UTC) for a price that holds only
# for a while; source and read say where it came from and when.
PRICE_FIELDS = {"input", "cached", "output", "cache_write", "currency", "from", "until", "source", "read", "note"}
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
NAME = re.compile(r"[a-z0-9][a-z0-9_-]*")
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
ENV_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


class RegistryError(SystemExit):
    """A models.toml the harness cannot use, with where and why."""


def models_file(path: str | Path | None = None) -> Path:
    """The file to read: the one given, else $BENCHCAD_MODELS, else models.toml."""
    return Path(path or os.environ.get(MODELS_FILE_ENV) or MODELS_FILE)


def load_env_file(path: str | Path | None = None, environ=None) -> list[str]:
    """Set each KEY=value of `path` (default .env) that the environment does
    not already hold; return the names set (never the values). A missing file
    sets nothing. Lines may start with `export `; # starts a comment line;
    matching quotes around a value are removed."""
    path = Path(path) if path else ENV_FILE
    environ = os.environ if environ is None else environ
    if environ.get(NO_DOTENV) == "1" or not path.is_file():
        return []
    loaded = []
    for n, raw in enumerate(path.read_text().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        line = line.removeprefix("export ").lstrip()
        key, sep, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if not sep or not ENV_NAME.fullmatch(key):
            raise RegistryError(f"{path}:{n}: expected KEY=value")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        if value and not environ.get(key):
            environ[key] = value
            loaded.append(key)
    return loaded


def _fail(where: str, why: str):
    raise RegistryError(f"{where}: {why}")


def _int(where: str, v) -> int:
    if not isinstance(v, int) or isinstance(v, bool) or v <= 0:
        _fail(where, f"give a whole number above 0, not {v!r}")
    return v


def _bool(where: str, v) -> bool:
    if not isinstance(v, bool):
        _fail(where, f"give true or false, not {v!r}")
    return v


def _provider(src: str, name: str, t) -> dict:
    where = f"{src} [providers.{name}]"
    if not isinstance(t, dict):
        _fail(where, "must be a table")
    if not NAME.fullmatch(name):
        _fail(where, "a provider name is lower-case letters, digits, - and _")
    unknown = sorted(set(t) - PROVIDER_FIELDS)
    if unknown:
        _fail(where, f"unknown field {', '.join(unknown)}; the fields are {', '.join(sorted(PROVIDER_FIELDS))}")
    url = t.get("base_url")
    if not isinstance(url, str) or not re.match(r"https?://\S+$", url):
        _fail(where, "base_url must be the endpoint's http(s) URL, e.g. https://api.example.com/v1")
    keys = t.get("key_env", [])
    keys = [keys] if isinstance(keys, str) else keys
    if not isinstance(keys, list) or not all(isinstance(k, str) and ENV_NAME.fullmatch(k) for k in keys):
        _fail(where, "key_env is a variable name, or a list of them")
    out = {"base_url": url.rstrip("/"), "key_env": tuple(keys)}
    if "auth_header" in t:
        if not isinstance(t["auth_header"], str) or not re.fullmatch(r"[A-Za-z0-9-]+", t["auth_header"]):
            _fail(where, "auth_header is a header name")
        out["auth_header"] = t["auth_header"]
    out["token_param"] = t.get("token_param", "max_tokens")
    if out["token_param"] not in TOKEN_PARAMS:
        _fail(where, f"token_param is one of {', '.join(TOKEN_PARAMS)}")
    for k in ("max_tokens", "context_tokens"):
        if k in t:
            out[k] = _int(f"{where} {k}", t[k])
    for k, default in (("string_content", True), ("stream_usage", True), ("images", True)):
        out[k] = _bool(f"{where} {k}", t.get(k, default))
    body = t.get("extra_body", {})
    if not isinstance(body, dict):
        _fail(where, "extra_body must be a table")
    out["extra_body"] = body
    effort = t.get("effort", {})
    if not isinstance(effort, dict) or not all(isinstance(v, dict) for v in effort.values()):
        _fail(where, "effort maps each level to a table of request fields, e.g. high = { reasoning_effort = \"high\" }")
    out["effort"] = effort
    if "session_header" in t:
        if not isinstance(t["session_header"], str) or not re.fullmatch(r"[A-Za-z0-9-]+", t["session_header"]):
            _fail(where, "session_header is a header name, e.g. x-session-affinity")
        out["session_header"] = t["session_header"]
    if "note" in t:
        out["note"] = str(t["note"])
    return out


def price_entry(where: str, p) -> dict:
    """One price, checked: per 1M tokens, its currency (USD by default), and
    the days it holds when it holds for a while."""
    if not isinstance(p, dict) or set(p) - PRICE_FIELDS or not {"input", "output"} <= set(p):
        _fail(where, "price is { input = .., output = .., cached = .., cache_write = .., currency = \"USD\", "
                     "from = \"YYYY-MM-DD\", until = \"YYYY-MM-DD\" }, per 1M tokens")
    for k in ("input", "cached", "output", "cache_write"):
        if k in p and (not isinstance(p[k], (int, float)) or isinstance(p[k], bool) or p[k] < 0):
            _fail(where, f"price.{k} must be a number")
    for k in ("from", "until"):
        if k in p and (not isinstance(p[k], str) or not DATE.fullmatch(p[k])):
            _fail(where, f"price.{k} is a date, YYYY-MM-DD")
    out = {"input": float(p["input"]), "cached": float(p.get("cached", p["input"])),
           "output": float(p["output"]), "currency": str(p.get("currency", "USD"))}
    if "cache_write" in p:
        out["cache_write"] = float(p["cache_write"])
    out.update({k: str(p[k]) for k in ("from", "until", "source", "read", "note") if k in p})
    return out


def _model(src: str, i: int, t) -> dict:
    where = f"{src} [[models]] #{i + 1}"
    if not isinstance(t, dict):
        _fail(where, "must be a table")
    unknown = sorted(set(t) - MODEL_FIELDS)
    if unknown:
        _fail(where, f"unknown field {', '.join(unknown)}; the fields are {', '.join(sorted(MODEL_FIELDS))}")
    spec = t.get("model")
    if not isinstance(spec, str) or "/" not in spec.strip("/"):
        _fail(where, "model is <provider>/<model id>, e.g. sarvam/sarvam-105b")
    name = t.get("name", spec.split("/", 1)[1])
    if not isinstance(name, str) or not LABEL.fullmatch(name):
        _fail(where, f"name {name!r}: letters, digits, '.', '-' and '_' (it names the results file)")
    where = f"{src} [[models]] {name!r}"
    out = {"name": name, "model": spec, "enabled": _bool(f"{where} enabled", t.get("enabled", True))}
    if "effort" in t:
        if not isinstance(t["effort"], str):
            _fail(where, "effort is a level name, e.g. \"high\"")
        out["effort"] = t["effort"]
    if "images" in t:
        out["images"] = _bool(f"{where} images", t["images"])
    for k in ("max_tokens", "context_tokens", "rounds"):
        if k in t:
            out[k] = _int(f"{where} {k}", t[k])
    if "price" in t and "price_as" in t:
        _fail(where, "give price or price_as, not both")
    if "price" in t:
        # One price, or a list of them for a price that changes on a date.
        p = t["price"]
        out["price"] = ([price_entry(where, x) for x in p] if isinstance(p, list) and p
                        else price_entry(where, p))
    if "price_as" in t:
        # Billed some other way (a subscription plan): priced at this model's
        # list price, and shown as imputed.
        if not isinstance(t["price_as"], str) or "/" not in t["price_as"].strip("/"):
            _fail(where, "price_as is <provider>/<model id>, a model tools/prices.json prices")
        out["price_as"] = t["price_as"]
    args = t.get("args", [])
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        _fail(where, "args is a list of extra harness/run.py arguments, e.g. [\"--token-budget\", \"200000\"]")
    out["args"] = args
    if "note" in t:
        out["note"] = str(t["note"])
    return out


def load(path: str | Path | None = None) -> dict:
    """{"file", "providers": {name: options}, "models": [entries]} from the
    models file; empty when there is none and none was asked for by name."""
    p = models_file(path)
    if not p.is_file():
        if path or os.environ.get(MODELS_FILE_ENV):
            raise RegistryError(f"{p}: no such models file")
        return {"file": None, "providers": {}, "models": []}
    try:
        data = tomllib.loads(p.read_text())
    except tomllib.TOMLDecodeError as e:
        raise RegistryError(f"{p}: {e}") from None
    unknown = sorted(set(data) - {"providers", "models"})
    if unknown:
        _fail(str(p), f"unknown section {', '.join(unknown)}; the file has [providers.<name>] and [[models]]")
    provs = data.get("providers", {})
    if not isinstance(provs, dict):
        _fail(str(p), "providers must be tables, [providers.<name>]")
    models = data.get("models", [])
    if not isinstance(models, list):
        _fail(str(p), "models must be a list of tables, [[models]]")
    out = {"file": p, "providers": {n: _provider(str(p), n, t) for n, t in provs.items()},
           "models": [_model(str(p), i, t) for i, t in enumerate(models)]}
    seen: set[str] = set()
    for m in out["models"]:
        if m["name"] in seen:
            _fail(str(p), f"two models are named {m['name']!r}; names must differ (they name the results files)")
        seen.add(m["name"])
    return out


def merge(base: dict, more: dict) -> dict:
    """`base` with `more` laid over it, tables merged key by key."""
    out = dict(base)
    for k, v in more.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out
