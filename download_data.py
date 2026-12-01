"""Download original datasets from their university-hosted source pages."""
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
urlretrieve("https://websites.umich.edu/~mejn/netdata/football.zip", DATA / "football.zip")
with ZipFile(DATA / "football.zip") as archive:
    (DATA / "football.gml").write_bytes(archive.read("football.gml"))
urlretrieve("https://snap.stanford.edu/data/facebook_combined.txt.gz", DATA / "facebook_combined.txt.gz")
print("Downloaded Football and Facebook combined.")
