'use strict';
const {app,BrowserWindow,ipcMain,dialog,shell}=require('electron');
const path=require('node:path'),fs=require('node:fs/promises'),{pathToFileURL}=require('node:url'),{spawn}=require('node:child_process');
const core=require('./core.cjs'),catalog=require('../catalog.json');
let win,root='',busy=false,settings={motion:true,sounds:false};
const homeFile=path.join(__dirname,'../ui/index.html'),homeURL=pathToFileURL(homeFile).href;
const pages={website:'https://pvpse-client-downloads.superielvooryt.chatgpt.site',fabric:'https://fabricmc.net/use/installer/',minecraft:'https://www.minecraft.net/download'};
function check(e){if(e.sender!==win.webContents||e.senderFrame?.url!==homeURL)throw Error('Onbekende afzender.');}
function handle(name,fn){ipcMain.handle(name,async(e,...args)=>{check(e);try{return {ok:true,value:await fn(...args)};}catch(x){return {ok:false,error:x.message};}});}
async function save(){await fs.writeFile(path.join(app.getPath('userData'),'settings.json'),JSON.stringify({root,settings}),{mode:0o600});}
async function main(){
 try{const p=JSON.parse(await fs.readFile(path.join(app.getPath('userData'),'settings.json'),'utf8'));if(typeof p.root==='string')root=p.root;if(p.settings)settings={motion:p.settings.motion!==false,sounds:p.settings.sounds===true};}catch{}
 win=new BrowserWindow({width:1180,height:800,minWidth:920,minHeight:660,backgroundColor:'#17120f',title:'PVPSE',autoHideMenuBar:true,icon:path.join(__dirname,'../ui/icon.png'),show:false,webPreferences:{preload:path.join(__dirname,'preload.cjs'),contextIsolation:true,nodeIntegration:false,sandbox:true,webSecurity:true}});
 win.webContents.setWindowOpenHandler(()=>({action:'deny'}));win.webContents.on('will-navigate',e=>e.preventDefault());win.webContents.session.setPermissionRequestHandler((webContents,permission,callback)=>callback(false));
 handle('state',async()=>({root,settings,catalog:catalog.map(({url,sha512,...m})=>m),version:app.getVersion(),platform:process.platform}));
 handle('choose',async()=>{if(busy)throw Error('Wacht tot de installatie klaar is.');const result=await dialog.showOpenDialog(win,{title:'Kies je Minecraft-instantiemap',properties:['openDirectory']});if(result.canceled)return root;root=await core.validateRoot(result.filePaths[0]);await save();return root;});
 handle('scan',async()=>root?await core.inspect(root):[]);
 handle('install',async selected=>{if(busy)throw Error('Installatie loopt al.');if(!root)throw Error('Kies eerst je Minecraft-map.');const confirmation=await dialog.showMessageBox(win,{type:'question',buttons:['Annuleren','Installeren'],defaultId:0,cancelId:0,title:'PVPSE installeren',message:'Is Minecraft gesloten?',detail:'Installeer PVPSE, Fabric API en de gekozen mods in:\n'+root+'\n\nBestaande bestanden worden niet overschreven. Minecraft en Fabric Loader moeten al geïnstalleerd zijn.'});if(confirmation.response!==1)return {canceled:true};busy=true;try{return await core.install({root,selected,catalog,payload:app.isPackaged?path.join(process.resourcesPath,'payload'):path.join(__dirname,'../payload'),onProgress:p=>win.webContents.send('progress',p)});}finally{busy=false;}});
 handle('folder',async()=>{if(!root)throw Error('Kies eerst een instantie.');await core.validateRoot(root);const err=await shell.openPath(root);if(err)throw Error(err);});
 handle('page',async name=>{if(!Object.hasOwn(pages,name))throw Error('Onbekende pagina.');await shell.openExternal(pages[name]);});
 handle('settings',async patch=>{if(!patch||typeof patch!=='object')throw Error('Ongeldige instellingen.');for(const key of ['motion','sounds'])if(typeof patch[key]==='boolean')settings[key]=patch[key];await save();return settings;});
 handle('java',async()=>await new Promise(resolve=>{let output='',done=false;const finish=value=>{if(done)return;done=true;clearTimeout(timer);resolve(value);};const child=spawn('java',['-version'],{windowsHide:true,shell:false});const timer=setTimeout(()=>{child.kill();finish('Java-controle duurde te lang.');},5000);child.stdout.on('data',d=>output+=d.toString());child.stderr.on('data',d=>output+=d.toString());child.on('error',()=>finish('Java niet gevonden in PATH. Minecraft heeft Java 25 nodig; je launcher kan een eigen runtime gebruiken.'));child.on('close',()=>finish(output.split('\n')[0]||'Java-versie onbekend.'));}));
 win.on('close',e=>{if(busy){e.preventDefault();dialog.showMessageBox(win,{message:'Wacht tot de installatie klaar is.'});}});win.once('ready-to-show',()=>win.show());await win.loadFile(homeFile);
}
app.whenReady().then(main);app.on('window-all-closed',()=>app.quit());
