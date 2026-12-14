"""Erzeugt data/huf_tables.json (eingefrorene Tabellen) oder prüft sie (`--check`).

    python tools/huf_make_tables.py            schreibt die Datei neu (Laufzeit rund 20 s)
    python tools/huf_make_tables.py --check    rechnet neu und vergleicht mit der gespeicherten Datei (relative Toleranz 1e-9); Rückgabewert 1 bei Abweichung

Keine Abhängigkeit außer der Standardbibliothek und den Modulen der Demo."""

import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import huf_tables as T  # noqa: E402


def main(argv) -> int:
    new = T.compute()
    if "--check" in argv:
        diffs = T.differences(T.load(), new)
        for d in diffs:
            print("ABWEICHUNG", d)
        print(f"GESAMT: {len(new['e3_n1023'])} Zeilen Experiment 3, {len(new['ordnung'])} Zeilen Ordnung, {len(diffs)} Abweichungen")
        return 1 if diffs else 0
    T.PATH.parent.mkdir(parents=True, exist_ok=True)
    T.PATH.write_text(T.dump(new), encoding="utf-8", newline="\n")
    print(f"geschrieben: {T.PATH} ({len(new['e3_n1023'])} + {len(new['ordnung'])} Zeilen)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
