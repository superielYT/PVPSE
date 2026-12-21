"""PVPSE 2.0: original native Qt launcher with isolated Minecraft engine."""
from __future__ import annotations
import json, os, sys, threading, queue, subprocess, webbrowser, wave, math, struct
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QPixmap, QIcon
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QFrame,QLabel,QPushButton,QVBoxLayout,QHBoxLayout,QGridLayout,QStackedWidget,QLineEdit,QComboBox,QCheckBox,QProgressBar,QGraphicsOpacityEffect,QMessageBox,QScrollArea)
from engine import (LauncherError, LAUNCHER_VERSION, MC_VERSION, PVPSE_VERSION, browser_login, install_client, installed_version, launch_game, valid_client_id)
from profiles import PROFILES, apply_profile, check_updates, RELEASE_PAGE

ROOT=Path(os.environ["LOCALAPPDATA"])/"PVPSE Launcher" if os.name=="nt" and os.environ.get("LOCALAPPDATA") else Path.home()/".pvpse-launcher"
ASSETS=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))
REPO="https://github.com/superielYT/PVPSE"
SITE="https://github.com/superielvooryt-collab/pvpse-client-site"
STYLE="""
QWidget{background:#101116;color:#f5f3f4;font-size:13px;font-family:Arial;}
QFrame#rail{background:#14151b;border-right:1px solid #2a2933;}
QFrame#panel{background:#1b1c25;border:1px solid #33313d;border-radius:15px;}
QFrame#hero{background:qlineargradient(x1:0,y1:1,x2:1,y2:0,stop:0 #351b24,stop:.6 #281b2b,stop:1 #141f35);border:1px solid #805044;border-radius:20px;}
QLabel{background:transparent;}
QLabel#muted{color:#a6a7b6;} QLabel#accent{color:#ff9158;font-weight:700;} QLabel#headline{font-size:35px;font-weight:900;} QLabel#title{font-size:21px;font-weight:700;}
QPushButton{background:#272934;border:1px solid #383a48;border-radius:9px;padding:12px 15px;font-weight:700;text-align:center;}
QPushButton:hover{background:#383746;border-color:#ff925e;}
QPushButton:pressed{background:#63372b;}
QPushButton:disabled{color:#777885;background:#1a1b22;border-color:#292b34;}
QPushButton#primary{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #ffa357,stop:1 #ff5b43);color:#171019;border:none;font-size:15px;padding:17px;}
QPushButton#primary:hover{background:#ffb27b;} QPushButton#primary:disabled{background:#49322d;color:#c09686;}
QPushButton#nav{text-align:left;background:transparent;border:1px solid transparent;padding:12px;}
QPushButton#nav:checked{background:#36272c;color:#ffad7a;border:1px solid #674237;}
QLineEdit,QComboBox{background:#101118;border:1px solid #454553;border-radius:8px;padding:10px;selection-background-color:#a44925;}
QComboBox QAbstractItemView{background:#20212a;color:white;selection-background-color:#a44925;}
QProgressBar{border:0;background:#30313c;border-radius:5px;height:9px;text-align:center;} QProgressBar::chunk{border-radius:5px;background:#ff7948;}
QCheckBox{spacing:9px;background:transparent;} QScrollArea{border:0;} QToolTip{color:white;background:#20212b;}
"""
def label(text="", name="", wrap=False):
    w=QLabel(text);w.setObjectName(name);w.setWordWrap(wrap);w.setTextFormat(Qt.TextFormat.PlainText);return w
def panel(name="panel"):
    w=QFrame();w.setObjectName(name);l=QVBoxLayout(w);l.setContentsMargins(21,19,21,19);l.setSpacing(11);return w,l
def row(*widgets):
    l=QHBoxLayout();l.setSpacing(10)
    for w in widgets:l.addWidget(w,1)
    return l

