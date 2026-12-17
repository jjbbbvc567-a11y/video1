from flask import Flask, jsonify, request
import os
import random
import hashlib
import json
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
    security = random.choice(["WPA2", "WPA3", "WEP"])
    signal = random.randint(-30, -80)
    channel = random.randint(1, 13)
    return {
        "ssid": ssid,
        "security": security,
        "signal": signal,
        "channel": channel
    }

def generate_passwords(ssid):
    passwords = []
    for p in COMMON_PASSWORDS:
        passwords.append(p)
    base = re.sub(r'[^a-zA-Z0-9]', '', ssid.lower())
    for year in YEARS:
        for special in SPECIAL:
            passwords.append(base + year + special)
    passwords.append(ssid + "123")
    passwords.append(ssid + "!")
    passwords.append(ssid + "2024")
    passwords.append(ssid + "2025")
    return passwords[:20]

@app.route('/')
def home():
    return '''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WiFi Hacker</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,sans-serif;background:#0a0a1a;color:#fff;min-height:100vh;padding:20px}
.container{max-width:500px;margin:0 auto}
h1{text-align:center;font-size:24px;margin-bottom:20px}
.input-group{margin-bottom:15px}
label{display:block;margin-bottom:5px;font-size:14px}
input[type=text]{width:100%;padding:12px;background:#1a1a2e;border:1px solid #333;border-radius:8px;color:#fff;font-size:16px}
.btn{width:100%;padding:14px;background:#e94560;border:none;border-radius:8px;color:#fff;font-size:18px;font-weight:bold;cursor:pointer;margin-top:10px}
.results{margin-top:20px;display:none}
.card{background:#1a1a2e;border-radius:8px;padding:15px;margin-bottom:10px}
.card h3{font-size:16px;margin-bottom:10px}
.info-row{display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid #333}
.password-item{padding:8px;background:#0f0f23;border-radius:5px;margin-bottom:5px;display:flex;justify-content:space-between;align-items:center}
.copy-btn{padding:5px 10px;background:#e94560;border:none;border-radius:5px;color:#fff;cursor:pointer;font-size:12px}
</style>
</head>
<body>
<div class="container">
<h1>WiFi Hacker</h1>
<div class="input-group">
<label>Nome WiFi (SSID)</label>
<input type="text" id="ssid" placeholder="Esempio: MioWiFi">
</div>
<button class="btn" onclick="hack()">HACKERA QUESTO WIFI</button>
<div class="results" id="results"></div>
</div>
<script>
function hack(){
var ssid=document.getElementById("ssid").value;
if(!ssid){alert("Inserisci il nome WiFi");return;}
var results=document.getElementById("results");
results.style.display="block";
results.innerHTML="<div class=\"card\"><h3>Analisi in corso...</h3></div>";
fetch("/analyze?ssid="+encodeURIComponent(ssid))
.then(function(r){return r.json()})
.then(function(data){
var info=data.info;
var passwords=data.passwords;
var html="<div class=\"card\"><h3>Info Rete</h3>";
html+="<div class=\"info-row\"><span>Sicurezza</span><span>"+info.security+"</span></div>";
html+="<div class=\"info-row\"><span>Canale</span><span>"+info.channel+"</span></div>";
html+="</div>";
html+="<div class=\"card\"><h3>Password Generate ("+passwords.length+")</h3>";
for(var i=0;i<passwords.length;i++){
html+="<div class=\"password-item\"><span>"+passwords[i]+"</span>";
html+="<button class=\"copy-btn\" onclick=\"copyPass(this)\">COPIA</button></div>";
}
html+="</div>";
results.innerHTML=html;
})
.catch(function(e){results.innerHTML="<div class=\"card\">Errore: "+e+"</div>";});
}
function copyPass(btn){
var text=btn.previousElementSibling.textContent;
navigator.clipboard.writeText(text);
btn.textContent="COPIATO!";
setTimeout(function(){btn.textContent="COPIA";},2000);
}
</script>
</body>
</html>'''

@app.route('/analyze')
def analyze():
    ssid = request.args.get('ssid', '')
    if not ssid:
        return jsonify({"error": "Inserisci il nome WiFi"})
    info = analyze_network(ssid)
    passwords = generate_passwords(ssid)
    return jsonify({
        "info": info,
        "passwords": passwords
    })

port = int(os.environ.get('PORT', 10000))
app.run(host='0.0.0.0', port=port)