"""Rebuild the PDF evidence pack. Never substitute unverified OCR for a signed amount."""

import argparse
import csv
import hashlib
import os
import re
import subprocess
from pathlib import Path
from urllib.request import urlopen

import pymupdf

from pipeline import DATA, ROOT


def extract(folder, ocr):
    folder.mkdir(exist_ok=True, parents=True)
    cells = list(csv.DictReader((DATA / "raw/observations.csv").open()))
    volumes = list(csv.DictReader((DATA / "raw/volumes.csv").open()))
    log = []
    for item in csv.DictReader((DATA / "source_register.csv").open()):
        key = item["source"]
        if key == "IPC":
            continue
        file = folder / f"{key}.pdf"
        if not file.exists():
            with urlopen(item["url"], timeout=90) as r:
                payload = r.read()
            if not payload.startswith(b"%PDF"):
                raise ValueError(key)
            file.write_bytes(payload)
        if hashlib.sha256(file.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"{key}: version différente, vérifier la source")
        with pymupdf.open(file) as doc:
            for v in volumes:
                if v["source"] != key:
                    continue
                for activity in ["production", "distribution", "repartition"]:
                    idx = int(v[activity + "_page"]) - 1
                    text = " ".join(doc[idx].get_text().split())
                    matches = re.findall(
                        r"([0-9]+(?:,[0-9]+)?) millions(?: de bo[iî]tes| clients)",
                        text,
                        re.I,
                    )
                    amounts = {float(m.replace(",", ".")) for m in matches}
                    if amounts != {float(v[activity + "_m"])}:
                        raise ValueError((key, idx + 1, activity, amounts))
            for page in sorted({int(r["page"]) for r in cells if r["source"] == key}):
                p = doc[page - 1]
                prefix = folder / f"{key}-{page}"
                pix = p.get_pixmap(matrix=pymupdf.Matrix(3, 3))
                pix.save(str(prefix) + ".png")
                txt = p.get_text(sort=True)
                if ocr:
                    txt += (
                        "\n"
                        + subprocess.check_output(
                            ["tesseract", "stdin", "stdout", "--psm", "6"],
                            input=pix.tobytes(),
                            env=dict(os.environ, OMP_THREAD_LIMIT="1"),
                        ).decode()
                    )
                Path(str(prefix) + ".txt").write_text(txt)
                lines = [re.sub(r"[^0-9]", "", line) for line in txt.splitlines()]
                for r in cells:
                    if r["source"] != key or int(r["page"]) != page:
                        continue
                    for cell in r["values"].split("|"):
                        digits = re.sub(r"\D", "", cell)
                        if digits:
                            found = any(digits in line for line in lines)
                            log.append(
                                [
                                    key,
                                    page,
                                    r["period"],
                                    cell,
                                    "candidate" if found else "review",
                                ]
                            )
    with (folder / "audit.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(["source", "page", "period", "printed", "match"])
        w.writerows(log)
    print(
        len(log),
        "cells,",
        sum(r[-1] == "candidate" for r in log),
        "digit matches. Verify column and sign visually.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", type=Path, default=ROOT / ".cache")
    parser.add_argument("--ocr", action="store_true")
    args = parser.parse_args()
    extract(args.folder, args.ocr)
