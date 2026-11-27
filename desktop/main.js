const {app, BrowserWindow, Menu, shell} = require('electron');
const path = require('path');
const {listen} = require('./server');

const NAME = 'پنل مدیریت اتحادیه عطار';
const PORT = 47831; // پورت ثابت تا اطلاعات (مثل اتصال گیت‌هاب) بین اجراها بماند
let win;

if (!app.requestSingleInstanceLock()) app.quit();
app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });

async function createWindow() {
  const root = path.join(__dirname, 'app');
  let port;
  try { port = await listen(root, PORT); } catch (e) { port = await listen(root, 0); }
  const origin = `http://localhost:${port}`;
  Menu.setApplicationMenu(null);
  win = new BrowserWindow({
    width: 1440, height: 900, minWidth: 1000, minHeight: 640,
    title: NAME, autoHideMenuBar: true, backgroundColor: '#f1f5f9',
    webPreferences: {spellcheck: false}
  });
  win.setMenuBarVisibility(false);
  win.webContents.setWindowOpenHandler(({url}) => {
    if (/^(https?:|mailto:|tel:)/i.test(url)) shell.openExternal(url);
    return {action: 'deny'};
  });
  win.webContents.on('will-navigate', (e, url) => {
    if (!url.startsWith(origin)) { e.preventDefault(); if (/^https?:/i.test(url)) shell.openExternal(url); }
  });
  win.loadURL(origin + '/');
}

app.whenReady().then(createWindow);
app.on('window-all-closed', () => app.quit());