class Launcher(QMainWindow):
    def __init__(self, smoke=False):
        super().__init__();self.smoke=smoke;self.root=ROOT;self.root.mkdir(parents=True,exist_ok=True)
        self.settings=self.load();self.session=None;self.game=None;self.task=None;self.cancel=threading.Event();self.events=queue.Queue();self.update_busy=False;self.anim=None
        self.setWindowTitle("PVPSE • Ignite 2.0 Preview");self.resize(1060,730);self.setMinimumSize(820,620)
        self.setWindowIcon(QIcon(str(ASSETS/"logo.png")));self.setStyleSheet(STYLE)
        outer=QWidget();self.setCentralWidget(outer);layout=QHBoxLayout(outer);layout.setContentsMargins(0,0,0,0);layout.setSpacing(0)
        rail=QFrame();rail.setObjectName("rail");rail.setFixedWidth(205);nav=QVBoxLayout(rail);nav.setContentsMargins(17,25,17,20);nav.setSpacing(9)
        brand=QLabel();brand.setPixmap(QPixmap(str(ASSETS/"logo.png")).scaled(70,70,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation));brand.setAlignment(Qt.AlignmentFlag.AlignCenter);nav.addWidget(brand)
        title=label("PVPSE  /  IGNITE","accent");title.setAlignment(Qt.AlignmentFlag.AlignCenter);nav.addWidget(title);nav.addSpacing(15)
        self.stack=QStackedWidget();self.navs=[]
        for i,name in enumerate(("Overview","Performance","Account","Updates")):
            b=self.button(name,lambda i=i:self.page(i),"nav");b.setCheckable(True);nav.addWidget(b);self.navs.append(b)
        nav.addStretch();self.account=label("Not signed in","muted",True);nav.addWidget(self.account);nav.addWidget(self.button("Game folder",self.open_folder));nav.addWidget(self.button("Project website",lambda:webbrowser.open(SITE)));nav.addWidget(label("2.0.0  /  PREVIEW","muted"));layout.addWidget(rail)
        content=QWidget();col=QVBoxLayout(content);col.setContentsMargins(25,21,25,17);col.setSpacing(12)
        top=QHBoxLayout();top.addWidget(label("IGNITE DESKTOP","accent"));top.addStretch();top.addWidget(label("Minecraft "+MC_VERSION+"  •  Fabric","muted"));col.addLayout(top)
        col.addWidget(self.stack,1);self.status=label("Sign in to begin. Your game stays in a separate folder.","muted",True);col.addWidget(self.status)
        self.progress=QProgressBar();self.progress.setRange(0,100);self.progress.setTextVisible(False);self.progress.setValue(0);col.addWidget(self.progress);layout.addWidget(content,1)
        self.overview();self.performance();self.account_page();self.updates();self.page(0,False);self.refresh()
        self.timer=QTimer(self);self.timer.timeout.connect(self.poll);self.timer.start(100)
        if not smoke: QTimer.singleShot(900,lambda:self.auto_check(False))
    def load(self):
        try:
            d=json.loads((self.root/"settings.json").read_text());return d if isinstance(d,dict) else {}
        except (OSError,ValueError):return {}
    def save(self):
        try:
            data={"client_id":self.client.text().strip(),"ram":int(self.ram.currentText()),"profile":self.profile.currentText(),"sound":self.sound.isChecked(),"motion":self.motion.isChecked(),"updates":self.auto.isChecked()}
            path=self.root/"settings.json";temp=path.with_suffix(".tmp");temp.write_text(json.dumps(data,indent=2));temp.replace(path)
        except (OSError,ValueError): self.status.setText("Preferences could not be saved.")
    def button(self,text,fn,kind=""):
        b=QPushButton(text);b.setObjectName(kind);b.clicked.connect(lambda checked=False:(self.click_sound(),fn()));return b
    def add_page(self):
        page=QWidget();l=QVBoxLayout(page);l.setContentsMargins(0,0,0,0);l.setSpacing(12);scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(page);self.stack.addWidget(scroll);return l
    def overview(self):
        l=self.add_page();hero,h=panel("hero");h.addWidget(label("PVPSE  /  SEASON IGNITE","accent"));h.addWidget(label("Ready to ignite?","headline"));h.addWidget(label("One launcher. Your licensed Minecraft Java setup.","muted",True));h.addSpacing(13)
        self.playbtn=self.button("▶   PLAY PVPSE",self.play,"primary");self.installbtn=self.button("Install / Repair",self.install);h.addLayout(row(self.playbtn,self.installbtn));l.addWidget(hero)
        a,al=panel();al.addWidget(label("CLIENT","accent"));al.addWidget(label(PVPSE_VERSION,"title"));al.addWidget(label("Fabric edition • verified packages","muted",True))
        b,bl=panel();bl.addWidget(label("ACTIVE PROFILE","accent"));self.profile_summary=label("Balanced","title");bl.addWidget(self.profile_summary);self.memory_summary=label("4 GB memory","muted");bl.addWidget(self.memory_summary)
        l.addLayout(row(a,b));c,cl=panel();cl.addWidget(label("Installation status","title"));self.install_state=label("Not checked","muted",True);cl.addWidget(self.install_state);cl.addWidget(self.button("Manage account",lambda:self.page(2)));l.addWidget(c);l.addStretch()
    def performance(self):
        l=self.add_page();l.addWidget(label("Performance","headline"));l.addWidget(label("Choose actual Minecraft settings, not simulated FPS numbers.","muted",True));p,pl=panel()
        pl.addWidget(label("Game profile","title"));self.profile=QComboBox();self.profile.addItems(["Competitive","Balanced","Visual","Custom"]);v=self.settings.get("profile","Balanced");self.profile.setCurrentText(v if v in ("Competitive","Balanced","Visual","Custom") else "Balanced");pl.addWidget(self.profile)
        self.details=label("","muted",True);pl.addWidget(self.details);pl.addWidget(label("Memory allocation (GB)","title"));self.ram=QComboBox();self.ram.addItems(["2","3","4","6","8"]);v=str(self.settings.get("ram",4));self.ram.setCurrentText(v if v in ["2","3","4","6","8"] else "4");pl.addWidget(self.ram);pl.addWidget(label("Use an amount appropriate for your Mac or PC. Presets apply to the dedicated game options after Minecraft creates them. Custom leaves settings unchanged.","muted",True));l.addWidget(p)
        fx,fl=panel();fl.addWidget(label("Experience","title"));self.sound=QCheckBox("Interface sounds");self.sound.setChecked(bool(self.settings.get("sound",False)));self.motion=QCheckBox("Smooth page transitions");self.motion.setChecked(bool(self.settings.get("motion",True)));fl.addWidget(self.sound);fl.addWidget(self.motion);fl.addWidget(self.button("Test sound",lambda:self.click_sound(True)));l.addWidget(fx);l.addStretch()
        self.profile.currentTextChanged.connect(self.profile_changed);self.ram.currentTextChanged.connect(self.profile_changed);self.profile_changed()
    def profile_changed(self,*_):
        v=self.profile.currentText();self.profile_summary.setText(v);self.memory_summary.setText(self.ram.currentText()+" GB memory");p=PROFILES.get(v);self.details.setText(f"Render {p['renderDistance']} chunks • simulation {p['simulationDistance']} • cap {p['maxFps']} FPS • VSync {p['enableVsync']}" if p else "Keep your in-game settings.")
    def account_page(self):
        l=self.add_page();l.addWidget(label("Microsoft account","headline"));p,pl=panel();pl.addWidget(label("Secure browser sign-in","title"));pl.addWidget(label("Sign in directly with Microsoft. A licensed Java account and an approved PVPSE public app ID are required. No password or secret is entered here.","muted",True))
        self.client=QLineEdit(str(self.settings.get("client_id","")));self.client.setPlaceholderText("Approved PVPSE application (client) ID");pl.addWidget(self.client);self.loginbtn=self.button("Open Microsoft sign-in",self.login,"primary");self.cancelbtn=self.button("Cancel sign-in",self.cancel.set);self.logoutbtn=self.button("Sign out",self.logout);pl.addWidget(self.loginbtn);pl.addLayout(row(self.cancelbtn,self.logoutbtn));l.addWidget(p);l.addStretch()
    def updates(self):
        l=self.add_page();l.addWidget(label("Updates","headline"));p,pl=panel();pl.addWidget(label("Launcher "+LAUNCHER_VERSION,"title"));self.auto=QCheckBox("Automatically check for launcher releases on startup");self.auto.setChecked(bool(self.settings.get("updates",True)));pl.addWidget(self.auto);self.update_label=label("No update check yet.","muted",True);pl.addWidget(self.update_label);self.checkbtn=self.button("Check for updates",self.auto_check);pl.addWidget(self.checkbtn);pl.addWidget(self.button("Official releases",lambda:webbrowser.open(RELEASE_PAGE)));pl.addWidget(label("Preview updates are downloaded manually from official releases. Unsigned executables are never installed automatically. Play checks and repairs the pinned client packages.","muted",True));l.addWidget(p);l.addStretch()
    def page(self,i,animate=True):
        self.stack.setCurrentIndex(i)
        for n,b in enumerate(self.navs):b.setChecked(n==i)
        if animate and getattr(self,"motion",None) and self.motion.isChecked():
            w=self.stack.currentWidget();eff=QGraphicsOpacityEffect(w);w.setGraphicsEffect(eff);self.anim=QPropertyAnimation(eff,b"opacity",self);self.anim.setDuration(190);self.anim.setStartValue(.45);self.anim.setEndValue(1.0);self.anim.setEasingCurve(QEasingCurve.Type.OutCubic);self.anim.start()
    def click_sound(self,force=False):
        if not force and not (getattr(self,"sound",None) and self.sound.isChecked()):return
        def sound():
            try:
                path=self.root/"ignite-ui.wav"
                if not path.exists():
                    with wave.open(str(path),"wb") as w:
                        w.setparams((1,2,22050,0,"NONE","not compressed"))
                        w.writeframes(b"".join(struct.pack("<h",int(3500*math.sin(2*math.pi*(510+140*i/1800)*i/22050)*(1-i/1800))) for i in range(1800)))
                if os.name=="nt":
                    import winsound
                    winsound.PlaySound(str(path),winsound.SND_FILENAME|winsound.SND_ASYNC)
                elif sys.platform=="darwin":subprocess.Popen(["/usr/bin/afplay",str(path)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            except (OSError,RuntimeError,ValueError):pass
        threading.Thread(target=sound,daemon=True).start()
    def status_event(self,s):self.events.put(("status",str(s)))
    def progress_event(self,a,b):self.events.put(("progress",max(0,min(100,int(100*a/max(1,b))))))
    def worker(self,name,fn):
        if self.task:return
        self.task=name;self.cancel.clear();self.refresh()
        def work():
            try:self.events.put(("done",name,fn()))
            except LauncherError as e:self.events.put(("error",name,str(e)))
            except Exception:self.events.put(("error",name,"Operation failed. Check your connection or setup. Authentication details were not logged."))
        threading.Thread(target=work,daemon=True).start()
    def login(self):
        try:cid=valid_client_id(self.client.text())
        except LauncherError as e:self.status.setText(str(e));return
        self.save();self.status.setText("Opening Microsoft in your default browser…");self.worker("login",lambda:browser_login(cid,self.status_event,self.cancel))
    def logout(self):
        self.session=None;self.account.setText("Not signed in");self.status.setText("Signed out. Session removed from memory.");self.refresh()
    def install(self):
        if self.session:self.worker("install",lambda:install_client(self.root,self.status_event,self.progress_event))
        else:self.page(2)
    def play(self):
        if not self.session:self.page(2);return
        self.save();session=self.session;ram=int(self.ram.currentText());profile=self.profile.currentText()
        def work():
            if installed_version(self.root) is None:install_client(self.root,self.status_event,self.progress_event)
            apply_profile(self.root,profile)
            return launch_game(self.root,session,ram,self.status_event)
        self.worker("play",work)
    def auto_check(self, manual=True):
        if self.update_busy or self.smoke:return
        # Timer-triggered check observes opt-out; explicit checks work regardless.
        if not manual and not self.auto.isChecked():return
        self.update_busy=True;self.checkbtn.setEnabled(False);self.update_label.setText("Checking official GitHub releases…")
        def work():
            try:self.events.put(("update",check_updates(),True))
            except Exception:self.events.put(("update",None,False))
        threading.Thread(target=work,daemon=True).start()
    def refresh(self):
        running=self.game is not None and self.game.poll() is None;idle=not self.task and not running
        self.playbtn.setEnabled(idle);self.installbtn.setEnabled(idle);self.loginbtn.setEnabled(idle and not self.session);self.logoutbtn.setEnabled(idle and bool(self.session));self.cancelbtn.setEnabled(self.task=="login");self.client.setEnabled(idle and not self.session);self.profile.setEnabled(idle);self.ram.setEnabled(idle)
        self.playbtn.setText("▶   PLAY PVPSE" if self.session else "SIGN IN TO PLAY")
    def poll(self):
        while True:
            try:m=self.events.get_nowait()
            except queue.Empty:break
            if m[0]=="status":self.status.setText(m[1])
            elif m[0]=="progress":self.progress.setValue(m[1])
            elif m[0]=="update":
                self.update_busy=False;self.checkbtn.setEnabled(True);self.update_label.setText("Update available: "+m[1]+". Open official releases." if m[1] else "No newer stable launcher release found." if m[2] else "Update check unavailable. Try again.")
            elif m[0] in ("done","error"):
                self.task=None;name=m[1]
                if m[0]=="error":self.status.setText(m[2])
                elif name=="login":self.session=m[2];self.account.setText("Signed in: "+self.session.name);self.status.setText("Licensed Minecraft profile verified.");self.page(0)
                elif name=="install":self.install_state.setText("Installed • verified");self.status.setText("Ready to play.")
                elif name=="play":self.game,self.session=m[2];self.install_state.setText("Minecraft running");self.status.setText("Minecraft launched.")
                self.refresh()
        if self.game is not None and self.game.poll() is not None:
            code=self.game.returncode;self.game=None;self.install_state.setText("Installed");self.status.setText("Minecraft closed." if code==0 else f"Minecraft exited with code {code}. See game logs.");self.refresh()
    def open_folder(self):
        path=self.root/"game";path.mkdir(exist_ok=True)
        try:
            if os.name=="nt":os.startfile(str(path))
            else:subprocess.Popen(["open" if sys.platform=="darwin" else "xdg-open",str(path)])
        except OSError:self.status.setText(str(path))
    def closeEvent(self,event):
        if self.task and self.task!="login":
            QMessageBox.information(self,"PVPSE","Wait for the current operation to finish.");event.ignore();return
        self.cancel.set();self.session=None
        if not self.smoke:self.save()
        event.accept()

if __name__=="__main__":
    smoke="--smoke-test" in sys.argv
    app=QApplication(sys.argv);window=Launcher(smoke);window.show()
    if smoke:QTimer.singleShot(350,app.quit)
    sys.exit(app.exec())
