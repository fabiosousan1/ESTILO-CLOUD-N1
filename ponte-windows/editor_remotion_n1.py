"""Experimental Remotion render adapter. Run only after installing licensed dependencies."""
from pathlib import Path
import json, subprocess, tempfile, shutil, argparse
from editor_n1 import duration, transcribe

def edit(source, target, subtitle=True):
    source, target = Path(source).resolve(), Path(target).resolve()
    if source == target or target.exists():
        raise ValueError("Escolha uma nova saída.")
    root = Path(__file__).resolve().parent / "remotion"
    if not shutil.which("node") or not (root / "node_modules").is_dir():
        raise RuntimeError("Instale Node.js e execute npm install na pasta remotion.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="rv_") as tmp:
        tmp = Path(tmp)
        base = tmp / "base.mp4"
        subprocess.run(["ffmpeg","-nostdin","-y","-v","error","-i",str(source),
            "-vf","scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
            "-r","30","-c:v","libx264","-preset","veryfast","-c:a","aac",str(base)],check=True)
        words = transcribe(base,"tiny") if subtitle else []
        plan = {"duration":duration(base),"words":[{"start":a,"end":b,"text":w} for a,b,w in words if w and b>a]}
        manifest = tmp / "plan.json"
        manifest.write_text(json.dumps(plan,ensure_ascii=False),encoding="utf-8")
        result = tmp / "render.mp4"
        subprocess.run(["node",str(root/"render.mjs"),str(base),str(manifest),str(result)],cwd=root,check=True,timeout=3600)
        if not result.is_file() or result.stat().st_size==0:
            raise RuntimeError("Render não gerado.")
        duration(result)
        shutil.copy2(result,target)
    return {"output":str(target),"clips":1,"captions":bool(words)}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("video");p.add_argument("saida")
    a=p.parse_args()
    print(json.dumps(edit(a.video,a.saida),ensure_ascii=False))
