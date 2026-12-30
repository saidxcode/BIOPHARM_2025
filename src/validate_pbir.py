"""Validate all schema-bearing PBIR files against Microsoft's published JSON schemas."""

from pathlib import Path
import json
from urllib.parse import urljoin
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from referencing import Registry, Resource
from jsonschema import Draft7Validator
from pipeline import ROOT

PREFIX = "https://developer.microsoft.com/json-schemas/fabric/"
CACHE = ROOT / ".cache/schemas"


def fetch(url):
    if not url.startswith(PREFIX):
        raise ValueError(url)
    path = CACHE / url.removeprefix(PREFIX).replace("/", "_")
    if not path.exists():
        with urlopen(url, timeout=45) as r:
            body = r.read()
        json.loads(body)
        path.write_bytes(body)
    return json.loads(path.read_bytes())


def refs(obj):
    if isinstance(obj, list):
        for value in obj:
            yield from refs(value)
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "$ref" and not v.startswith("#"):
                yield v.split("#")[0]
            else:
                yield from refs(v)


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True, parents=True)
    docs = [
        json.loads(p.read_text())
        for p in (ROOT / "powerbi").rglob("*")
        if p.is_file()
        and p.suffix in (".json", ".pbir", ".pbism")
        and ".pbi" not in p.parts
    ]
    docs = [d for d in docs if "$schema" in d]
    schemas = {}
    pending = {d["$schema"] for d in docs}
    while pending:
        with ThreadPoolExecutor(5) as pool:
            urls = sorted(pending)
            schemas.update(zip(urls, pool.map(fetch, urls)))
        pending = {
            urljoin(u, r) for u in urls for r in refs(schemas[u])
        } - schemas.keys()
    reg = Registry().with_resources(
        (url, Resource.from_contents(obj))
        for obj in schemas.values()
        for url in (obj["$id"],)
    )
    reg = reg.with_resources(
        (u, Resource.from_contents(obj)) for u, obj in schemas.items()
    )
    for d in docs:
        Draft7Validator(schemas[d["$schema"]], registry=reg).validate(d)
    print(len(docs), "documents conformes aux schémas.")
