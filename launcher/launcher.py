"""PVPSE 2.0: original native Qt launcher with isolated Minecraft engine."""
from __future__ import annotations
import base64, json, os, sys, threading, queue, subprocess, webbrowser, wave, math, struct, shutil, tempfile
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPointF, QRectF
from PySide6.QtGui import QPixmap, QIcon, QPainter, QPainterPath, QColor, QRadialGradient, QCursor, QBrush
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QFrame,QLabel,QPushButton,QVBoxLayout,QHBoxLayout,QGridLayout,QStackedWidget,QLineEdit,QComboBox,QCheckBox,QProgressBar,QGraphicsOpacityEffect,QMessageBox,QScrollArea,QInputDialog,QColorDialog,QSlider,QSplashScreen,QFileDialog,QPlainTextEdit)
from engine import (LauncherError, LAUNCHER_VERSION, MC_VERSION, PVPSE_VERSION, browser_login, install_client, installed_version, launch_game, valid_client_id, VANILLA_VERSIONS, install_vanilla, launch_vanilla, select_client_package)
from profiles import PROFILES, apply_profile, restore_profile, check_updates, RELEASE_PAGE
from local_profiles import LocalProfiles, portable_profile, import_profile, MAX_PROFILE_BYTES
from hardware import detect_hardware, detect_device_models
from mod_library import list_mods, toggle_mod
from pc_support import memory_warning
from diagnostics import backup_preferences, diagnostic_report

