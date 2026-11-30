"""Pixabay local image connector. Cache requests for 24h; never log credentials."""
import json, time, hashlib, os
from pathlib import Path
from urllib.parse import urlparse
import requests
ROOT=Path.home()/"Downloads"/"N1_STUDIO_LOCAL"/"Biblioteca"/"Pixabay"
QUERIES={"ai":"artificial intelligence technology","social":"smartphone social media","engagement":"smartphone social network","prompt":"computer laptop typing","search":"magnifying glass research","growth":"business growth chart","script":"content creator camera","solution":"business teamwork solution"}
def key():
 if os.name=="nt":
  import winreg
  try:
   with winreg.OpenKey(winreg.HKEY_CURRENT_USER,"Environment") as h:
    return winreg.QueryValueEx(h,"PIXABAY_API_KEY")[0].strip()
  except OSError:pass
 return os.environ.get("PIXABAY_API_KEY","").strip()
def search(query,kind="photos"):
 if kind not in ("photos","videos"):raise ValueError("Tipo invalido")
 ROOT.mkdir(parents=True,exist_ok=True)
 k=key()
 if not k:raise RuntimeError("Chave Pixabay ausente")
 params={"q":query,"per_page":5,"safesearch":"true"}
 if kind=="photos":params.update(image_type="photo",orientation="vertical")
 cache=ROOT/(hashlib.sha256((kind+json.dumps(params,sort_keys=True)).encode()).hexdigest()+".json")
 if cache.exists() and time.time()-cache.stat().st_mtime<86400:return json.loads(cache.read_text(encoding="utf-8"))
 try:
  r=requests.get("https://pixabay.com/api/"+("videos/" if kind=="videos" else ""),params={**params,"key":k},timeout=30)
  if r.status_code!=200:raise RuntimeError("Pixabay HTTP "+str(r.status_code))
  data=r.json()
 except requests.RequestException:raise RuntimeError("Falha de rede Pixabay") from None
 cache.write_text(json.dumps(data),encoding="utf-8")
 return data
def asset(kind,media="photos"):
 query=QUERIES[kind];data=search(query,media)
 hits=data.get("hits",[])
 if not hits:return None
 h=hits[0]
 url=h["largeImageURL"] if media=="photos" else (h["videos"].get("medium") or h["videos"]["small"])["url"]
 parsed=urlparse(url)
 if parsed.scheme!="https" or not (parsed.hostname or "").endswith(".pixabay.com"):raise RuntimeError("Origem de midia inesperada")
 folder=ROOT/media;folder.mkdir(exist_ok=True)
 p=folder/(str(int(h["id"]))+(".jpg" if media=="photos" else ".mp4"))
 if not p.exists():
  tmp=p.with_suffix(".part")
  try:
   with requests.get(url,stream=True,timeout=45,allow_redirects=False) as r:
    if r.status_code!=200:raise RuntimeError("Download HTTP "+str(r.status_code))
    size=0
    with tmp.open("wb") as out:
     for chunk in r.iter_content(65536):
      size+=len(chunk)
      if size>40*1024*1024:raise RuntimeError("Limite de 40 MB")
      out.write(chunk)
    if not size:raise RuntimeError("Arquivo vazio")
   tmp.replace(p)
  finally:
   if tmp.exists():tmp.unlink()
 meta={"file":str(p),"source":h.get("pageURL"),"creator":h.get("user"),"query":query,"license":"https://pixabay.com/service/license-summary/"}
 p.with_suffix(".json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
 return meta
if __name__=="__main__":
 for kind in ("photos","videos"):
  try:
   data=search("technology",kind)
   print("Pixabay",kind,len(data.get("hits",[])),"resultados")
  except Exception as e:print(type(e).__name__,str(e));raise SystemExit(1)
