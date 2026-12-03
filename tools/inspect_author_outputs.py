"""Download the official selected model outputs archive, verify, and inventory it."""
import hashlib
import json
from pathlib import Path
import sys
import urllib.request
import zipfile
from collections import Counter

RECORD=5242895
NAME="MODEL_OUTPUTS-selected.zip"
MD5="99ba3d2cb2fd04cb90c5460794c7e394"
SIZE=624720154

def get(url, timeout=90):
    return urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"CEM2D research reproducibility"}),timeout=timeout)

def main():
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=True)
    with get(f"https://zenodo.org/api/records/{RECORD}") as r:
        meta=json.load(r)
    info=next(f for f in meta["files"] if f["key"]==NAME)
    assert info["size"]==SIZE and info["checksum"]=="md5:"+MD5
    print("Title:",meta.get("metadata",{}).get("title"),"License:",meta.get("metadata",{}).get("license"),flush=True)
    target=out/NAME
    md5=hashlib.md5()
    size=0
    with get(info["links"]["self"]) as r,target.open("wb") as f:
        for chunk in iter(lambda:r.read(4*1024*1024),b""):
            f.write(chunk); md5.update(chunk); size+=len(chunk)
            if size%(64*1024*1024)==0:
                print("Downloaded MiB:",size//(1024*1024),flush=True)
    assert size==SIZE and md5.hexdigest()==MD5, "Official checksum/size mismatch"
    print("VERIFIED ARCHIVE:",NAME,size,md5.hexdigest(),flush=True)
    with zipfile.ZipFile(target) as z:
        files=[i for i in z.infolist() if not i.is_dir()]
        print("Files:",len(files),"uncompressed bytes:",sum(i.file_size for i in files))
        print("Extensions:",Counter(Path(i.filename).suffix.lower() for i in files))
        groups=Counter("/".join(i.filename.split("/")[:2]) for i in files)
        print("Folder groups:",dict(groups.most_common(100)))
        for i in files[:120]:
            print("ENTRY",i.file_size,i.filename)
        keys=("readme","metadata","metaFile","input","wave","dem","parameter","config","initial","start")
        matches=[i for i in files if any(k.lower() in i.filename.lower() for k in keys)]
        print("Potential input/config entries:",len(matches))
        for i in matches[:160]:
            print("CANDIDATE",i.file_size,i.filename)
        sample=[i for i in matches if i.file_size<=65536 and Path(i.filename).suffix.lower() in (".txt",".csv",".out",".dat",".md")]
        for i in sample[:12]:
            text=z.read(i).decode("utf-8",errors="replace")
            print("PREVIEW",i.filename,repr(text[:1600]))
        (out/"inventory.json").write_text(json.dumps([{"name":i.filename,"bytes":i.file_size,"crc":i.CRC} for i in files],indent=2))
if __name__=="__main__":
    main()