TRANSLATIONS={"Automatically install compatible PVPSE patches":["Installeer automatisch compatibele PVPSE-patches","Installer automatiquement les correctifs PVPSE compatibles"],"Back up profiles":["Back-up van profielen","Sauvegarder les profils"],"Copy diagnostics":["Kopieer diagnose","Copier le diagnostic"],"Home":["Home","Accueil"],"Performance":["Prestaties","Performance"],"Accounts":["Accounts","Comptes"],"Updates":["Updates","Mises à jour"],"HUD & Hub":["HUD & Hub","HUD et communauté"],"Game folder":["Gamemap","Dossier du jeu"],"Project website":["Projectwebsite","Site du projet"],"Ready to ignite?":["Klaar om te spelen?","Prêt à jouer ?"],"One launcher. Your licensed Minecraft Java setup.":["Eén launcher voor jouw gelicentieerde Minecraft Java.","Un lanceur pour votre Minecraft Java sous licence."],"Install / Repair":["Installeren / herstellen","Installer / réparer"],"Installation status":["Installatiestatus","État de l’installation"],"Manage profiles & account":["Profielen en account beheren","Gérer les profils et le compte"],"HUD studio & news":["HUD-studio en nieuws","Studio HUD et actualités"],"Game profile":["Gameprofiel","Profil de jeu"],"Memory allocation (GB)":["Geheugen (GB)","Mémoire (Go)"],"Detected hardware":["Gedetecteerde hardware","Matériel détecté"],"Experience":["Ervaring","Expérience"],"Interface sounds":["Interfacegeluiden","Sons de l’interface"],"Smooth page transitions and mouse glow":["Vloeiende overgangen en muisgloed","Transitions fluides et lueur de souris"],"Choose accent color":["Kies accentkleur","Choisir une couleur"],"Glow intensity":["Gloedsterkte","Intensité de lueur"],"Test sound":["Test geluid","Tester le son"],"Profiles & account":["Profielen en account","Profils et compte"],"Local profiles • offline":["Lokale profielen • offline","Profils locaux • hors ligne"],"Add local profile":["Voeg lokaal profiel toe","Ajouter un profil local"],"Secure browser sign-in":["Veilige browserlogin","Connexion sécurisée"],"Open Microsoft sign-in":["Open Microsoft-login","Ouvrir la connexion Microsoft"],"Cancel sign-in":["Annuleer login","Annuler la connexion"],"Sign out":["Afmelden","Se déconnecter"],"Automatically check for launcher releases on startup":["Zoek automatisch naar updates bij starten","Vérifier automatiquement les mises à jour"],"Check for updates":["Zoek updates","Rechercher des mises à jour"],"Official releases":["Officiële releases","Versions officielles"],"HUD & community":["HUD en community","HUD et communauté"],"HUD studio":["HUD-studio","Studio HUD"],"Reset HUD preview":["Reset HUD-preview","Réinitialiser l’aperçu HUD"],"Open interactive HUD Studio":["Open interactieve HUD-studio","Ouvrir le studio HUD interactif"],"Explore features":["Bekijk functies","Découvrir les fonctions"],"Client downloads":["Clientdownloads","Téléchargements"],"Release notes":["Release notes","Notes de version"],"Help & support":["Hulp en support","Aide et assistance"],"SIGN IN TO PLAY":["MELD AAN OM TE SPELEN","CONNECTEZ-VOUS POUR JOUER"],"▶   PLAY PVPSE":["▶   SPEEL PVPSE","▶   JOUER PVPSE"],"▶   PLAY VANILLA":["▶   SPEEL VANILLA","▶   JOUER VANILLA"],"Not signed in":["Niet aangemeld","Non connecté"],"Language":["Taal","Langue"]}
TRANSLATIONS.update({"Ember guide":["Ember-gids","Guide Ember"],"Next tip":["Volgende tip","Conseil suivant"],"Local mod library":["Lokale modbibliotheek","Bibliothèque locale de mods"],"Refresh mods":["Vernieuw mods","Actualiser les mods"],"Enable / disable selected":["Geselecteerde aan/uit","Activer/désactiver la sélection"]})
TRANSLATIONS.update({"Balanced":["Gebalanceerd","Équilibré"],"Visual":["Visueel","Visuel"],"Performance: minimal effects, maximum headroom.":["Prestatie: minimale effecten, maximale rekenruimte.","Performance : effets minimaux, marge maximale."],"Balanced: good lighting with fewer effects.":["Balans: mooie verlichting met minder effecten.","Équilibré : bel éclairage avec moins d’effets."],"Visual: richer lighting, particles, clouds and transparency.":["Visueel: rijkere verlichting, deeltjes, wolken en transparantie.","Visuel : éclairage, particules, nuages et transparence améliorés."],"Choose your own level of detail.":["Kies je eigen detailniveau.","Choisissez votre niveau de détail."],"Detect CPU and GPU":["Detecteer CPU en GPU","Détecter CPU et GPU"],"Open FPS analysis":["Open FPS-analyse","Ouvrir l’analyse FPS"],"Processor and graphics models not checked.":["Processor- en grafische modellen nog niet gecontroleerd.","Processeur et GPU non vérifiés."],"Unavailable":["Niet beschikbaar","Indisponible"],"Local hardware scan completed.":["Lokale hardwarecontrole klaar.","Analyse matérielle locale terminée."],"Health":["Systeemcontrole","Diagnostic"],"Profile workshop":["Profielwerkplaats","Atelier de profils"],"Import profile":["Importeer profiel","Importer un profil"],"Export profile":["Exporteer profiel","Exporter un profil"],"Rename profile":["Hernoem profiel","Renommer le profil"],"Remove profile":["Verwijder profiel","Supprimer le profil"],"Open web profile builder":["Open profielbouwer","Ouvrir le créateur de profils"],"Local health check":["Lokale systeemcontrole","Diagnostic local"],"Refresh diagnostics":["Vernieuw diagnose","Actualiser le diagnostic"],"Copy report":["Kopieer rapport","Copier le rapport"],"Read-only checks. Nothing is uploaded or changed.":["Alleen controle. Niets wordt verstuurd of gewijzigd.","Vérifications en lecture seule. Rien n’est envoyé ni modifié."],"Restore managed video settings":["Herstel beheerde video-instellingen","Restaurer les réglages vidéo"]})
ROOT=Path(os.environ["LOCALAPPDATA"])/"PVPSE Launcher" if os.name=="nt" and os.environ.get("LOCALAPPDATA") else Path.home()/".pvpse-launcher"
ASSETS=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))
REPO="https://github.com/superielYT/PVPSE"
SITE="https://pvpse-client-site.pages.dev"
STYLE="""
QWidget{background:#101116;color:#f5f3f4;font-size:13px;font-family:Arial;}
QFrame#rail{background:#181923;border:1px solid #30303e;border-radius:26px;}
QFrame#panel{background:#191b25;border:1px solid #353645;border-radius:24px;}
QFrame#hero{background:qlineargradient(x1:0,y1:1,x2:1,y2:0,stop:0 #351b24,stop:.6 #281b2b,stop:1 #141f35);border:1px solid #805044;border-radius:29px;}
QLabel{background:transparent;}
QLabel#muted{color:#a6a7b6;} QLabel#accent{color:#ff9158;font-weight:700;} QLabel#headline{font-size:39px;font-weight:900;} QLabel#metric{font-size:28px;font-weight:800;color:#ffd2a9;} QLabel#title{font-size:21px;font-weight:700;}
QPushButton{background:#272934;border:1px solid #383a48;border-radius:17px;padding:12px 15px;font-weight:700;text-align:center;}
QPushButton:hover{background:#383746;border-color:#ff925e;}
QPushButton:pressed{background:#63372b;}
QPushButton:disabled{color:#777885;background:#1a1b22;border-color:#292b34;}
QPushButton#primary{border-radius:22px;background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #ffa357,stop:1 #ff5b43);color:#171019;border:none;font-size:15px;padding:17px;}
QPushButton#primary:hover{background:#ffb27b;} QPushButton#primary:disabled{background:#49322d;color:#c09686;}
QPushButton#nav{text-align:left;background:transparent;border:1px solid transparent;border-radius:15px;padding:9px;} QPushButton#nav:hover{background:#242534;border-color:#49404d;}
QPushButton#nav:checked{background:#36272c;color:#ffad7a;border:1px solid #674237;}
QLineEdit,QComboBox{background:#101118;border:1px solid #454553;border-radius:14px;padding:10px;selection-background-color:#a44925;}
QComboBox QAbstractItemView{background:#20212a;color:white;selection-background-color:#a44925;}
QProgressBar{border:0;background:#30313c;border-radius:5px;height:9px;text-align:center;} QProgressBar::chunk{border-radius:5px;background:#ff7948;}
QCheckBox{spacing:9px;background:transparent;} QScrollArea{border:0;background:transparent;} QScrollBar:vertical{background:transparent;width:8px;margin:3px;} QScrollBar::handle:vertical{background:#505060;border-radius:4px;min-height:24px;} QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;} QToolTip{color:white;background:#20212b;}
"""
def label(text="", name="", wrap=False):
    w=QLabel(text);w.setObjectName(name);w.setWordWrap(wrap);w.setTextFormat(Qt.TextFormat.PlainText);return w
def panel(name="panel", widget=None):
    w=widget if widget is not None else QFrame();w.setObjectName(name);l=QVBoxLayout(w);l.setContentsMargins(21,19,21,19);l.setSpacing(11);return w,l
def row(*widgets):
    l=QHBoxLayout();l.setSpacing(10)
    for w in widgets:l.addWidget(w,1)
    return l


MASCOT_PNG="iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAABDklEQVR4nO2XvQ3CMBBGswh9JGhTsAUSJSUVrEDNEpmAcRiDCtEgykAsPulyOf/FvlhCWPqKXCS/d3ZkOVX1C2NXr7qi8GICPfixrbsiEoAjKhK2CSm8a9cm2SUwGZ9QgkMgmwSFUBEbnAokS4RAeD2rBARsEF+SJFzdzyKR2n2ShLf7696dAInp3feA+8Udj8R0gRC4QyJNgMCXi8aEQ0d1JpFVwAxBYFDXFFBdAVEiZv8FgSi4KEEEXuejCBzVvwKT4D4J33ZkgXMJI4LDxrXsn0QdPKESogiL6q2IimDpkU1z0L8PAtDDkNPzNnhW7ZyCAEf4O5VLaVEBl8QscCohicz2Q4KvPrT+HzHjDcztmmco+m+RAAAAAElFTkSuQmCC"
def mascot_pixmap():
    image=QPixmap();image.loadFromData(base64.b64decode(MASCOT_PNG))
    return image

