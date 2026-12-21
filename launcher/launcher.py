"""Original PVPSE desktop launcher — separate from the Minecraft process."""
from __future__ import annotations

import json
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import webbrowser

from engine import (LauncherError, LAUNCHER_VERSION, MC_VERSION, PVPSE_VERSION, browser_login,
                    install_client, installed_version, launch_game, valid_client_id)

BG = "#0e0e12"; SIDEBAR="#141419"; PANEL="#1a1a21"; LINE="#343139"
FG="#f9f3ee"; MUTED="#aba7b0"; ORANGE="#ff762d"; GOLD="#ffbd75"
APP_ROOT = Path(os.environ["LOCALAPPDATA"]) / "PVPSE Launcher" if os.name == "nt" and os.environ.get("LOCALAPPDATA") else Path.home() / ".pvpse-launcher"
ASSET_ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
REPO = "https://github.com/superielYT/PVPSE"
SITE_REPO = "https://github.com/superielvooryt-collab/pvpse-client-site"

class Launcher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"PVPSE Client | Launcher {LAUNCHER_VERSION} • Developer Preview")
        self.geometry("1000x685")
        self.minsize(890, 650)
        self.configure(bg=BG)
        self.queue = queue.Queue()
        self.session = None
        self.game = None
        self.busy = False
        self.cancel = threading.Event()
        self.task = None
        APP_ROOT.mkdir(parents=True, exist_ok=True)
        self.settings = self.load_settings()
        self.client_id = tk.StringVar(value=self.settings.get("client_id", ""))
        self.ram = tk.StringVar(value=str(self.settings.get("ram", 4)))
        if self.ram.get() not in ("2","3","4","6","8"): self.ram.set("4")
        self.account_text = tk.StringVar(value="Not signed in")
        self.status_text = tk.StringVar(value="Sign in with a licensed Microsoft account to begin.")
        self.install_text = tk.StringVar(value="Not checked")
        self.draw()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.after(100, self.poll)
        self.refresh_controls()

    def load_settings(self):
        try:
            value = json.loads((APP_ROOT / "settings.json").read_text())
            return value if isinstance(value, dict) else {}
        except (OSError, ValueError): return {}

    def save_settings(self):
        # The client ID is public metadata, not a secret. No credentials are persisted.
        try:
            target = APP_ROOT / "settings.json"
            temp = target.with_suffix(".tmp")
            temp.write_text(json.dumps({"client_id": self.client_id.get().strip(), "ram": int(self.ram.get())}, indent=2))
            temp.replace(target)
        except (OSError, ValueError):
            self.status_text.set("Could not save local preferences.")

    def text(self, parent, value="", size=13, color=FG, bold=False, bg=PANEL, **kw):
        return tk.Label(parent, text=value, bg=bg, fg=color, font=("Segoe UI",size,"bold" if bold else "normal"), **kw)

    def btn(self, parent, label, command, primary=False, **kw):
        b = tk.Button(parent,text=label,command=command,bg=ORANGE if primary else "#28262d",fg="#161014" if primary else FG,
                      activebackground=GOLD if primary else "#423a3b",activeforeground="#161014" if primary else FG,
                      disabledforeground="#827d83",font=("Segoe UI",12,"bold"),relief="flat",padx=14,pady=9,
                      cursor="hand2",borderwidth=0,highlightthickness=0,**kw)
        return b

    def draw(self):
        style=ttk.Style(self);style.theme_use("clam")
        style.configure("PVPSE.Horizontal.TProgressbar", troughcolor="#29252b", background=ORANGE, bordercolor=LINE, lightcolor=ORANGE, darkcolor=ORANGE)
        style.configure("TCombobox",fieldbackground="#27252c",background="#27252c",foreground=FG,selectbackground="#27252c",selectforeground=FG)
        sidebar=tk.Frame(self,bg=SIDEBAR,width=222);sidebar.pack(side="left",fill="y");sidebar.pack_propagate(False)
        header=tk.Frame(sidebar,bg=SIDEBAR);header.pack(fill="x",padx=23,pady=(30,13))
        self.text(header,"PVPSE.",25,ORANGE,True,SIDEBAR).pack(anchor="w")
        self.text(header,"IGNITE LAUNCHER",10,GOLD,True,SIDEBAR).pack(anchor="w")
        self.text(sidebar,"PLAY",13,FG,True,SIDEBAR).pack(anchor="w",padx=24,pady=(27,5))
        self.text(sidebar,"Minecraft Java "+MC_VERSION,11,MUTED,False,SIDEBAR).pack(anchor="w",padx=24)
        self.text(sidebar,"Fabric • PVPSE "+PVPSE_VERSION,10,MUTED,False,SIDEBAR).pack(anchor="w",padx=24)
        tk.Frame(sidebar,bg=LINE,height=1).pack(fill="x",padx=22,pady=20)
        self.text(sidebar,"ACCOUNT",10,GOLD,True,SIDEBAR).pack(anchor="w",padx=24)
        self.text(sidebar,size=13,bg=SIDEBAR,textvariable=self.account_text,wraplength=167,justify="left").pack(anchor="w",padx=24,pady=(8,2))
        self.signin=self.btn(sidebar,"Microsoft sign-in",self.login,True);self.signin.pack(fill="x",padx=20,pady=(15,5))
        self.signout=self.btn(sidebar,"Sign out",self.logout);self.signout.pack(fill="x",padx=20,pady=5)
        self.cancelbtn=self.btn(sidebar,"Cancel sign-in",self.cancel_login);self.cancelbtn.pack(fill="x",padx=20,pady=5)
        bottom=tk.Frame(sidebar,bg=SIDEBAR);bottom.pack(side="bottom",fill="x",padx=20,pady=24)
        self.btn(bottom,"GitHub",lambda:webbrowser.open(REPO)).pack(fill="x",pady=4)
        self.btn(bottom,"Open game folder",self.open_folder).pack(fill="x",pady=4)
        self.text(bottom,"Preview v"+LAUNCHER_VERSION,10,MUTED,False,SIDEBAR).pack(anchor="w",pady=(12,0))

        area=tk.Frame(self,bg=BG);area.pack(side="left",fill="both",expand=True,padx=25,pady=22)
        hero=tk.Frame(area,bg="#221817",highlightthickness=1,highlightbackground="#75422b",height=174);hero.pack(fill="x");hero.pack_propagate(False)
        words=tk.Frame(hero,bg="#221817");words.pack(side="left",fill="both",expand=True,padx=22,pady=20)
        self.text(words,"PVPSE CLIENT",11,GOLD,True,"#221817").pack(anchor="w")
        self.text(words,"Ignite your game.",27,FG,True,"#221817").pack(anchor="w",pady=8)
        self.text(words,"A standalone launcher for the Fabric edition.",12,MUTED,False,"#221817",wraplength=355,justify="left").pack(anchor="w")
        canvas=tk.Canvas(hero,width=175,height=168,bg="#221817",highlightthickness=0);canvas.pack(side="right",padx=9)
        try:
            # Frame the original flame visually; scale uniformly without stretching.
            self.logo=tk.PhotoImage(file=str(ASSET_ROOT/"logo.png")).subsample(7,7)
            canvas.create_image(-158,-53,anchor="nw",image=self.logo)
        except tk.TclError:
            canvas.create_text(87,84,text="PVPSE",fill=ORANGE,font=("Segoe UI",24,"bold"))
        settings=tk.Frame(area,bg=PANEL,highlightthickness=1,highlightbackground=LINE);settings.pack(fill="x",pady=15)
        self.text(settings,"Launcher settings",16,FG,True).pack(anchor="w",padx=18,pady=(14,5))
        form=tk.Frame(settings,bg=PANEL);form.pack(fill="x",padx=18,pady=(4,12))
        form.columnconfigure(0,weight=1)
        self.text(form,"Approved Microsoft Application (client) ID",11,MUTED).grid(row=0,column=0,sticky="w")
        self.text(form,"Memory (GB)",11,MUTED).grid(row=0,column=1,sticky="w",padx=(14,0))
        self.id_entry=tk.Entry(form,textvariable=self.client_id,bg="#28262d",fg=FG,insertbackground=FG,relief="flat",font=("Segoe UI",11))
        self.id_entry.grid(row=1,column=0,sticky="ew",ipady=8,pady=4)
        self.combo=ttk.Combobox(form,textvariable=self.ram,values=("2","3","4","6","8"),state="readonly",width=8)
        self.combo.grid(row=1,column=1,sticky="w",padx=(14,0))
        self.text(settings,"This preview needs PVPSE's approved public app ID. No password or secret is entered here.",10,MUTED,wraplength=620,justify="left").pack(anchor="w",padx=18,pady=(0,12))
        state=tk.Frame(area,bg=PANEL,highlightthickness=1,highlightbackground=LINE);state.pack(fill="x")
        self.text(state,"Client status",16,FG,True).pack(anchor="w",padx=18,pady=(14,0))
        self.text(state,bg=PANEL,color=GOLD,size=12,textvariable=self.install_text).pack(anchor="w",padx=18,pady=(3,8))
        self.progress=ttk.Progressbar(state,style="PVPSE.Horizontal.TProgressbar",mode="determinate",maximum=100,value=0)
        self.progress.pack(fill="x",padx=18,pady=4)
        self.text(state,textvariable=self.status_text,bg=PANEL,color=MUTED,size=11,wraplength=650,justify="left").pack(anchor="w",padx=18,pady=(3,14))
        actions=tk.Frame(area,bg=BG);actions.pack(fill="x",pady=15)
        self.installbtn=self.btn(actions,"INSTALL / REPAIR",self.install);self.installbtn.pack(side="left",fill="x",expand=True,padx=(0,7))
        self.playbtn=self.btn(actions,"PLAY PVPSE",self.play,True);self.playbtn.pack(side="left",fill="x",expand=True,padx=(7,0))
        self.text(area,"Independent client. Not affiliated with Mojang or Microsoft. Minecraft ownership required.",10,MUTED,False,BG,wraplength=690,justify="left").pack(anchor="w")

    def refresh_controls(self):
        running=self.game is not None and self.game.poll() is None
        signed=self.session is not None
        self.signin.configure(state="disabled" if self.busy or running else "normal")
        self.signout.configure(state="normal" if signed and not self.busy and not running else "disabled")
        self.cancelbtn.configure(state="normal" if self.busy and self.task=="login" else "disabled")
        self.installbtn.configure(state="normal" if signed and not self.busy and not running else "disabled")
        self.playbtn.configure(state="normal" if signed and not self.busy and not running else "disabled")
        self.id_entry.configure(state="disabled" if self.busy or running or signed else "normal")
        self.combo.configure(state="disabled" if self.busy or running else "readonly")
        if running: self.install_text.set("Minecraft running")

    def start_worker(self, name, fn):
        if self.busy: return
        self.busy=True; self.task=name; self.cancel.clear(); self.refresh_controls()
        def worker():
            try: self.queue.put(("done",name,fn()))
            except LauncherError as e: self.queue.put(("error",name,str(e)))
            except Exception:
                # Exceptions from third-party auth/network libraries can contain secrets.
                self.queue.put(("error",name,"Operation failed. Check your connection and installation. No authentication details were logged."))
        threading.Thread(target=worker,daemon=True).start()

    def status(self, value): self.queue.put(("status",value))
    def report_progress(self, current, maximum): self.queue.put(("progress",max(0,min(100,100*current/max(1,maximum)))))
    def login(self):
        try: identifier=valid_client_id(self.client_id.get())
        except LauncherError as e: self.status_text.set(str(e)); return
        self.save_settings();self.status_text.set("Opening Microsoft sign-in…")
        self.start_worker("login",lambda:browser_login(identifier,self.status,self.cancel))
    def cancel_login(self): self.cancel.set();self.status_text.set("Cancelling sign-in…")
    def logout(self):
        self.session=None;self.account_text.set("Not signed in");self.status_text.set("Signed out. Tokens removed from this launcher session.");self.refresh_controls()
    def install(self):
        if not self.session:return
        self.save_settings();self.start_worker("install",lambda:install_client(APP_ROOT,self.status,self.report_progress))
    def play(self):
        if not self.session:return
        self.save_settings()
        session=self.session; ram=int(self.ram.get())
        def work():
            # If no installation is available, the PLAY button sets it up before launching.
            if installed_version(APP_ROOT) is None:
                install_client(APP_ROOT,self.status,self.report_progress)
            return launch_game(APP_ROOT,session,ram,self.status)
        self.start_worker("play",work)

    def poll(self):
        while True:
            try: msg=self.queue.get_nowait()
            except queue.Empty: break
            if msg[0]=="status": self.status_text.set(msg[1])
            elif msg[0]=="progress": self.progress.configure(value=msg[1])
            elif msg[0]=="error":
                self.busy=False;self.task=None;self.status_text.set(msg[2]);self.refresh_controls()
                if msg[1]=="login": self.account_text.set("Not signed in" if not self.session else self.session.name)
            elif msg[0]=="done":
                _,name,result=msg;self.busy=False;self.task=None
                if name=="login":
                    self.session=result;self.account_text.set(result.name);self.status_text.set("Minecraft profile verified. Ready to install or play.");self.install_text.set("Press Play to install and start")
                elif name=="install":
                    self.install_text.set("Installed • integrity verified")
                    self.status_text.set("PVPSE installed. Press Play to launch.")
                elif name=="play":
                    self.game,self.session=result;self.status_text.set("Minecraft started in the separate PVPSE game directory.")
                self.refresh_controls()
        if self.game is not None and self.game.poll() is not None:
            code=self.game.returncode;self.game=None
            self.install_text.set("Installed")
            self.status_text.set("Minecraft closed." if code==0 else f"Minecraft exited with code {code}. Game logs are in the PVPSE game folder.")
            self.refresh_controls()
        self.after(100,self.poll)

    def open_folder(self):
        path=APP_ROOT/"game";path.mkdir(exist_ok=True)
        try:
            if os.name=="nt": os.startfile(str(path))
            elif sys.platform=="darwin": subprocess.Popen(["open",str(path)])
            else: subprocess.Popen(["xdg-open",str(path)])
        except OSError: self.status_text.set("Game folder: "+str(path))

    def close(self):
        if self.busy:
            if self.task=="login": self.cancel.set()
            else:
                messagebox.showinfo("PVPSE","Wait for installation or launch to finish before closing.")
                return
        self.session=None
        self.save_settings()
        self.destroy()

if __name__ == "__main__":
    Launcher().mainloop()
