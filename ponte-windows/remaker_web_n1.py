"""Local REMAKER endpoints, preserving the original N1 bridge."""
from ponte_n1 import EditorHandler, HOST, PORT, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import json, re, tempfile, threading, uuid, shutil
import remaker_vision_n1 as vision

lock=threading.Lock()
state={"running":False,"finished":False,"error":"","dna":"","output":""}
OUT=Path.home()/"Downloads"/"ESTILO_N1_Editados"
OUT.mkdir(parents=True,exist_ok=True)

def worker(source, mode, key):
    try:
        if mode=="learn":
            profile=vision.analyze(source)
            result=vision.save(profile)
            with lock: state.update(dna=result.stem)
        else:
            profile=json.loads((vision.ROOT/(key+".json")).read_text(encoding="utf-8"))
            target=OUT/("REMAKER_N1_"+uuid.uuid4().hex[:12]+".mp4")
            try: vision.apply(source,profile,target)
            except Exception:
                target.unlink(missing_ok=True)
                raise
            with lock: state.update(output=str(target))
    except Exception as exc:
        with lock: state.update(error=str(exc))
    finally:
        source.unlink(missing_ok=True)
        with lock: state.update(running=False,finished=True)

class RemakerHandler(EditorHandler):
    def do_GET(self):
        if not self.path.startswith("/remaker/"): return super().do_GET()
        if not self.allowed(): return self.reply(403,{"error":"Origem nao autorizada"})
        if self.path=="/remaker/status":
            with lock: snapshot=dict(state)
            return self.reply(200,snapshot)
        if self.path=="/remaker/styles":
            styles=[]
            for path in sorted(vision.ROOT.glob("*.json")):
                try:
                    profile=json.loads(path.read_text(encoding="utf-8"))
                    if re.fullmatch(r"[a-f0-9]{12}",path.stem): styles.append({"id":path.stem,"name":profile.get("source",path.stem)})
                except (ValueError,OSError): pass
            return self.reply(200,{"styles":styles})
        if self.path=="/remaker/result":
            with lock: target=Path(state["output"]) if state["output"] else None
            if not target or not target.is_file(): return self.reply(404,{"error":"Video indisponivel"})
            self.send_response(200); self.headers_cors()
            self.send_header("Content-Type","video/mp4")
            self.send_header("Content-Length",str(target.stat().st_size))
            self.end_headers()
            with target.open("rb") as f: shutil.copyfileobj(f,self.wfile)
            return
        return self.reply(404,{"error":"Nao encontrado"})
    def do_POST(self):
        p=urlparse(self.path)
        if p.path not in ("/remaker/learn","/remaker/apply"): return super().do_POST()
        if not self.allowed(): return self.reply(403,{"error":"Origem nao autorizada"})
        mode=p.path.rsplit("/",1)[1]
        key=parse_qs(p.query).get("dna",[""])[0]
        if mode=="apply" and (not re.fullmatch(r"[a-f0-9]{12}",key) or not (vision.ROOT/(key+".json")).is_file()):
            return self.reply(400,{"error":"Escolha um estilo salvo"})
        try: size=int(self.headers.get("Content-Length","0"))
        except ValueError: return self.reply(400,{"error":"Tamanho invalido"})
        if not 0<size<=250*1024*1024: return self.reply(413,{"error":"Limite de 250 MB"})
        if self.headers.get("Content-Type","").split(";")[0]!="video/mp4": return self.reply(415,{"error":"Use MP4"})
        with lock:
            if state["running"]: return self.reply(409,{"error":"REMAKER ocupado"})
            state.update(running=True,finished=False,error="",dna="",output="")
        source=None
        try:
            self.connection.settimeout(60)
            with tempfile.NamedTemporaryFile(dir=OUT,suffix=".mp4",delete=False) as f:
                source=Path(f.name)
                while size:
                    chunk=self.rfile.read(min(size,1024*1024))
                    if not chunk: raise ValueError("Upload incompleto")
                    f.write(chunk);size-=len(chunk)
            threading.Thread(target=worker,args=(source,mode,key),daemon=True).start()
            return self.reply(202,{"ok":True})
        except Exception as exc:
            if source: source.unlink(missing_ok=True)
            with lock: state.update(running=False,finished=True,error=str(exc))
            return self.reply(400,{"error":str(exc)})

if __name__=="__main__":
    print("Ponte N1 + REMAKER Vision | 127.0.0.1:8765",flush=True)
    ThreadingHTTPServer((HOST,PORT),RemakerHandler).serve_forever()