def flame_pixmap():
    image=QPixmap(str(ASSETS/"logo.png"))
    if image.width()==2048 and image.height()==2048:
        image=image.copy(1150,450,800,800)
    return image

class GlowHero(QFrame):
    def __init__(self,enabled,appearance):
        super().__init__();self.enabled=enabled;self.appearance=appearance;self.phase=0;self.cursor=QPointF(0,0);self.intensity=0.0
        self.clock=QTimer(self);self.clock.setInterval(25);self.clock.timeout.connect(self.tick);self.clock.start()
    def tick(self):
        if not self.isVisible():return
        pos=QPointF(self.mapFromGlobal(QCursor.pos()))
        active=self.enabled() and self.rect().contains(pos.toPoint())
        target=1.0 if active else 0.0
        old=self.intensity;self.intensity+=(target-self.intensity)*.14
        if active:
            if old<.015:self.cursor=pos
            self.cursor+=(pos-self.cursor)*.18
        if self.enabled():self.phase=(self.phase+.012)%(2*math.pi);self.update()
        elif abs(old-self.intensity)>.002:self.update()
    def paintEvent(self,event):
        super().paintEvent(event)
        if self.intensity<.01 and not self.enabled():return
        painter=QPainter(self);painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        clip=QPainterPath();clip.addRoundedRect(QRectF(self.rect()).adjusted(1,1,-1,-1),28,28);painter.setClipPath(clip)
        color,strength=self.appearance();tint=QColor(color)
        center=QPointF(self.width()*(.65+.15*math.sin(self.phase)),self.height()*.35)
        background=QRadialGradient(center,max(200,self.width()*.6));tint.setAlpha(int(35*strength));background.setColorAt(0,tint);tint.setAlpha(0);background.setColorAt(1,tint);painter.fillPath(clip,QBrush(background))
        glow=QRadialGradient(self.cursor,220)
        tint.setAlpha(int(85*self.intensity*strength));glow.setColorAt(0,tint)
        tint.setAlpha(int(28*self.intensity*strength));glow.setColorAt(.5,tint)
        glow.setColorAt(1,QColor(255,132,71,0))
        painter.fillPath(clip,QBrush(glow));painter.end()

