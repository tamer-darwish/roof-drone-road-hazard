"""Download only the RDD2022 country archives we need, without the 13 GB file.

Usage (PowerShell or Command Prompt):
    pip install remotezip
    python fetch_data.py            # China_Drone only (about 160 MB)
    python fetch_data.py --all      # adds Czech (about 250 MB more)
    python fetch_data.py --list     # show what is inside, download nothing

Files land in ./data/<Country>/ with images/ and annotations/xmls/.
Source: RDD2022, Arya et al., released through CRDDC2022, figshare article 21431547.
"""
import argparse, os, sys, zipfile

ARTICLE_FILE_ID = "38030910"      # RDD2022_released_through_CRDDC2022.zip on figshare
URL = f"https://ndownloader.figshare.com/files/{ARTICLE_FILE_ID}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="also download Czech")
    ap.add_argument("--list", action="store_true", help="list members and exit")
    ap.add_argument("--out", default="data")
    a = ap.parse_args()

    try:
        from remotezip import RemoteZip
    except ImportError:
        sys.exit("Missing package. Run:  pip install remotezip")

    wanted = ["RDD2022/China_Drone.zip"]
    if a.all:
        wanted.append("RDD2022/Czech.zip")

    with RemoteZip(URL) as z:
        infos = z.infolist()
        print("archive contains:")
        for i in infos:
            print(f"  {i.filename}  {i.file_size/1e6:.0f} MB")
        if a.list:
            return
        for member in wanted:
            local = os.path.join(a.out, os.path.basename(member))
            if os.path.exists(local) and os.path.getsize(local) > 1e6:
                print("already have", local)
            else:
                os.makedirs(a.out, exist_ok=True)
                print("downloading", member, "...")
                with z.open(member) as src, open(local, "wb") as dst:
                    while True:
                        b = src.read(1 << 20)
                        if not b:
                            break
                        dst.write(b)
            country = os.path.basename(member).replace(".zip", "")
            target = os.path.join(a.out, country)
            if not os.path.isdir(target):
                print("extracting", local)
                with zipfile.ZipFile(local) as zf:
                    zf.extractall(a.out)
            print("ready:", target)

if __name__ == "__main__":
    main()
