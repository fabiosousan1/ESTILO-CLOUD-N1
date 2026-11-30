"""V4: generate a short local HyperFrames composition for visual validation."""
import argparse, html, json, subprocess, shutil
from pathlib import Path

def main():
 p=argparse.ArgumentParser()
 p.add_argument("video",type=Path)
 p.add_argument("transcript",type=Path)
 a=p.parse_args()
 home=Path.home()/ "Downloads"/"N1_HYPERFRAMES"
 project=home/"N1_V4_PREVIEW"
 project.mkdir(exist_ok=True)
 source=project/"source.mp4"
 subprocess.run(["ffmpeg","-nostdin","-y","-i",str(a.video),"-t","8","-vf","scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2","-c:v","libx264","-preset","fast","-c:a","aac",str(source)],check=True)
 words=[w for s in json.loads(a.transcript.read_text(encoding="utf-8-sig")) for w in s.get("palavras",[]) if w.get("inicio") is not None and w.get("fim") is not None and float(w["inicio"])<8]
 clips=[]
 for i in range(0,len(words),3):
  g=words[i:i+3];start=max(0,float(g[0]["inicio"]));end=min(8,float(g[-1]["fim"]))
  if end<=start: continue
  txt=html.escape(" ".join(str(w["texto"]).strip() for w in g))
  clips.append(f'<div id="cap{i}" class="clip caption" data-start="{start:.3f}" data-duration="{end-start:.3f}" data-track-index="2">{txt}</div>')
 doc="""<!doctype html><html><head><meta charset="utf-8"><style>
 *{box-sizing:border-box}body{margin:0;background:#171717;font-family:Arial,sans-serif}
 #main{position:relative;width:720px;height:1280px;overflow:hidden}
 video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
 .caption{position:absolute;left:35px;right:35px;bottom:210px;text-align:center;color:white;font-size:56px;font-weight:900;text-shadow:0 3px 8px black;-webkit-text-stroke:1px #171717}
 .hook{position:absolute;top:100px;left:45px;right:45px;background:#171717df;border-left:10px solid #b5e66b;padding:20px;color:white;font-size:48px;font-weight:900;box-shadow:0 12px 30px #0008}
 </style></head><body><div id="main" data-composition-id="main" data-width="720" data-height="1280" data-duration="8">
 <video id="presenter" class="clip" data-start="0" data-duration="8" data-track-index="0" src="source.mp4" playsinline></video>
 <div id="hook" class="clip hook" data-start="0.4" data-duration="2.8" data-track-index="1">"""+html.escape(" ".join(str(w["texto"]).strip() for w in words[:6]))+"""</div>"""+ "".join(clips)+"""</div></body></html>"""
 (project/"index.html").write_text(doc,encoding="utf-8")
 print("Projeto criado:",project,flush=True)
 print("Teste de composicao HTML. Ainda sem animacao GSAP, analise de referencia ou 3D.",flush=True)
 # Use already installed CLI; no package downloads or remote render.
 cli=home/"node_modules"/".bin"/"hyperframes.cmd"
 if not cli.is_file(): raise SystemExit("CLI local nao encontrado")
 subprocess.run([str(cli),"render","-o","N1_V4_PREVIEW.mp4"],cwd=project,check=True)
 print("Preview:",project/"N1_V4_PREVIEW.mp4",flush=True)
if __name__=="__main__": main()
