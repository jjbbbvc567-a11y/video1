from flask import Flask, request, render_template_string
import os
import random
import hashlib
import re

app = Flask(__name__)

COMMON_PASSWORDS = [
    "password", "password123", "12345678", "qwerty123",
    "admin123", "admin", "letmein", "welcome123",
    "monkey123", "shadow123", "michael123", "football123",
    "wifi1234", "internet123", "home1234", "casa1234",
    "famiglia123", "love1234", "amoremio", "dietyourmom"
]

YEARS = ["2020","2021","2022","2023","2024","2025"]
SPECIAL = ["!","@","#","$","%","1","123","1234"]

def analyze_network(ssid):
    if "5G" in ssid or "5GHz" in ssid:
        enc = "WPA2"
    elif "guest" in ssid.lower() or "ospite" in ssid.lower():
        enc = "WPA/WEP"
    else:
        enc = "WPA2"
    if len(ssid) < 8:
        sec = "DEBOLE"
    elif len(ssid) < 16:
        sec = "MEDIA"
    else:
        sec = "FORTE"
    ch = random.randint(1, 13)
    return {"encryption": enc, "security": sec, "channel": ch}

def generate_passwords(ssid):
    passwords = []
    for p in COMMON_PASSWORDS:
        passwords.append(p)
    base = ssid.lower().replace(" ", "").replace("-", "")
    for y in YEARS:
        passwords.append(base + y)
        passwords.append(base + y + "!")
        passwords.append(y + base)
    for s in SPECIAL:
        passwords.append(base + s)
    passwords.append(ssid)
    passwords.append(ssid + "123")
    passwords.append(ssid + "1234")
    passwords.append(ssid + "!")
    seen = set()
    unique = []
    for p in passwords:
        if p not in seen and len(p) >= 6:
            seen.add(p)
            unique.append(p)
    return unique[:30]

HTML = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WiFi Hacker</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,sans-serif;background:#0a0a1a;color:#fff;min-height:100vh;padding:20px}
.container{max-width:600px;margin:0 auto}
h1{text-align:center;font-size:28px;margin:20px 0;color:#00ff88}
.input-group{margin:20px 0}
input[type=text]{width:100%;padding:15px;font-size:18px;background:#1a1a3e;border:2px solid #00ff88;color:#fff;border-radius:10px;outline:none}
.btn{display:block;width:100%;padding:18px;font-size:20px;background:#00ff88;color:#000;border:none;border-radius:10px;cursor:pointer;font-weight:bold;margin:15px 0}
.result{background:#1a1a3e;border-radius:10px;padding:20px;margin:15px 0;display:none}
.info-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:15px 0}
.info-box{background:#0a0a2e;padding:12px;border-radius:8px;text-align:center}
.info-label{font-size:12px;color:#888;margin-bottom:5px}
.info-value{font-size:16px;font-weight:bold;color:#00ff88}
.pass-list{margin:15px 0}
.pass-item{background:#0a0a2e;padding:12px;margin:8px 0;border-radius:8px;display:flex;justify-content:space-between;align-items:center;border-left:4px solid #00ff88}
.pass-text{font-family:monospace;font-size:16px;color:#fff}
.copy-btn{background:#00ff88;color:#000;border:none;padding:8px 15px;border-radius:5px;cursor:pointer;font-weight:bold}
.strength-weak{border-left-color:#ff4444 !important}
.strength-medium{border-left-color:#ffaa00 !important}
.strength-strong{border-left-color:#00ff88 !important}
.loading{text-align:center;display:none;padding:20px}
.spinner{width:40px;height:40px;border:4px solid #1a1a3e;border-top:4px solid #00ff88;border-radius:50%;animation:spin 1s linear infinite;margin:0 auto}
@keyframes spin{0%{transform:rotate(0deg)}100%{transform:rotate(360deg)}}
h2{color:#00ff88;margin:15px 0 10px 0;font-size:18px}
.steps{background:#0a0a2e;padding:15px;border-radius:8px;margin:15px 0;line-height:2}
</style>
</head>
<body>
<div class="container">
<h1>📶 WIFI HACKER</h1>
<form method="POST" action="/">
<div class="input-group">
<input type="text" name="ssid" placeholder="Nome WiFi (es: MioWiFi)" required>
</div>
<button type="submit" class="btn">🔥 HACKERA QUESTO WIFI</button>
</form>

{% if result %}
<div class="result" style="display:block">
<h2>📊 INFORMAZIONI RETE</h2>
<div class="info-grid">
<div class="info-box">
<div class="info-label">🔒 Criptazione</div>
<div class="info-value">{{ result.info.encryption }}</div>
</div>
<div class="info-box">
<div class="info-label">🛡️ Sicurezza</div>
<div class="info-value">{{ result.info.security }}</div>
</div>
<div class="info-box">
<div class="info-label">📡 Canale</div>
<div class="info-value">{{ result.info.channel }}</div>
</div>
<div class="info-box">
<div class="info-label">📶 Rete</div>
<div class="info-value">{{ result.ssid }}</div>
</div>
</div>

<h2>🔑 PASSWORD TROVATE</h2>
<div class="pass-list">
{% for p in result.passwords %}
<div class="pass-item strength-{% if loop.index <= 10 %}strong{% elif loop.index <= 20 %}medium{% else %}weak{% endif %}">
<span class="pass-text">{{ p }}</span>
<a href="#" onclick="copyText('{{ p }}');return false;" class="copy-btn">COPIA</a>
</div>
{% endfor %}
</div>

<h2>📋 COME CONNETTERTI</h2>
<div class="steps">
1. Apri Impostazioni<br>
2. Clicca WiFi<br>
3. Seleziona la rete<br>
4. Prova le password una ad una<br>
5. Connettiti ✅
</div>
</div>
{% endif %}

</div>
<script>
function copyText(t){navigator.clipboard.writeText(t);alert("Password copiata: "+t);}
</script>
</body>
</html>"""

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    if request.method == 'POST':
        ssid = request.form.get('ssid', '')
        if ssid:
            info = analyze_network(ssid)
            passwords = generate_passwords(ssid)
            result = {
                "ssid": ssid,
                "info": info,
                "passwords": passwords
            }
    return render_template_string(HTML, result=result)

port = int(os.environ.get('PORT', 10000))
app.run(host='0.0.0.0', port=port)