#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import shutil
import subprocess
import urllib.request
import urllib.parse
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

# ==========================================================
# إعدادات السكربت والبورت (روابط الأدوات والخدمات)
# ==========================================================
PORT = 8585
OSCAM_SCRIPT_URL = "https://raw.githubusercontent.com/KhaledAli65/emu/main/install_oscam.sh"
NCAM_SCRIPT_URL  = "https://raw.githubusercontent.com/KhaledAli65/emu/main/install_ncam.sh"

TOOLS_URLS = {
    "channels": "https://github.com/KhaledAli65/Channels/releases/download/Toolscript/TOOL-Khaled_Channels_fullsat.sh",
    "picon_ext": "https://github.com/KhaledAli65/Channels/releases/download/Toolscript/TOOL-KhaledAli_picon_pro.sh",
    "picon_int": "https://github.com/KhaledAli65/Channels/releases/download/Toolscript/TOOL-KhaledSNP_internal.sh",
    "epg": "https://github.com/KhaledAli65/Channels/releases/download/Toolscript/TOOL-KhaledEpg.sh",
}

# مسار حفظ الاسكرين شوت الكامل (قوائم + صورة القناة)
SCREENSHOT_DIR = "/media/hdd/screen_shots"

# مسارات ملفات الإعدادات
PATH_CCCAM_ETC    = "/etc/CCcam.cfg"
PATH_CCCAM_TUXBOX = "/etc/tuxbox/config/CCcam.cfg"
PATH_NCAM_SERVER  = "/etc/tuxbox/config/ncam.server"
PATH_OSCAM_SERVER = "/etc/tuxbox/config/oscam.server"

# تتبع المسار الحالي للتيرمنال داخل الجلسة
CURRENT_CWD = "/home/root" if os.path.exists("/home/root") else "/"

