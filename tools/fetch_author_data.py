"""Fetch authoritative archive metadata and checksums; never invent test data."""
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

RECORDS=(3341888,5242895)
USER_AGENT="CEM2D research reproducibility check (Zenodo REST API)"

def open_url(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":USER_AGENT}),timeout=25)

def main():
    output=Path(sys.argv[1] if len(sys.argv)>1 else "author-data")
    output.mkdir(parents=True,exist_ok=True)
    records = (int(sys.argv[2]),) if len(sys.argv)>2 else RECORDS
    if any(record not in RECORDS for record in records):
        raise ValueError('Select the published CEM2D source or dataset record')
    for record in records:
        with open_url(f"https://zenodo.org/api/records/{record}") as response:
            metadata=json.load(response)
        print(record,metadata.get("metadata",{}).get("title"))
        (output/f"{record}.json").write_text(json.dumps(metadata,indent=2))
        for item in metadata["files"]:
            print(item["key"],item["size"],item["checksum"])
            # Fetch only small files automatically; large archives need explicit selection.
            if item["size"]>25*1024*1024:
                print("Not downloaded: exceeds 25 MiB automatic limit")
                continue
            name=Path(item["key"]).name
            folder=output/str(record)
            folder.mkdir(exist_ok=True)
            algorithm,expected=item["checksum"].split(":",1)
            digest=hashlib.new(algorithm)
            target=folder/name
            with open_url(item["links"]["self"]) as response,target.open("wb") as f:
                for block in iter(lambda:response.read(1024*1024),b""):
                    f.write(block)
                    digest.update(block)
            if digest.hexdigest()!=expected or target.stat().st_size!=item["size"]:
                target.unlink()
                raise RuntimeError("Checksum or size mismatch: "+name)
            print("Verified download:",name)
    source=output/"3341888"/"CEM2D_v1-1_CODE.txt"
    if source.exists():
        local=Path("references/cem2d-v1.1/CEM2D_v1-1_CODE.cs")
        print("Archived C# byte equality:",source.read_bytes()==local.read_bytes())

if __name__=="__main__":
    main()
