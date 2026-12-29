"""Download the public FRED and ALFRED series that route B needs into an inputs folder.
usage: python3 code/fetch_inputs.py <inputs folder>
The series are not copied in this repository. Addresses and the checksums of the files used are in inputs/SOURCES.tsv.
Current releases of PAYEMS and GDPC1 may have been revised since; a changed checksum is reported, not refused."""
import csv, hashlib, os, sys, urllib.request

FILES = {
    "PAYEMS.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=PAYEMS",
    "GDPC1.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDPC1",
    "RKNANPUSA666NRUG.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=RKNANPUSA666NRUG",
    "RGDPNAUSA666NRUG.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=RGDPNAUSA666NRUG",
    "RKNANPUSA666NRUG_20240715.csv": "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=RKNANPUSA666NRUG&vintage_date=2024-07-15",
    "RGDPNAUSA666NRUG_20240715.csv": "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=RGDPNAUSA666NRUG&vintage_date=2024-07-15",
}


def main(folder):
    os.makedirs(folder, exist_ok=True)
    known = {}
    src = os.path.join(folder, "SOURCES.tsv")
    if os.path.exists(src):
        with open(src, newline="") as fh:
            known = {r["file"]: r["sha256"] for r in csv.DictReader(fh, delimiter="\t")}
    for name, url in FILES.items():
        req = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
        data = urllib.request.urlopen(req, timeout=120).read()
        with open(os.path.join(folder, name), "wb") as fh:
            fh.write(data)
        h = hashlib.sha256(data).hexdigest()
        note = "same file as in SOURCES.tsv" if known.get(name) == h else "differs from SOURCES.tsv (a later release?)"
        print(f"{name}\t{len(data)} bytes\t{note}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 code/fetch_inputs.py <inputs folder>")
    main(sys.argv[1])