# أكواد أزرار Enigma2 RC القياسية (OpenWebIf / rcinput)
RC_CODES = {
    "POWER": 116,
    "MENU": 139,
    "INFO": 358,
    "EPG": 365,
    "EXIT": 174,
    "UP": 103,
    "DOWN": 108,
    "LEFT": 105,
    "RIGHT": 106,
    "OK": 352,
    "CH_UP": 402,
    "CH_DOWN": 403,
    "VOL_UP": 115,
    "VOL_DOWN": 114,
    "MUTE": 113,
    "RED": 398,
    "GREEN": 399,
    "YELLOW": 400,
    "BLUE": 401,
    "PLAYPAUSE": 164,
    "STOP": 128,
    "RECORD": 167,
    "REWIND": 168,
    "FASTFORWARD": 208,
    "0": 11,
    "1": 2,
    "2": 3,
    "3": 4,
    "4": 5,
    "5": 6,
    "6": 7,
    "7": 8,
    "8": 9,
    "9": 10,
}
# ==========================================================

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Cloud&amp;more - خدمات متكاملة</title>
<style>
  :root {
    --bg-dark: #0f172a;
    --card-bg: #1e293b;
    --card-border: #334155;
    --text-main: #f8fafc;
    --text-muted: #94a3b8;
    --primary: #3b82f6;
    --primary-hover: #2563eb;
    --success: #10b981;
    --success-hover: #059669;
    --purple: #8b5cf6;
    --purple-hover: #7c3aed;
    --amber: #f59e0b;
    --amber-hover: #d97706;
    --danger: #ef4444;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }

  body {
    background: radial-gradient(circle at top right, #1e1b4b, var(--bg-dark) 60%);
    color: var(--text-main);
    min-height: 100vh;
    padding: 25px 15px;
  }

  .container {
    max-width: 940px;
    margin: 0 auto;
  }

  .header {
    text-align: center;
    margin-bottom: 30px;
    padding: 25px;
    background: rgba(30, 41, 59, 0.7);
    border: 1px solid var(--card-border);
    border-radius: 18px;
    backdrop-filter: blur(10px);
    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
  }

  .header h1 {
    font-size: 2rem;
    background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
    direction: ltr;
  }

  .header p { color: var(--text-muted); font-size: 1rem; font-weight: 600; }

  .card {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 22px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.25);
  }

  .card-title {
    font-size: 1.2rem;
    font-weight: 700;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    gap: 10px;
    color: #e2e8f0;
    border-bottom: 1px solid var(--card-border);
    padding-bottom: 12px;
  }

  .emu-grid, .tools-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 14px;
  }

  .btn {
    border: none;
    border-radius: 12px;
    padding: 14px 18px;
    font-size: 0.98rem;
    font-weight: 600;
    color: #fff;
    cursor: pointer;
    transition: all 0.2s ease;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
  }

  .btn:hover { transform: translateY(-2px); filter: brightness(1.1); }
  .btn:active { transform: translateY(0); }
  .btn:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }

  .btn-oscam   { background: linear-gradient(135deg, #2563eb, #1d4ed8); }
  .btn-ncam    { background: linear-gradient(135deg, #7c3aed, #6d28d9); }
  .btn-green   { background: linear-gradient(135deg, #10b981, #059669); }
  .btn-teal    { background: linear-gradient(135deg, #0d9488, #0f766e); }
  .btn-amber   { background: linear-gradient(135deg, #f59e0b, #d97706); }
  .btn-indigo  { background: linear-gradient(135deg, #4f46e5, #4338ca); }
  .btn-cyan    { background: linear-gradient(135deg, #0284c7, #0369a1); }
  .btn-gray    { background: linear-gradient(135deg, #475569, #334155); }
  .btn-rose    { background: linear-gradient(135deg, #e11d48, #be123c); }
  .btn-emerald { background: linear-gradient(135deg, #059669, #047857); }
  .btn-sky     { background: linear-gradient(135deg, #0ea5e9, #0284c7); }
  .btn-violet  { background: linear-gradient(135deg, #8b5cf6, #7c3aed); }
  .btn-gold    { background: linear-gradient(135deg, #eab308, #ca8a04); }

  /* تنسيق الريموت كنترول الكامل */
  .remote-wrapper {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 18px;
    align-items: start;
  }

  .rc-panel {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 15px;
  }

  .rc-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-bottom: 10px;
  }

  .rc-row:last-child { margin-bottom: 0; }

  .rc-btn {
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 11px 6px;
    font-size: 0.88rem;
    font-weight: 700;
    color: #f8fafc;
    background: #1e293b;
    cursor: pointer;
    transition: all 0.12s ease;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
    user-select: none;
  }

  .rc-btn:hover { background: #334155; transform: translateY(-1px); }
  .rc-btn:active { transform: scale(0.95); filter: brightness(1.25); }

  .rc-power  { background: #991b1b; border-color: #ef4444; }
  .rc-power:hover { background: #b91c1c; }
  .rc-ok     { background: #2563eb; border-color: #60a5fa; font-size: 1rem; }
  .rc-ok:hover { background: #1d4ed8; }
  .rc-red    { background: #dc2626; border-color: #f87171; }
  .rc-green  { background: #16a34a; border-color: #4ade80; }
  .rc-yellow { background: #ca8a04; border-color: #facc15; color: #fff; }
  .rc-blue   { background: #2563eb; border-color: #60a5fa; }

  .rc-dpad {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin: 10px 0;
  }

  .rc-spacer { visibility: hidden; }

  .rc-numpad {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }

  .form-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 14px;
    margin-bottom: 18px;
  }

  .input-group { display: flex; flex-direction: column; gap: 6px; }
  .input-group label { font-size: 0.85rem; color: var(--text-muted); font-weight: 600; }

  input, textarea {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 12px 14px;
    color: #fff;
    font-size: 0.95rem;
    direction: ltr;
    text-align: left;
    transition: border-color 0.2s;
  }

  textarea {
    font-family: 'Courier New', Courier, monospace;
    min-height: 76px;
    resize: vertical;
  }

  input:focus, textarea:focus {
    outline: none;
    border-color: #38bdf8;
    box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.15);
  }

  .quick-line { margin-bottom: 18px; }

  .actions-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 12px;
  }

  .term-controls {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 12px;
  }

  .console-box {
    background: #020617;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 15px;
    font-family: 'Courier New', Courier, monospace;
    font-size: 0.88rem;
    color: #34d399;
    min-height: 160px;
    max-height: 360px;
    overflow-y: auto;
    direction: ltr;
    text-align: left;
    white-space: pre-wrap;
    line-height: 1.5;
  }

  .badge {
    font-size: 0.75rem;
    background: rgba(56, 189, 248, 0.15);
    color: #38bdf8;
    padding: 3px 10px;
    border-radius: 20px;
    margin-right: auto;
  }
</style>
</head>
<body>

<div class="container">
  <div class="header">
    <h1>Cloud&amp;more</h1>
    <p>خدمات متكاملة</p>
  </div>

  <!-- قسم الريموت كنترول الكامل -->
  <div class="card">
    <div class="card-title">
      <span>🎮 ريموت كنترول كامل (Enigma2 Remote)</span>
      <span class="badge">تحكم فوري</span>
    </div>

    <div class="remote-wrapper">
      <!-- العمود الأول: الطاقة، التنقل، الأسهم، OK، القنوات والصوت -->
      <div class="rc-panel">
        <div class="rc-row">
          <button type="button" class="rc-btn rc-power" onclick="sendRcKey('POWER', 'Power')">⏻ Power</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('MENU', 'Menu')">☰ Menu</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('EXIT', 'Exit')">↩ Exit</button>
        </div>

        <div class="rc-row">
          <button type="button" class="rc-btn" onclick="sendRcKey('INFO', 'Info')">ℹ Info</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('EPG', 'EPG')">📅 EPG</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('MUTE', 'Mute')">🔇 Mute</button>
        </div>

        <div class="rc-dpad">
          <span class="rc-spacer"></span>
          <button type="button" class="rc-btn" onclick="sendRcKey('UP', 'Up')">▲</button>
          <span class="rc-spacer"></span>

          <button type="button" class="rc-btn" onclick="sendRcKey('LEFT', 'Left')">◀</button>
          <button type="button" class="rc-btn rc-ok" onclick="sendRcKey('OK', 'OK')">OK</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('RIGHT', 'Right')">▶</button>

          <span class="rc-spacer"></span>
          <button type="button" class="rc-btn" onclick="sendRcKey('DOWN', 'Down')">▼</button>
          <span class="rc-spacer"></span>
        </div>

        <div class="rc-row">
          <button type="button" class="rc-btn" onclick="sendRcKey('CH_UP', 'CH+')">CH +</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('CH_DOWN', 'CH-')">CH -</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('VOL_UP', 'VOL+')">VOL +</button>
        </div>
        <div class="rc-row">
          <button type="button" class="rc-btn" onclick="sendRcKey('VOL_DOWN', 'VOL-')">VOL -</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('PLAYPAUSE', 'Play/Pause')">⏯ Play</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('STOP', 'Stop')">⏹ Stop</button>
        </div>
      </div>

      <!-- العمود الثاني: الأزرار الملونة والوسائط والأرقام -->
      <div class="rc-panel">
        <div class="rc-row" style="grid-template-columns: repeat(4, 1fr);">
          <button type="button" class="rc-btn rc-red" onclick="sendRcKey('RED', 'Red')">Red</button>
          <button type="button" class="rc-btn rc-green" onclick="sendRcKey('GREEN', 'Green')">Green</button>
          <button type="button" class="rc-btn rc-yellow" onclick="sendRcKey('YELLOW', 'Yellow')">Yellow</button>
          <button type="button" class="rc-btn rc-blue" onclick="sendRcKey('BLUE', 'Blue')">Blue</button>
        </div>

        <div class="rc-row">
          <button type="button" class="rc-btn" onclick="sendRcKey('REWIND', 'Rewind')">⏪ Rew</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('RECORD', 'Record')">⏺ Rec</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('FASTFORWARD', 'Forward')">⏩ Fwd</button>
        </div>

        <div class="rc-numpad">
          <button type="button" class="rc-btn" onclick="sendRcKey('1', '1')">1</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('2', '2')">2</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('3', '3')">3</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('4', '4')">4</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('5', '5')">5</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('6', '6')">6</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('7', '7')">7</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('8', '8')">8</button>
          <button type="button" class="rc-btn" onclick="sendRcKey('9', '9')">9</button>
          <span class="rc-spacer"></span>
          <button type="button" class="rc-btn" onclick="sendRcKey('0', '0')">0</button>
          <span class="rc-spacer"></span>
        </div>
      </div>
    </div>
  </div>

  <!-- قسم تثبيت الإيموهات -->
  <div class="card">
    <div class="card-title">
      <span>🚀 تثبيت الإيموهات (GitHub Scripts)</span>
      <span class="badge">تثبيت تلقائي</span>
    </div>
    <div class="emu-grid">
      <button type="button" class="btn btn-oscam" onclick="installEmu('oscam')">
        <span>⚡ تثبيت إيمو OSCam</span>
      </button>
      <button type="button" class="btn btn-ncam" onclick="installEmu('ncam')">
        <span>🔥 تثبيت إيمو NCam</span>
      </button>
    </div>
  </div>

  <!-- قسم القنوات والبيكونات والـ EPG والاسكرين شوت -->
  <div class="card">
    <div class="card-title">
      <span>📡 القنوات والبيكونات ودليل البرامج والاسكرين شوت</span>
      <span class="badge">Cloud&amp;more Tools</span>
    </div>
    <div class="tools-grid">
      <button type="button" class="btn btn-sky" onclick="runTool('channels', 'تحديث ملف القنوات')">
        <span>📺 تحديث ملف القنوات</span>
      </button>
      <button type="button" class="btn btn-emerald" onclick="runTool('picon_ext', 'تحديث بيكونات خارجى')">
        <span>💾 تحديث بيكونات خارجى</span>
      </button>
      <button type="button" class="btn btn-violet" onclick="runTool('picon_int', 'تحديث بيكونات داخلى')">
        <span>🖼️ تحديث بيكونات داخلى</span>
      </button>
      <button type="button" class="btn btn-rose" onclick="runTool('epg', 'دليل البرامج الالكترونى')">
        <span>🗓️ دليل البرامج الالكترونى</span>
      </button>
      <button type="button" class="btn btn-gold" onclick="takeFullScreenshot()">
        <span>📸 اسكرين شوت كامل</span>
      </button>
    </div>
  </div>

  <!-- قسم بيانات الاشتراك -->
  <div class="card">
    <div class="card-title">
      <span>🔑 بيانات اشتراك CCcam</span>
      <span class="badge">تعبئة ذكية</span>
    </div>

    <div class="input-group quick-line">
      <label>لصق سطر السيسكام كاملاً (اختياري - سيقوم بتعبئة الحقول تلقائياً):</label>
      <input type="text" id="raw_cline" placeholder="C: server.example.com 12000 username password" oninput="parseCline(this.value)">
    </div>

    <div class="form-grid">
      <div class="input-group">
        <label>الهوست (Host / Server)</label>
        <input type="text" id="host" placeholder="example.ddns.net">
      </div>
      <div class="input-group">
        <label>البورت (Port)</label>
        <input type="text" id="port" placeholder="12000">
      </div>
      <div class="input-group">
        <label>اسم المستخدم (User)</label>
        <input type="text" id="user" placeholder="user123">
      </div>
      <div class="input-group">
        <label>كلمة المرور (Password)</label>
        <input type="text" id="pass" placeholder="pass123">
      </div>
    </div>

    <div class="actions-grid">
      <button type="button" class="btn btn-green" onclick="saveSub('cccam_etc')">
        <span>📄 حفظ في /etc/CCcam.cfg</span>
      </button>
      <button type="button" class="btn btn-teal" onclick="saveSub('cccam_tuxbox')">
        <span>📂 حفظ في /etc/tuxbox/config/CCcam.cfg</span>
      </button>
      <button type="button" class="btn btn-indigo" onclick="saveSub('ncam_server')">
        <span>🟣 كتابة ريدر في ncam.server</span>
      </button>
      <button type="button" class="btn btn-amber" onclick="saveSub('oscam_server')">
        <span>🟠 كتابة ريدر في oscam.server</span>
      </button>
    </div>
  </div>

  <!-- قسم التيرمنال المباشر -->
  <div class="card">
    <div class="card-title">
      <span>💻 تيرمنال الأوامر المباشر (Web Shell)</span>
      <span class="badge" id="cwd_badge">المسار: /home/root</span>
    </div>

    <div class="input-group">
      <label>الصق أمراً واحداً أو عدة أوامر (Enter للتنفيذ السريع، أو Shift+Enter لسطر جديد):</label>
      <textarea id="cmd_input" placeholder="مثال: opkg update && ls -la /etc/tuxbox/config" onkeydown="handleCmdKey(event)"></textarea>
    </div>

    <div class="term-controls">
      <button type="button" class="btn btn-cyan" onclick="runShellCmd()">
        <span>▶️ تنفيذ الأمر</span>
      </button>
      <button type="button" class="btn btn-gray" onclick="clearConsole()">
        <span>🧹 مسح السجل</span>
      </button>
    </div>
  </div>

  <!-- شاشة السجل والنتائج -->
  <div class="card">
    <div class="card-title">
      <span>🖥️ سجل العمليات (Console Output)</span>
    </div>
    <div class="console-box" id="console">Ready... في انتظار تنفيذ الأوامر.</div>
  </div>
</div>

<script>
  function log(msg, append = false) {
    const box = document.getElementById('console');
    if (append && box.textContent !== 'Ready... في انتظار تنفيذ الأوامر.') {
      box.textContent += '\n' + msg;
    } else {
      box.textContent = msg;
    }
    box.scrollTop = box.scrollHeight;
  }

  function clearConsole() {
    document.getElementById('console').textContent = '';
  }

  function handleCmdKey(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      runShellCmd();
    }
  }

  function parseCline(val) {
    const clean = val.trim().replace(/^C:\s*/i, '');
    const parts = clean.split(/\s+/);
    if (parts.length >= 4) {
      document.getElementById('host').value = parts[0];
      document.getElementById('port').value = parts[1];
      document.getElementById('user').value = parts[2];
      document.getElementById('pass').value = parts[3];
    }
  }

  function setButtonsDisabled(state) {
    document.querySelectorAll('.btn').forEach(b => b.disabled = state);
  }

  async function sendRcKey(keyName, label) {
    try {
      const res = await fetch('/api/remote', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ key: keyName })
      });
      const data = await res.json();
      log(`🎮 [${label}] -> ${data.status || data.output}`, true);
    } catch (e) {
      log(`❌ خطأ في إرسال زر (${label}): ${e}`, true);
    }
  }

  async function installEmu(type) {
    setButtonsDisabled(true);
    log(`⏳ جاري تحميل وتنفيذ سكربت تثبيت ${type.toUpperCase()} من GitHub...\nيرجى الانتظار حتى انتهاء العملية...`);
    try {
      const res = await fetch('/api/install', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ emu: type })
      });
      const data = await res.json();
      log(data.output);
    } catch (e) {
      log('❌ خطأ في الاتصال بالرسيفر: ' + e);
    }
    setButtonsDisabled(false);
  }

  async function runTool(toolKey, toolLabel) {
    setButtonsDisabled(true);
    log(`⏳ جاري تنفيذ (${toolLabel})...\nيرجى الانتظار حتى انتهاء العملية...`);
    try {
      const res = await fetch('/api/tool', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ tool: toolKey, label: toolLabel })
      });
      const data = await res.json();
      log(data.output);
    } catch (e) {
      log('❌ خطأ في الاتصال بالرسيفر: ' + e);
    }
    setButtonsDisabled(false);
  }

  async function takeFullScreenshot() {
    setButtonsDisabled(true);
    log('📸 جاري التقاط اسكرين شوت كامل (القوائم + صورة القناة)...');
    try {
      const res = await fetch('/api/screenshot', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({})
      });
      const data = await res.json();
      log(data.output);
    } catch (e) {
      log('❌ خطأ أثناء التقاط الاسكرين شوت: ' + e);
    }
    setButtonsDisabled(false);
  }

  async function saveSub(target) {
    const host = document.getElementById('host').value.trim();
    const port = document.getElementById('port').value.trim();
    const user = document.getElementById('user').value.trim();
    const pass = document.getElementById('pass').value.trim();

    if (!host || !port || !user || !pass) {
      log('⚠️ تنبيه: يرجى ملء جميع الحقول (Host, Port, User, Password) أولاً!');
      return;
    }

    setButtonsDisabled(true);
    log('⏳ جاري كتابة بيانات الاشتراك...');
    try {
      const res = await fetch('/api/save', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ target, host, port, user, pass })
      });
      const data = await res.json();
      log(data.output);
    } catch (e) {
      log('❌ خطأ في الحفظ: ' + e);
    }
    setButtonsDisabled(false);
  }

  async function runShellCmd() {
    const cmdBox = document.getElementById('cmd_input');
    const cmd = cmdBox.value.trim();
    if (!cmd) {
      log('⚠️ يرجى لصق أو كتابة أمر لتنفيذه.', true);
      return;
    }

    setButtonsDisabled(true);
    log(`$ ${cmd}\n⏳ جاري التنفيذ...`, true);
    try {
      const res = await fetch('/api/exec', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ cmd })
      });
      const data = await res.json();
      if (data.cwd) {
        document.getElementById('cwd_badge').textContent = `المسار: ${data.cwd}`;
      }
      log(data.output, true);
      cmdBox.value = '';
    } catch (e) {
      log('❌ خطأ أثناء تنفيذ الأمر: ' + e, true);
    }
    setButtonsDisabled(false);
  }
</script>
</body>
</html>
"""

class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

class EmuWebHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # إيقاف سجلات الاتصال المزعجة في التيرمينال

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))
        else:
            self.send_error(404)

    def do_POST(self):
        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len).decode("utf-8")
        try:
            payload = json.loads(body) if body else {}
        except Exception:
            self._send_json({"output": "❌ بيانات غير صالحة"}, 400)
            return

        if self.path == "/api/remote":
            key_name = (payload.get("key") or "").upper()
            code = RC_CODES.get(key_name)
            if code is None:
                self._send_json({"output": "❌ زر غير معروف."}, 400)
                return
            self._send_json(self._send_remote_key(key_name, code))

        elif self.path == "/api/install":
            emu = payload.get("emu")
            url = OSCAM_SCRIPT_URL if emu == "oscam" else NCAM_SCRIPT_URL
            cmd = f'wget -qO- "{url}" | sh'
            try:
                proc = subprocess.run(
                    cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180
                )
                out = proc.stdout.strip() or "✅ تم تنفيذ السكربت بنجاح."
                self._send_json({"output": f"✅ انتهى تثبيت {emu.upper()}:\n\n{out}"})
            except subprocess.TimeoutExpired:
                self._send_json({"output": "⚠️ انتهت مهلة التثبيت (Timeout)."})
            except Exception as e:
                self._send_json({"output": f"❌ حدث خطأ أثناء التثبيت:\n{str(e)}"})

        elif self.path == "/api/tool":
            tool_key = payload.get("tool")
            tool_label = payload.get("label") or tool_key
            url = TOOLS_URLS.get(tool_key)
            if not url:
                self._send_json({"output": "❌ أداة غير معروفة."}, 400)
                return

            cmd = f'wget -qO- "{url}" | sh'
            try:
                proc = subprocess.run(
                    cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=240
                )
                out = proc.stdout.strip() or "✅ تم تنفيذ السكربت بنجاح."
                self._send_json({"output": f"✅ انتهى تنفيذ ({tool_label}):\n\n{out}"})
            except subprocess.TimeoutExpired:
                self._send_json({"output": f"⚠️ انتهت مهلة تنفيذ ({tool_label})."})
            except Exception as e:
                self._send_json({"output": f"❌ حدث خطأ أثناء تنفيذ ({tool_label}):\n{str(e)}"})

        elif self.path == "/api/screenshot":
            self._send_json({"output": self._capture_full_screenshot()})

        elif self.path == "/api/save":
            target = payload.get("target")
            host = payload.get("host")
            port = payload.get("port")
            user = payload.get("user")
            passwd = payload.get("pass")

            cline = f"C: {host} {port} {user} {passwd}\n"
            reader_block = (
                f"\n[reader]\n"
                f"label                         = CCcam_{host}\n"
                f"protocol                      = cccam\n"
                f"device                        = {host},{port}\n"
                f"user                          = {user}\n"
                f"password                      = {passwd}\n"
                f"inactivitytimeout             = 30\n"
                f"group                         = 1\n"
                f"cccversion                    = 2.3.2\n"
                f"ccckeepalive                  = 1\n"
                f"audisabled                    = 1\n"
            )

            try:
                if target == "cccam_etc":
                    self._write_file(PATH_CCCAM_ETC, cline, append=False)
                    msg = f"✅ تم حفظ السطر بنجاح في:\n{PATH_CCCAM_ETC}\n\nالمحتوى:\n{cline}"
                elif target == "cccam_tuxbox":
                    self._write_file(PATH_CCCAM_TUXBOX, cline, append=False)
                    msg = f"✅ تم حفظ السطر بنجاح في:\n{PATH_CCCAM_TUXBOX}\n\nالمحتوى:\n{cline}"
                elif target == "ncam_server":
                    self._write_file(PATH_NCAM_SERVER, reader_block, append=True)
                    msg = f"✅ تم إضافة الريدر بنجاح في:\n{PATH_NCAM_SERVER}\n{reader_block}"
                elif target == "oscam_server":
                    self._write_file(PATH_OSCAM_SERVER, reader_block, append=True)
                    msg = f"✅ تم إضافة الريدر بنجاح في:\n{PATH_OSCAM_SERVER}\n{reader_block}"
                else:
                    msg = "❌ مسار غير معروف."

                self._send_json({"output": msg})
            except Exception as e:
                self._send_json({"output": f"❌ فشل الكتابة في الملف:\n{str(e)}"})

        elif self.path == "/api/exec":
            global CURRENT_CWD
            cmd = (payload.get("cmd") or "").strip()
            if not cmd:
                self._send_json({"output": "⚠️ الأمر فارغ.", "cwd": CURRENT_CWD})
                return

            wrapped_cmd = f"{cmd} ; echo '___CWD___' ; pwd"
            try:
                proc = subprocess.run(
                    wrapped_cmd,
                    shell=True,
                    cwd=CURRENT_CWD if os.path.isdir(CURRENT_CWD) else "/",
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    timeout=180
                )
                raw_out = proc.stdout or ""
                if "___CWD___" in raw_out:
                    parts = raw_out.rsplit("___CWD___", 1)
                    out_text = parts[0].strip()
                    new_cwd = parts[1].strip().splitlines()[-1].strip() if parts[1].strip() else CURRENT_CWD
                    if os.path.isdir(new_cwd):
                        CURRENT_CWD = new_cwd
                else:
                    out_text = raw_out.strip()

                final_out = out_text if out_text else "✅ تم تنفيذ الأمر (لا يوجد مخرج نصي)."
                self._send_json({"output": final_out, "cwd": CURRENT_CWD})
            except subprocess.TimeoutExpired:
                self._send_json({"output": "⚠️ انتهت مهلة تنفيذ الأمر (180 ثانية).", "cwd": CURRENT_CWD})
            except Exception as e:
                self._send_json({"output": f"❌ خطأ أثناء التنفيذ:\n{str(e)}", "cwd": CURRENT_CWD})
        else:
            self.send_error(404)

    def _send_remote_key(self, key_name, code):
        # 1) محاولة الإرسال عبر واجهة Enigma2 المحلية (OpenWebIf)
        for web_port in (80, 8080):
            url = f"http://127.0.0.1:{web_port}/web/remotecontrol?{urllib.parse.urlencode({'command': code})}"
            try:
                with urllib.request.urlopen(url, timeout=2.5) as resp:
                    xml_text = resp.read().decode("utf-8", errors="ignore")
                    if "True" in xml_text or resp.status == 200:
                        return {"status": f"تم إرسال الأمر (code={code}) عبر OpenWebIf:{web_port}", "output": f"RC {key_name} ({code}) sent via OpenWebIf:{web_port}"}
            except Exception:
                continue

        # 2) بديل عبر أداة evtest إذا كانت مثبتة على الرسيفر
        evtest_bin = shutil.which("evtest")
        if evtest_bin and os.path.exists("/dev/input/event0"):
            try:
                proc = subprocess.run(
                    f'"{evtest_bin}" /dev/input/event0 1 {code} 1 ; "{evtest_bin}" /dev/input/event0 1 {code} 0',
                    shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=3
                )
                if proc.returncode == 0:
                    return {"status": f"تم إرسال الأمر (code={code}) عبر evtest", "output": f"RC {key_name} ({code}) sent via evtest"}
            except Exception:
                pass

        return {
            "status": "تعذر الإرسال (تأكد من تفعيل OpenWebIf على البورت 80 أو توفر evtest)",
            "output": f"❌ فشل إرسال الزر {key_name} ({code}). تأكد من عمل OpenWebIf على 127.0.0.1:80."
        }

    def _capture_full_screenshot(self):
        try:
            os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        except Exception as e:
            return f"❌ تعذر إنشاء مجلد الحفظ {SCREENSHOT_DIR}:\n{str(e)}"

        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        out_png = os.path.join(SCREENSHOT_DIR, f"screenshot_{stamp}.png")

        grab_bin = shutil.which("grab")
        if not grab_bin:
            for candidate in ("/usr/bin/grab", "/bin/grab", "/usr/bin/aio-grab"):
                if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                    grab_bin = candidate
                    break

        if not grab_bin:
            return (
                "❌ أداة التقاط الشاشة (grab) غير مثبتة على هذا الرسيفر.\n"
                "يمكنك تثبيتها عبر التيرمنال بالأمر: opkg update && opkg install grab"
            )

        cmd = f'"{grab_bin}" "{out_png}"'
        try:
            proc = subprocess.run(
                cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=30
            )
            if os.path.isfile(out_png) and os.path.getsize(out_png) > 0:
                size_kb = round(os.path.getsize(out_png) / 1024, 1)
                extra = f"\nتفاصيل الأداة: {proc.stdout.strip()}" if proc.stdout and proc.stdout.strip() else ""
                return (
                    f"✅ تم حفظ الاسكرين شوت الكامل (قوائم + صورة القناة) بنجاح!\n"
                    f"📁 المسار: {out_png}\n"
                    f"📦 الحجم: {size_kb} KB{extra}"
                )
            else:
                if os.path.isfile(out_png):
                    os.remove(out_png)
                details = proc.stdout.strip() if proc.stdout else "لم يتم إنشاء ملف الصورة."
                return f"❌ فشل التقاط الاسكرين شوت:\n{details}"
        except subprocess.TimeoutExpired:
            return "⚠️ انتهت مهلة التقاط الاسكرين شوت."
        except Exception as e:
            return f"❌ خطأ أثناء التقاط الاسكرين شوت:\n{str(e)}"

    def _write_file(self, filepath, content, append=False):
        folder = os.path.dirname(filepath)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)
        mode = "a" if append and os.path.exists(filepath) else "w"
        with open(filepath, mode, encoding="utf-8") as f:
            f.write(content)

if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), EmuWebHandler)
    print(f"Cloud&more Web Panel running on http://0.0.0.0:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()

