"""N1 Pexels connector: local cache, explicit API key, source attribution."""
import argparse, os, json, urllib.request, urllib.parse, pathlib, re, tempfile, getpass
HOME=pathlib.Path.home()
ROOT=HOME/"Downloads"/"N1_STUDIO_LOCAL"/"Biblioteca"/"Pexels"
def search(query,kind="photos",key=None):
 key=key or os.environ.get("PEXELS_API_KEY")
 if not key: raise RuntimeError("Defina PEXELS_API_KEY ou use --test")
 if kind not in ("photos","videos"):raise ValueError("Tipo invalido")
 url=("https://api.pexels.com/v1/search" if kind=="photos" else "https://api.pexels.com/videos/search")+"?"+urllib.parse.urlencode({"query":query,"orientation":"portrait","per_page":5})
 req=urllib.request.Request(url,headers={"Authorization":key,"User-Agent":"N1-Studio/1.0"})
 with urllib.request.urlopen(req,timeout=30) as f:return json.load(f)
def download(query,kind,key):
 data=search(query,kind,key); items=data.get(kind,[])
 if not items:raise RuntimeError("Nenhum resultado")
 item=items[0]
 if kind=="photos":url=item["src"]["large"];ext=".jpg"
 else:
  files=[f for f in item.get("video_files",[]) if f.get("file_type")=="video/mp4" and f.get("width") and f.get("height")]
  if not files:raise RuntimeError("Sem MP4")
  f=min(files,key=lambda x:abs(x["height"]-1280)+abs(x["width"]-720));url=f["link"];ext=".mp4"
 parsed=urllib.parse.urlparse(url)
 if parsed.scheme!="https" or not (parsed.hostname=="pexels.com" or (parsed.hostname or "").endswith(".pexels.com")):raise ValueError("URL de midia inesperada")
 folder=ROOT/kind;folder.mkdir(parents=True,exist_ok=True)
 target=folder/(str(int(item["id"]))+ext)
 if not target.exists():
  tmp=target.with_suffix(ext+".part")
  try:
   with urllib.request.urlopen(url,timeout=60) as f,tmp.open("wb") as out:
    total=0
    while True:
     chunk=f.read(65536)
     if not chunk:break
     total+=len(chunk)
     if total>60*1024*1024:raise ValueError("Arquivo maior que 60 MB")
     out.write(chunk)
   if total==0:raise ValueError("Arquivo vazio")
   os.replace(tmp,target)
  finally:
   if tmp.exists():tmp.unlink()
 meta={"id":item["id"],"query":query,"source":item.get("url"),"creator":item.get("photographer") or item.get("user",{}).get("name"),"license":"https://www.pexels.com/license/","file":str(target)}
 target.with_suffix(".json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
 return meta
def main():
 p=argparse.ArgumentParser();p.add_argument("--test",action="store_true");p.add_argument("--query",default="smartphone social media");p.add_argument("--kind",choices=["photos","videos"],default="photos");a=p.parse_args()
 key=os.environ.get("PEXELS_API_KEY") or getpass.getpass("Cole sua chave Pexels (nao sera exibida): ").strip()
 if not key:raise SystemExit("Chave ausente")
 if a.test:
  for kind in ("photos","videos"):
   result=search(a.query,kind,key);print(kind+": "+str(len(result.get(kind,[])))+" resultados")
 else:print(json.dumps(download(a.query,a.kind,key),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