class Launcher(QMainWindow):
    def __init__(self, smoke=False):
        super().__init__();self.smoke=smoke;self.root=ROOT;self.root.mkdir(parents=True,exist_ok=True)
        self.settings=self.load();self.local=LocalProfiles(self.root/"local-profiles.json",self.settings);self.settings.update(self.local.items[self.local.active]);self.session=None;self.game=None;self.task=None;self.cancel=threading.Event();self.events=queue.Queue();self.update_busy=False;self.anim=None
        self.accent=QColor(str(self.settings.get("accent","#ff8450")));self.accent=self.accent if self.accent.isValid() else QColor("#ff8450");self.glow=60
        try:self.glow=max(0,min(100,int(self.settings.get("glow",60))))
        except (ValueError,TypeError):pass
        self.setWindowTitle("PVPSE • Ignite "+LAUNCHER_VERSION+" Preview");self.resize(1060,730);self.setMinimumSize(820,620)
        self.setWindowIcon(QIcon(flame_pixmap()));self.apply_accent()
        outer=QWidget();self.setCentralWidget(outer);layout=QHBoxLayout(outer);layout.setContentsMargins(13,13,13,13);layout.setSpacing(8)
        rail=QFrame();rail.setObjectName("rail");rail.setFixedWidth(205);nav=QVBoxLayout(rail);nav.setContentsMargins(15,18,15,15);nav.setSpacing(6)
        brand=QLabel();brand.setPixmap(flame_pixmap().scaled(58,58,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation));brand.setAlignment(Qt.AlignmentFlag.AlignCenter);nav.addWidget(brand)
        title=label("PVPSE  /  IGNITE","accent");title.setAlignment(Qt.AlignmentFlag.AlignCenter);nav.addWidget(title);nav.addSpacing(8)
        self.stack=QStackedWidget();self.navs=[]
        for i,name in enumerate(("Home","Performance","Accounts","Updates","HUD & Hub","Health")):
            b=self.button(name,lambda i=i:self.page(i),"nav");b.setCheckable(True);nav.addWidget(b);self.navs.append(b)
        self.language=QComboBox();self.language.addItems(["English","Nederlands","Français"]);self.language.setCurrentIndex({"en":0,"nl":1,"fr":2}.get(self.settings.get("language"),0));nav.addWidget(self.language)
        nav.addStretch();self.local_badge=label("Local: "+self.local.active,"accent",True);nav.addWidget(self.local_badge);self.account=label("Not signed in","muted",True);nav.addWidget(self.account);nav.addWidget(self.button("Game folder",self.open_folder));nav.addWidget(self.button("Project website",lambda:webbrowser.open(SITE)));nav.addWidget(label(LAUNCHER_VERSION+"  /  PREVIEW","muted"));layout.addWidget(rail)
        content=QWidget();col=QVBoxLayout(content);col.setContentsMargins(25,21,25,17);col.setSpacing(12)
        top=QHBoxLayout();top.addWidget(label("IGNITE DESKTOP","accent"));top.addStretch();top.addWidget(label("Minecraft "+MC_VERSION+"  •  Fabric","muted"));col.addLayout(top)
        col.addWidget(self.stack,1);self.status=label("Sign in to begin. Your game stays in a separate folder.","muted",True);col.addWidget(self.status)
        self.progress=QProgressBar();self.progress.setRange(0,100);self.progress.setTextVisible(False);self.progress.setValue(0);col.addWidget(self.progress);layout.addWidget(content,1)
        self.overview();self.performance();self.account_page();self.updates();self.hub();self.health();self.page(0,False);self.language.currentIndexChanged.connect(self.translate_ui);self.translate_ui();self.refresh()
        self.timer=QTimer(self);self.timer.timeout.connect(self.poll);self.timer.start(100)
        if not smoke: QTimer.singleShot(900,lambda:self.auto_check(False))
    def load(self):
        try:
            d=json.loads((self.root/"settings.json").read_text());return d if isinstance(d,dict) else {}
        except (OSError,ValueError):return {}
    def save(self):
        try:
            data={"client_id":self.client.text().strip(),"ram":int(self.ram.currentText()),"profile":self.profile.currentText(),"sound":self.sound.isChecked(),"motion":self.motion.isChecked(),"updates":self.auto.isChecked(),"client_auto_updates":self.client_auto.isChecked(),"accent":self.accent.name(),"glow":self.glow,"version":self.version.currentText(),"language":("en","nl","fr")[self.language.currentIndex()]}
            path=self.root/"settings.json";temp=path.with_suffix(".tmp");temp.write_text(json.dumps(data,indent=2));temp.replace(path)
            self.local.save(data)
        except (OSError,ValueError): self.status.setText("Preferences could not be saved.")
    def button(self,text,fn,kind=""):
        b=QPushButton(text);b.setObjectName(kind);b.clicked.connect(lambda checked=False:(self.click_sound(),fn()));return b
    def add_page(self):
        page=QWidget();l=QVBoxLayout(page);l.setContentsMargins(0,0,0,0);l.setSpacing(12);scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(page);self.stack.addWidget(scroll);return l
    def overview(self):
        l=self.add_page();hero,h=panel("hero",GlowHero(lambda:getattr(self,"motion",None) is not None and self.motion.isChecked(),lambda:(self.accent.name(),self.glow/100)));h.addWidget(label("PVPSE  /  SEASON IGNITE","accent"));h.addWidget(label("Ready to ignite?","headline"));h.addWidget(label("One launcher. Your licensed Minecraft Java setup.","muted",True));h.addSpacing(13)
        self.version=QComboBox();self.version.addItems([MC_VERSION+" • PVPSE"]+[v+" • Vanilla" for v in VANILLA_VERSIONS]);self.version.setCurrentText(self.settings.get("version",MC_VERSION+" • PVPSE"));h.addWidget(self.version);self.version.currentTextChanged.connect(lambda _:self.refresh())
        self.playbtn=self.button("▶   PLAY PVPSE",self.play,"primary");self.installbtn=self.button("Install / Repair",self.install);h.addLayout(row(self.playbtn,self.installbtn));l.addWidget(hero)
        a,al=panel();al.addWidget(label("CLIENT","accent"));al.addWidget(label(PVPSE_VERSION,"metric"));al.addWidget(label("Fabric edition • verified packages","muted",True))
        b,bl=panel();bl.addWidget(label("ACTIVE PROFILE","accent"));self.profile_summary=label("Balanced","metric");bl.addWidget(self.profile_summary);self.memory_summary=label("4 GB memory","muted");bl.addWidget(self.memory_summary)
        l.addLayout(row(a,b));mascot,ml=panel();mh=QHBoxLayout();sprite=QLabel();sprite.setPixmap(mascot_pixmap().scaled(64,64,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.FastTransformation));mh.addWidget(sprite);tips=QVBoxLayout();tips.addWidget(label("Ember guide","title"));self.ember_tip=label("All named performance presets keep VSync off.","muted",True);tips.addWidget(self.ember_tip);mh.addLayout(tips,1);mh.addWidget(self.button("Next tip",self.next_ember_tip));ml.addLayout(mh);l.addWidget(mascot);self.ember_index=0;c,cl=panel();cl.addWidget(label("Installation status","title"));self.install_state=label("Not checked","muted",True);cl.addWidget(self.install_state);cl.addLayout(row(self.button("Manage profiles & account",lambda:self.page(2)),self.button("HUD studio & news",lambda:self.page(4))));l.addWidget(c);l.addStretch()
    def next_ember_tip(self):
        tips=("All named performance presets keep VSync off.","Compare real FPS in the in-game frame benchmark.","Review optional mods in Health before starting Minecraft.","Use a local profile to keep your preferences separate.")
        self.ember_index=(self.ember_index+1)%len(tips);self.ember_tip.setText(tips[self.ember_index])
    def performance(self):
        l=self.add_page();l.addWidget(label("Performance","headline"));l.addWidget(label("Choose actual Minecraft settings, not simulated FPS numbers.","muted",True));p,pl=panel()
        pl.addWidget(label("Game profile","title"));self.profile=QComboBox();self.profile.addItems([*PROFILES,"Custom"]);v=self.settings.get("profile","Balanced");self.profile.setCurrentText(v if v in (*PROFILES,"Custom") else "Balanced");pl.addWidget(self.profile)
        pl.addLayout(row(self.button("Performance",lambda:self.profile.setCurrentText("Turbo")),self.button("Balanced",lambda:self.profile.setCurrentText("Balanced")),self.button("Visual",lambda:self.profile.setCurrentText("Visual"))));self.profile_quality=label("","accent",True);pl.addWidget(self.profile_quality)
        self.details=label("","muted",True);pl.addWidget(self.details);self.restore_btn=self.button("Restore managed video settings",self.restore_video);pl.addWidget(self.restore_btn);pl.addWidget(label("Memory allocation (GB)","title"));self.hardware_info=detect_hardware();self.ram=QComboBox();self.ram.addItems(["2","3","4","6","8"]);v=str(self.settings.get("ram",4));self.ram.setCurrentText(v if v in ["2","3","4","6","8"] else "4");pl.addWidget(self.ram);self.ram_warning=label("","accent",True);pl.addWidget(self.ram_warning);pl.addWidget(label("Use an amount appropriate for your Mac or PC. Presets apply to the dedicated game options after Minecraft creates them. Custom leaves settings unchanged.","muted",True));l.addWidget(p)
        hardware=self.hardware_info;hp,hl=panel();hl.addWidget(label("Detected hardware","title"));hl.addWidget(label(f"{hardware['system']} · {hardware['native_architecture']} · {hardware['cores']} logical cores · RAM: {hardware['ram_gb'] or 'unknown'} GB","muted",True));hl.addWidget(self.button(f"Use recommended RAM ({hardware['recommended']} GB)",lambda:self.ram.setCurrentText(str(hardware["recommended"]))));hl.addWidget(label("FPS benchmark: open PVPSE performance settings inside a loaded world.","muted",True));self.device_info=label("Processor and graphics models not checked.","muted",True);self.device_info.setTextFormat(Qt.TextFormat.PlainText);hl.addWidget(self.device_info);self.device_btn=self.button("Detect CPU and GPU",lambda:self.worker("hardware",detect_device_models));hl.addLayout(row(self.device_btn,self.button("Open FPS analysis",lambda:webbrowser.open(SITE+"/#benchmark-lab"))));l.addWidget(hp)
        fx,fl=panel();fl.addWidget(label("Experience","title"));self.sound=QCheckBox("Interface sounds");self.sound.setChecked(bool(self.settings.get("sound",False)));self.motion=QCheckBox("Smooth page transitions and mouse glow");self.motion.setChecked(bool(self.settings.get("motion",True)));fl.addWidget(self.sound);fl.addWidget(self.motion);fl.addWidget(self.button("Choose accent color",self.pick_accent));fl.addWidget(label("Glow intensity","title"));gs=QSlider(Qt.Orientation.Horizontal);gs.setRange(0,100);gs.setValue(self.glow);gs.valueChanged.connect(self.change_glow);fl.addWidget(gs);fl.addWidget(self.button("Test sound",lambda:self.click_sound(True)));l.addWidget(fx);l.addStretch()
        self.profile.currentTextChanged.connect(self.profile_changed);self.ram.currentTextChanged.connect(self.profile_changed);self.profile_changed()
    def tr_ui(self,text):
        idx=self.language.currentIndex() if hasattr(self,"language") else 0
        return TRANSLATIONS.get(text,[text,text])[idx-1] if idx else text
    def translate_ui(self,*_):
        for w in self.findChildren(QWidget):
            if isinstance(w,(QLabel,QPushButton,QCheckBox)):
                source=w.property("englishText")
                if source is None and w.text() in TRANSLATIONS:source=w.text();w.setProperty("englishText",source)
                if source is not None:w.setText(self.tr_ui(source))
        if hasattr(self,"profile_quality"):self.profile_changed()
        self.refresh()
    def apply_accent(self):
        color=self.accent.name();self.setStyleSheet(STYLE.replace("#ff9158",color).replace("#ff925e",color).replace("#ffad7a",color).replace("#ff7948",color).replace("#ff5b43",color))
    def pick_accent(self):
        color=QColorDialog.getColor(self.accent,self,"PVPSE accent")
        if color.isValid():self.accent=color;self.apply_accent()
    def change_glow(self,value):self.glow=value
    def restore_video(self):
        try:
            changed=restore_profile(self.root);self.profile.setCurrentText("Custom");self.status.setText("Managed settings restored; manual edits preserved." if changed else "No managed settings to restore.")
        except (OSError,ValueError,LauncherError) as e:self.status.setText(str(e))
    def profile_changed(self,*_):
        self.ram_warning.setText(memory_warning(int(self.ram.currentText()),self.hardware_info["ram_gb"]) or "")
        self.ram_warning.setVisible(bool(self.ram_warning.text()))
        v=self.profile.currentText();self.profile_quality.setText(self.tr_ui({"Turbo":"Performance: minimal effects, maximum headroom.","Balanced":"Balanced: good lighting with fewer effects.","Visual":"Visual: richer lighting, particles, clouds and transparency."}.get(v,"Choose your own level of detail.")));self.profile_summary.setText(v);self.memory_summary.setText(self.ram.currentText()+" GB memory");p=PROFILES.get(v);self.details.setText(f"Render {p['renderDistance']} chunks • simulation {p['simulationDistance']} • cap {p['maxFps']} FPS (not measured) • VSync {p['enableVsync']}" if p else "Keep your in-game settings.")
    def account_page(self):
        l=self.add_page();l.addWidget(label("Profiles & account","headline"));local,ll=panel();ll.addWidget(label("Local profiles • offline","title"));ll.addWidget(label("Save separate launcher settings without an internet connection. These profiles are not Minecraft accounts and do not grant game access.","muted",True));self.local_combo=QComboBox();self.local_combo.addItems(list(self.local.items));self.local_combo.setCurrentText(self.local.active);self.local_combo.currentTextChanged.connect(self.switch_local);self.add_local_btn=self.button("Add local profile",self.add_local);ll.addLayout(row(self.local_combo,self.add_local_btn));ll.addWidget(label("Profile workshop","title"));self.import_btn=self.button("Import profile",self.import_local);self.export_btn=self.button("Export profile",self.export_local);self.rename_btn=self.button("Rename profile",self.rename_local);self.remove_btn=self.button("Remove profile",self.remove_local);ll.addLayout(row(self.import_btn,self.export_btn));ll.addLayout(row(self.rename_btn,self.remove_btn));ll.addWidget(self.button("Open web profile builder",lambda:webbrowser.open(SITE+"/profiles.html")));l.addWidget(local);p,pl=panel();pl.addWidget(label("Secure browser sign-in","title"));pl.addWidget(label("Sign in directly with Microsoft. A licensed Java account and an approved PVPSE public app ID are required. No password or secret is entered here.","muted",True))
        self.client=QLineEdit(str(self.settings.get("client_id","")));self.client.setPlaceholderText("Approved PVPSE application (client) ID");pl.addWidget(self.client);self.loginbtn=self.button("Open Microsoft sign-in",self.login,"primary");self.cancelbtn=self.button("Cancel sign-in",self.cancel.set);self.logoutbtn=self.button("Sign out",self.logout);pl.addWidget(self.loginbtn);pl.addLayout(row(self.cancelbtn,self.logoutbtn));l.addWidget(p);l.addStretch()
    def current_prefs(self):
        return {"ram":int(self.ram.currentText()),"profile":self.profile.currentText(),"sound":self.sound.isChecked(),"motion":self.motion.isChecked()}
    def switch_local(self,name):
        try:
            data=self.local.switch(name,self.current_prefs())
            self.profile.setCurrentText(data["profile"]);self.ram.setCurrentText(str(data["ram"]));self.sound.setChecked(data["sound"]);self.motion.setChecked(data["motion"])
            self.local_badge.setText("Local: "+name)
            self.save();self.status.setText("Local profile selected. Microsoft sign-in is separate.")
        except (ValueError,OSError) as exc:self.status.setText(str(exc))
    def add_local(self):
        name,ok=QInputDialog.getText(self,"New local profile","Profile name (settings only):")
        if not ok:return
        try:
            self.local.items[self.local.active]=self.current_prefs()
            name=self.local.add(name)
            self.local_combo.addItem(name);self.local_combo.setCurrentText(name)
        except ValueError as exc:self.status.setText(str(exc))
    def sync_profiles(self,name):
        self.local_combo.blockSignals(True)
        self.local_combo.clear();self.local_combo.addItems(list(self.local.items));self.local_combo.setCurrentText(self.local.active)
        self.local_combo.blockSignals(False)
        if name!=self.local.active:self.local_combo.setCurrentText(name)
        else:self.local_badge.setText("Local: "+name);self.save()
        self.refresh()
    def import_local(self):
        path,_=QFileDialog.getOpenFileName(self,"Import PVPSE profile","","PVPSE profile (*.json)")
        if not path:return
        try:
            self.local.items[self.local.active]=self.current_prefs()
            with open(path,"rb") as f:raw=f.read(MAX_PROFILE_BYTES+1)
            if len(raw)>MAX_PROFILE_BYTES:raise ValueError("Profile file is too large.")
            name=import_profile(self.local,raw.decode("utf-8"));self.sync_profiles(name)
            self.status.setText("Imported local preferences: "+name)
        except (OSError,ValueError,UnicodeError) as e:self.status.setText(str(e) if isinstance(e,ValueError) else "Profile could not be read.")
    def export_local(self):
        default=self.local.active+".pvpse-profile.json"
        path,_=QFileDialog.getSaveFileName(self,"Export PVPSE profile",default,"PVPSE profile (*.json)")
        if not path:return
        try:
            dest=Path(path)
            if dest.is_symlink():raise OSError("Unexpected file link.")
            dest.write_text(json.dumps(portable_profile(self.local.active,self.current_prefs()),indent=2),encoding="utf-8")
            self.status.setText("Exported settings only. No account data.")
        except (OSError,ValueError):self.status.setText("Profile export failed.")
    def rename_local(self):
        from local_profiles import clean_name, DEFAULT
        old=self.local.active
        if old==DEFAULT:return
        name,ok=QInputDialog.getText(self,"Rename profile","New name:",text=old)
        if not ok:return
        try:
            name=clean_name(name)
            if name.casefold() in {n.casefold() for n in self.local.items if n!=old}:raise ValueError("A local profile with this name already exists.")
            values=self.current_prefs();self.local.items.pop(old);self.local.items[name]=values;self.local.active=name;self.sync_profiles(name)
        except ValueError as exc:self.status.setText(str(exc))
    def remove_local(self):
        from local_profiles import DEFAULT
        name=self.local.active
        if name==DEFAULT:return
        if QMessageBox.question(self,"PVPSE","Remove local preferences for "+name+"? No worlds or accounts will be removed.")!=QMessageBox.StandardButton.Yes:return
        self.switch_local(DEFAULT);self.local.items.pop(name,None);self.sync_profiles(DEFAULT)
    def health(self):
        l=self.add_page();l.addWidget(label("Local health check","headline"));l.addWidget(label("Read-only checks. Nothing is uploaded or changed.","muted",True))
        p,pl=panel();self.health_summary=label("Run diagnostics to see your hardware, installation and mod metadata.","muted",True);pl.addWidget(self.health_summary)
        self.health_btn=self.button("Refresh diagnostics",self.run_health,"primary");pl.addWidget(self.health_btn);self.report_box=QPlainTextEdit();self.report_box.setReadOnly(True);self.report_box.setMinimumHeight(220);pl.addWidget(self.report_box)
        pl.addWidget(self.button("Copy report",lambda:QApplication.clipboard().setText(self.report_box.toPlainText())));l.addWidget(p)
        mods,ml=panel();ml.addWidget(label("Local mod library","title"));ml.addWidget(label("Manage existing optional mods. Required PVPSE/Fabric and unknown packages stay protected. No files are downloaded.","muted",True));self.mods_combo=QComboBox();self.mods_combo.currentIndexChanged.connect(lambda _:self.update_mod_controls());ml.addWidget(self.mods_combo);self.mods_refresh=self.button("Refresh mods",self.refresh_mod_library);self.mods_toggle=self.button("Enable / disable selected",self.toggle_selected_mod);ml.addLayout(row(self.mods_refresh,self.mods_toggle));self.mods_status=label("Refresh to scan the isolated mod folder.","muted",True);ml.addWidget(self.mods_status);l.addWidget(mods);l.addStretch()
    def update_mod_controls(self):
        if not hasattr(self,"mods_toggle"):return
        data=self.mods_combo.currentData()
        idle=not self.task and not (self.game is not None and self.game.poll() is None)
        self.mods_toggle.setEnabled(bool(idle and data and not data[2]))
    def refresh_mod_library(self):
        self.worker("mods",lambda:list_mods(self.root))
    def toggle_selected_mod(self):
        data=self.mods_combo.currentData()
        if not data or data[2] or self.task or (self.game is not None and self.game.poll() is None):return
        if QMessageBox.question(self,"PVPSE",("Disable " if data[1] else "Enable ")+data[0]+"?")!=QMessageBox.StandardButton.Yes:return
        def change():
            toggle_mod(self.root,data[0]);return list_mods(self.root)
        self.worker("mods",change)
    def show_mod_library(self,items):
        self.mods_combo.clear()
        for name,enabled,protected in items:
            self.mods_combo.addItem(("ON · " if enabled else "OFF · ")+name+(" · protected" if protected else ""),(name,enabled,protected))
        self.mods_status.setText(str(len(items))+" local packages (maximum 300).")
        self.update_mod_controls()
    def run_health(self):
        if self.task:return
        def check():
            disk=shutil.disk_usage(self.root)
            verified=installed_version(self.root) is not None
            return ("Verified game installation: "+("yes" if verified else "not detected")+"\nAvailable disk space: "+str(round(disk.free/1024**3,1))+" GB\n"+diagnostic_report(self.root))
        self.worker("health",check)
    def updates(self):
        l=self.add_page();l.addWidget(label("Updates","headline"));p,pl=panel();pl.addWidget(label("Launcher "+LAUNCHER_VERSION,"title"));self.auto=QCheckBox("Automatically check for launcher releases on startup");self.auto.setChecked(bool(self.settings.get("updates",True)));pl.addWidget(self.auto);self.client_auto=QCheckBox("Automatically install compatible PVPSE patches");self.client_auto.setChecked(bool(self.settings.get("client_auto_updates",False)));pl.addWidget(self.client_auto);self.update_label=label("No update check yet.","muted",True);pl.addWidget(self.update_label);self.checkbtn=self.button("Check for updates",self.auto_check);pl.addWidget(self.checkbtn);pl.addWidget(self.button("Official releases",lambda:webbrowser.open(RELEASE_PAGE)));pl.addWidget(label("Preview updates are downloaded manually from official releases. Unsigned executables are never installed automatically. Optional client patch updates use official release SHA-256 and exact Minecraft/Fabric metadata.","muted",True));pl.addWidget(self.button("Back up profiles",self.backup_settings));pl.addWidget(self.button("Copy diagnostics",self.copy_diagnostics));l.addWidget(p);l.addStretch()
    def backup_settings(self):
        try:
            self.save()
            dest=backup_preferences(self.root)
            self.status.setText("Profile backup saved: "+dest.name)
        except (OSError,ValueError):
            self.status.setText("Profile backup failed. Check folder permissions.")
    def copy_diagnostics(self):
        try:
            QApplication.clipboard().setText(diagnostic_report(self.root))
            self.status.setText("Local diagnostics copied. No credentials or raw crash text included.")
        except (OSError,ValueError):
            self.status.setText("Diagnostics unavailable.")
    def hub(self):
        l=self.add_page();l.addWidget(label("HUD & community","headline"))
        l.addWidget(label("Explore HUD styles, client features and support from the launcher.","muted",True))
        p,pl=panel();pl.addWidget(label("HUD studio","title"));pl.addWidget(label("Illustrative preview only. Your actual in-game HUD is edited in Minecraft: PVPSE → HUD editor.","muted",True))
        self.hud_theme=QComboBox();self.hud_theme.addItems(["Ignite","Frost","Classic"]);pl.addWidget(self.hud_theme)
        self.hud_cards={};self.hud_switches=[]
        grid=QGridLayout();grid.setSpacing(10)
        toggles=QGridLayout();toggles.setSpacing(7)
        for i,(name,value) in enumerate((("FPS","— FPS"),("CPS","— CPS"),("Armor","— %"),("Ping","— ms"),("Keystrokes","W  A  S  D"))):
            f,fl=panel();fl.setContentsMargins(14,12,14,12);fl.addWidget(label(name,"muted"));metric=label(value,"title");fl.addWidget(metric);self.hud_cards[name]=(f,metric);grid.addWidget(f,i//2,i%2)
            check=QCheckBox(name);check.setChecked(True);check.toggled.connect(f.setVisible);toggles.addWidget(check,i//2,i%2);self.hud_switches.append(check)
        pl.addLayout(grid);pl.addLayout(toggles);self.hud_theme.currentTextChanged.connect(self.hud_palette);self.hud_palette("Ignite")
        pl.addWidget(self.button("Reset HUD preview",self.reset_hud_preview));l.addWidget(p)
        n,nl=panel();nl.addWidget(label("PVPSE client hub","title"));nl.addWidget(label("Read the same feature guide, changelog, downloads and support pages available on the website.","muted",True))
        for title,path in (("Open interactive HUD Studio","community.html"),("Explore features","features.html"),("Client downloads","downloads.html"),("Release notes","changelog.html"),("Help & support","support.html")):
            nl.addWidget(self.button(title,lambda path=path:webbrowser.open(SITE+"/"+path)))
        l.addWidget(n);l.addStretch()
    def hud_palette(self,name):
        palette={"Ignite":("#ffad7a","#392733"),"Frost":("#9ee5ff","#253745"),"Classic":("#adf1b0","#263d36")}
        accent,bg=palette.get(name,palette["Ignite"])
        for f,metric in self.hud_cards.values():
            f.setStyleSheet("QFrame#panel{background:"+bg+";border:1px solid "+accent+";border-radius:20px;}")
            metric.setStyleSheet("color:"+accent+";font-weight:800;")
    def reset_hud_preview(self):
        self.hud_theme.setCurrentText("Ignite")
        for check in self.hud_switches:check.setChecked(True)
    def page(self,i,animate=True):
        if self.anim:
            self.anim.stop()
            effect=self.stack.currentWidget().graphicsEffect()
            if effect:effect.setOpacity(1.0)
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
        self.task=name;self.cancel.clear();self.progress.setRange(0,0);self.refresh()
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
        if not self.session:self.page(2);return
        version=self.version.currentText().split(" ")[0]
        if version in VANILLA_VERSIONS:self.worker("install",lambda:install_vanilla(self.root,version,self.status_event,self.progress_event))
        else:
            auto=self.client_auto.isChecked()
            self.worker("install",lambda:install_client(self.root,self.status_event,self.progress_event,package=select_client_package(self.root,auto,self.status_event)))
    def play(self):
        if not self.session:self.page(2);return
        self.save();session=self.session;ram=int(self.ram.currentText());profile=self.profile.currentText();version=self.version.currentText().split(" ")[0];auto=self.client_auto.isChecked()
        def work():
            if version in VANILLA_VERSIONS:return launch_vanilla(self.root,version,session,ram,self.status_event,self.progress_event)
            package=select_client_package(self.root,auto,self.status_event)
            if installed_version(self.root,package=package) is None:
                try:install_client(self.root,self.status_event,self.progress_event,package=package)
                except LauncherError:
                    fallback=select_client_package(self.root,False,self.status_event)
                    if fallback==package or installed_version(self.root,package=fallback) is None:raise
                    package=fallback;self.status_event("Update unavailable; launching the previously verified client.")
            apply_profile(self.root,profile)
            return launch_game(self.root,session,ram,self.status_event,package=package)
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
        self.playbtn.setEnabled(idle);self.installbtn.setEnabled(idle);self.loginbtn.setEnabled(idle and not self.session);self.logoutbtn.setEnabled(idle and bool(self.session));self.cancelbtn.setEnabled(self.task=="login");self.client.setEnabled(idle and not self.session);self.profile.setEnabled(idle);self.restore_btn.setEnabled(idle);self.ram.setEnabled(idle);self.local_combo.setEnabled(idle);self.add_local_btn.setEnabled(idle)
        self.version.setEnabled(idle);self.import_btn.setEnabled(idle);self.export_btn.setEnabled(idle);self.rename_btn.setEnabled(idle and self.local.active!="Default");self.remove_btn.setEnabled(idle and self.local.active!="Default");self.health_btn.setEnabled(idle);self.device_btn.setEnabled(idle);self.mods_refresh.setEnabled(idle);self.mods_combo.setEnabled(idle);self.update_mod_controls()
        play=("▶   PLAY PVPSE" if self.version.currentText().startswith(MC_VERSION) else "▶   PLAY VANILLA") if self.session else "SIGN IN TO PLAY"
        self.playbtn.setProperty("englishText",play);self.playbtn.setText(self.tr_ui(play))
    def poll(self):
        while True:
            try:m=self.events.get_nowait()
            except queue.Empty:break
            if m[0]=="status":self.status.setText(m[1])
            elif m[0]=="progress":self.progress.setRange(0,100);self.progress.setValue(m[1])
            elif m[0]=="update":
                self.update_busy=False;self.checkbtn.setEnabled(True);self.update_label.setText("Update available: "+m[1]+". Open official releases." if m[1] else "No newer stable launcher release found." if m[2] else "Update check unavailable. Try again.")
            elif m[0] in ("done","error"):
                self.task=None;name=m[1];self.progress.setRange(0,100);self.progress.setValue(100 if m[0]=="done" else 0)
                if m[0]=="error":self.status.setText(m[2])
                elif name=="login":self.session=m[2];self.account.setText("Signed in: "+self.session.name);self.status.setText("Licensed Minecraft profile verified.");self.page(0)
                elif name=="install":self.install_state.setText("Installed • verified");self.status.setText("Ready to play.")
                elif name=="mods":self.show_mod_library(m[2]);self.status.setText("Local mod library refreshed.")
                elif name=="hardware":
                    models=m[2];self.device_info.setText("CPU: "+(models.get("cpu") or self.tr_ui("Unavailable"))+"\nGPU: "+(", ".join(models.get("gpus",[])) or self.tr_ui("Unavailable")));self.status.setText(self.tr_ui("Local hardware scan completed."))
                elif name=="health":self.report_box.setPlainText(m[2]);self.health_summary.setText("Local checks completed.");self.status.setText("Diagnostics ready.")
                elif name=="play":self.game,self.session=m[2];self.install_state.setText("Minecraft running");self.status.setText("Minecraft launched.")
                self.refresh()
        if self.game is not None and self.game.poll() is not None:
            code=self.game.returncode;self.game=None;self.install_state.setText("Installed");self.status.setText("Minecraft closed." if code==0 else f"Minecraft exited with code {code}. See game logs.");self.refresh()
    def open_folder(self):
        version=self.version.currentText().split(" ")[0]
        path=self.root/"vanilla"/version/"game" if version in VANILLA_VERSIONS else self.root/"game"
        try:
            path.mkdir(parents=True,exist_ok=True)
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
    smoke_dir=tempfile.TemporaryDirectory() if smoke else None
    if smoke_dir: ROOT=Path(smoke_dir.name)
    app=QApplication(sys.argv);window=Launcher(smoke)
    if not smoke and window.motion.isChecked():
        splash=QSplashScreen(flame_pixmap().scaled(260,260,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation));splash.setWindowOpacity(.0);splash.show()
        intro=QPropertyAnimation(splash,b"windowOpacity");intro.setDuration(650);intro.setStartValue(.0);intro.setEndValue(1.0);intro.setEasingCurve(QEasingCurve.Type.OutCubic);intro.start()
        QTimer.singleShot(800,lambda:(window.show(),splash.finish(window)))
    else:window.show()
    if smoke:
        window.next_ember_tip();window.page(1,False);assert window.ram_warning is not None;window.page(5,False);assert window.health_btn.isEnabled();window.show_mod_library([]);assert not window.mods_toggle.isEnabled();window.page(2,False);assert window.import_btn.isEnabled();window.page(4,False);window.hud_theme.setCurrentText("Frost");window.hud_switches[0].setChecked(False);window.reset_hud_preview()
        QTimer.singleShot(350,app.quit)
    code=app.exec()
    if smoke_dir:smoke_dir.cleanup()
    sys.exit(code)

