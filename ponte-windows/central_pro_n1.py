"""N1 STUDIO PRO - one-click local interface."""
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
import subprocess,sys,os,time,shutil
BASE=Path(__file__).resolve().parent
DATA=Path.home()/"Downloads"/"N1_STUDIO_LOCAL"
HF=Path.home()/"Downloads"/"N1_HYPERFRAMES"
LOG=DATA/"logs";LOG.mkdir(parents=True,exist_ok=True)
root=tk.Tk();root.title("N1 STUDIO PRO 2.0 Visual");root.geometry("940x680");root.configure(bg="#171717")
video=tk.StringVar();ref=tk.StringVar();depth=tk.BooleanVar(value=True);status=tk.StringVar(value="Pronto")
proc=None;reader=None;writer=None
def pick(v):
 f=filedialog.askopenfilename(filetypes=[("Videos","*.mp4 *.mov *.mkv *.webm"),("Todos","*.*")])
 if f:v.set(f)
def log(s):
 console.configure(state="normal");console.insert("end",s);console.see("end");console.configure(state="disabled")
def start():
 global proc,reader,writer
 if proc is not None:return
 src,r=Path(video.get()),Path(ref.get())
 if not src.is_file() or not r.is_file() or src.resolve()==r.resolve():return messagebox.showwarning("N1","Selecione dois videos diferentes.")
 args=[sys.executable,"-u",str(BASE/"n1_studio_pro.py"),str(src),str(r)]
 candidates=sorted((p for p in (DATA/"Transcricoes").glob("*.json") if p.name.startswith(src.stem+"_")),key=lambda p:p.stat().st_mtime,reverse=True)
 if candidates and messagebox.askyesno("N1","Reutilizar a transcricao deste mesmo video?"):args+=["--transcript",str(candidates[0])]
 if not depth.get():args+=["--no-depth"]
 try:
  p=LOG/("PRO_"+str(time.time_ns())+".log")
  writer=p.open("wb");reader=p.open("rb")
  proc=subprocess.Popen(args,cwd=BASE,stdout=writer,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),env={**os.environ,"PYTHONUTF8":"1","PYTHONIOENCODING":"utf-8"})
  status.set("Processando");log("Log: "+str(p)+"\n")
 except Exception as e:
  if reader:reader.close()
  if writer:writer.close()
  reader=writer=None
  messagebox.showerror("N1",str(e))
def tick():
 global proc,reader,writer
 if proc is not None:
  chunk=reader.read()
  if chunk:log(chunk.decode("utf-8",errors="replace"))
  rc=proc.poll()
  if rc is not None:
   chunk=reader.read()
   if chunk:log(chunk.decode("utf-8",errors="replace"))
   reader.close();writer.close();reader=writer=proc=None
   status.set("Concluido" if rc==0 else "Falhou; consulte o log")
 root.after(800,tick)
def stop():
 if proc is not None and messagebox.askyesno("N1","Interromper a edicao atual?"):
  subprocess.run(["taskkill","/PID",str(proc.pid),"/T","/F"],capture_output=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
def close():
 if proc is not None:messagebox.showwarning("N1","Aguarde ou interrompa a edicao antes de fechar.")
 else:root.destroy()
def outputs():
 p=HF/"N1_PRO_PROJETOS";p.mkdir(parents=True,exist_ok=True);os.startfile(str(p))
def diagnose():
 for x in ("ffmpeg","ffprobe","node"):log(x+": "+str(shutil.which(x) or "ausente")+"\n")
 for x in ("n1_studio_pro.py","hyperframes_visual_n1.py","remaker_pro_n1.py","transcrever_central_n1.py"):log(x+": "+("OK" if (BASE/x).is_file() else "ausente")+"\n")
 log("HyperFrames: "+("OK" if (HF/"node_modules"/".bin"/"hyperframes.cmd").is_file() else "ausente")+"\n")
 log("Espaco livre: %.1f GB\n"%(shutil.disk_usage(DATA).free/1024**3))
tk.Label(root,text="N1 STUDIO PRO",font=("Segoe UI",28,"bold"),fg="#B5E66B",bg="#171717").pack(anchor="w",padx=22,pady=(18,0))
tk.Label(root,text="Edicao visual integrada | beta",fg="white",bg="#171717").pack(anchor="w",padx=24)
panel=ttk.Frame(root,padding=14);panel.pack(fill="x",padx=20,pady=14);panel.columnconfigure(1,weight=1)
for i,(name,var) in enumerate([("Video bruto",video),("Referencia",ref)]):
 ttk.Label(panel,text=name).grid(row=i,column=0,sticky="w")
 ttk.Entry(panel,textvariable=var).grid(row=i,column=1,sticky="ew",padx=8,pady=6)
 ttk.Button(panel,text="Selecionar",command=lambda v=var:pick(v)).grid(row=i,column=2)
ttk.Checkbutton(panel,text="Remover fundo nas cenas selecionadas (mais demorado)",variable=depth).grid(row=2,column=1,sticky="w")
bar=ttk.Frame(root);bar.pack(fill="x",padx=20)
for n,f in [("EDITAR AUTOMATICAMENTE",start),("Diagnostico",diagnose),("Videos prontos",outputs),("Logs",lambda:os.startfile(str(LOG))),("Parar",stop)]:ttk.Button(bar,text=n,command=f).pack(side="left",padx=3,pady=5)
tk.Label(root,textvariable=status,fg="#B5E66B",bg="#171717").pack(anchor="w",padx=22,pady=8)
console=tk.Text(root,bg="#222",fg="#eee",state="disabled",wrap="word");console.pack(fill="both",expand=True,padx=20,pady=10)
root.protocol("WM_DELETE_WINDOW",close);root.after(800,tick);root.mainloop()
