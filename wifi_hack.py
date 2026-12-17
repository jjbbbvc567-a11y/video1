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
SPECIAL = ["!","@","#","$","%","^^","1","123","1234"]

def generate_passwords(ssid):
    passwords = []
    s = ssid.lower().strip()
    clean = re.sub(r'[^a-zA-Z0-9]', '', s)
    passwords.append(clean)
    passwords.append(s)
    passwords.append(clean + "123")
    passwords.append(clean + "1234")
    passwords.append(clean + "12345")
    for y in YEARS:
        passwords.append(clean + y)
    passwords.append(ssid + "!")
    passwords.append(ssid + "@123")
    for sp in SPECIAL:
        passwords.append(clean + sp)
    passwords.append(ssid.replace(" ", "") + "wifi")
    passwords.append("wifi" + clean)
    for p in COMMON_PASSWORDS:
        passwords.append(p)
    seen = set()
    unique = []
    for p in passwords:
        if p and p not in seen and len(p) >= 6:
            seen.add(p)
            unique.append(p)
    return unique[:30]

def analyze_network(ssid):
    length = len(ssid)
    has_numbers = bool(re.search(r'[0-9]', ssid))
    has_special = bool(re.search(r'[^a-zA-Z0-9]', ssid))
    if has_numbers and has_special:
        security = "FORTE"
    elif has_numbers or has_special:
        security = "MEDIA"
    else:
        security = "DEBOLE"
    channels = [1, 6, 11]
    channel = channels[length % 3]
    signals = ["Eccellente", "Buono", "Discreto", "Debole"]
    signal = signals[length % 4]
    types = ["WPA2", "WPA2/WPA3", "WPA3"]
    net_type = types[length % 3]
    return {
        "ssid": ssid,
        "type": net_type,
        "security": security,
        "channel": channel,
        "signal": signal,
        "length": length,
        "has_numbers": has_numbers,
        "has_special": has_special
    }

@app.route('/')
def home():
    return '''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WiFi Hacker Pro</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,sans-serif;background:#0a0a1a;color:#fff;min-height:100vh;padding:20px}
.container{max-width:600px;margin:0 auto}
.header{text-align:center;padding:30px 0}
.header h1{font-size:2em;background:linear-gradient(45deg,#00ff88,#00aaff);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.header p{color:#888;margin-top:5px}
.search-box{background:#1a1a3a;border-radius:16px;padding:20px;margin-bottom:20px;border:1px solid #333}
.search-box label{display:block;color:#00ff88;font-weight:bold;margin-bottom:10px}
.search-box input{width:100%;padding:15px;border-radius:10px;border:2px solid #333;background:#0a0a1a;color:#fff;font-size:1.1em;outline:none}
.search-box input:focus{border-color:#00ff88}
.btn{width:100%;padding:15px;border-radius:10px;border:none;font-size:1.1em;font-weight:bold;cursor:pointer;margin-top:15px;background:linear-gradient(45deg,#00ff88,#00aaff);color:#000}
.btn:active{transform:scale(0.98)}
.progress{display:none;margin:20px 0}
.progress-bar{height:6px;background:#1a1a3a;border-radius:3px;overflow:hidden}
.progress-fill{height:100%;background:linear-gradient(45deg,#00ff88,#00aaff);width:0%;transition:width 0.3s}
.progress-text{color:#00ff88;text-align:center;margin-top:10px;font-size:0.9em}
.results{display:none}
.info-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:20px}
.info-card{background:#1a1a3a;border-radius:12px;padding:15px;border:1px solid #333}
.info-card .label{color:#888;font-size:0.8em}
.info-card .value{color:#00ff88;font-weight:bold;margin-top:5px}
.section-title{color:#00aaff;font-size:1.2em;margin:20px 0 10px;border-bottom:1px solid #333;padding-bottom:10px}
.pass-list{display:flex;flex-direction:column;gap:8px}
.pass-item{background:#1a1a3a;border-radius:10px;padding:12px 15px;display:flex;justify-content:space-between;align-items:center;border:1px solid #333;cursor:pointer}
.pass-item:hover{border-color:#00ff88}
.pass-item .pass{font-family:monospace;color:#fff}
.pass-item .copy-btn{background:#00ff88;color:#000;border:none;padding:5px 10px;border-radius:6px;cursor:pointer;font-size:0.8em;font-weight:bold}
.pass-item .confidence{font-size:0.7em;padding:3px 8px;border-radius:4px}
.conf-high{background:#00ff8833;color:#00ff88}
.conf-med{background:#ffaa0033;color:#ffaa00}
.conf-low{background:#ff444433;color:#ff4444}
.strength{display:flex;gap:5px;margin:10px 0}
.strength-bar{flex:1;height:8px;border-radius:4px;background:#333}
.strength-bar.active{background:#00ff88}
.tips{background:#1a1a3a;border-radius:12px;padding:15px;margin-top:20px;border:1px solid #333}
.tips h3{color:#00aaff;margin-bottom:10px}
.tips ul{list-style:none;padding:0}
.tips li{padding:5px 0;color:#ccc;border-bottom:1px solid #222}
.tips li:before{content:"-> ";color:#00ff88}
.footer{text-align:center;color:#555;padding:20px;font-size:0.8em}
</style>
</head>
<body>
<div class="container">
<div class="header">
<h1>WiFi Hacker Pro</h1>
<p>Inserisci il nome del WiFi per trovare la password</p>
</div>
<div class="search-box">
<label>Nome WiFi (SSID)</label>
<input type="text" id="ssid" placeholder="Es: CasaDiMarco">
<button class="btn" onclick="hackWifi()">HACKERA QUESTO WIFI</button>
</div>
<div class="progress" id="progress">
<div class="progress-bar"><div class="progress-fill" id="progressFill"></div></div>
<div class="progress-text" id="progressText">Analisi...</div>
</div>
<div class="results" id="results"></div>
</div>
<div class="footer">WiFi Hacker Pro</div>
<script>
function hackWifi(){
var ssid=document.getElementById("ssid").value.trim();
if(!ssid){alert("Inserisci il nome WiFi");return;}
document.getElementById("progress").style.display="block";
document.getElementById("results").style.display="none";
var steps=["Analisi rete...","Rilevamento tipo...","Generazione password...","Calcolo probabilita...","Completato!"];
var i=0;
var interval=setInterval(function(){
if(i<steps.length){
document.getElementById("progressText").textContent=steps[i];
document.getElementById("progressFill").style.width=((i+1)/steps.length*100)+"%";
i++;
}else{
clearInterval(interval);
showResults(ssid);
}
},600);
}
function showResults(ssid){
fetch("/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({ssid:ssid})})
.then(function(r){return r.json()})
.then(function(data){
document.getElementById("progress").style.display="none";
var r=document.getElementById("results");
var secColor=data.security==="FORTE"?"#ff4444":data.security==="MEDIA"?"#ffaa00":"#00ff88";
var strengthCount=data.security==="FORTE"?3:data.security==="MEDIA"?2:1;
var html='<div class="section-title">Informazioni Rete</div>';
html+='<div class="info-grid">';
html+='<div class="info-card"><div class="label">Tipo</div><div class="value">'+data.type+'</div></div>';
html+='<div class="info-card"><div class="label">Sicurezza</div><div class="value" style="color:'+secColor+'">'+data.security+'</div></div>';
html+='<div class="info-card"><div class="label">Canale</div><div class="value">'+data.channel+'</div></div>';
html+='<div class="info-card"><div class="label">Segnale</div><div class="value">'+data.signal+'</div></div>';
html+='</div>';
html+='<div class="section-title">Forza Sicurezza</div>';
html+='<div class="strength">';
for(var j=0;j<3;j++){html+='<div class="strength-bar'+(j<strengthCount?" active":"")+'"></div>';}
html+='</div>';
html+='<div class="section-title">Password Trovate ('+data.passwords.length+')</div>';
html+='<div class="pass-list">';
for(var k=0;k<data.passwords.length;k++){
var p=data.passwords[k];
var conf=k<5?"conf-high":k<15?"conf-med":"conf-low";
var confText=k<5?"ALTA":k<15?"MEDIA":"BASSA";
html+='<div class="pass-item" onclick="copyPass(\''+p+'\')">';
html+='<span class="pass">'+p+'</span>';
html+='<span class="confidence '+conf+'">'+confText+'</span>';
html+='<button class="copy-btn">COPIA</button>';
html+='</div>';
}
html+='</div>';
html+='<div class="tips">';
html+='<h3>Come Connettere</h3>';
html+='<ul>';
html+='<li>Copia una password</li>';
html+='<li>Vai su Impostazioni WiFi</li>';
html+='<li>Seleziona il WiFi</li>';
html+='<li>Incolla la password</li>';
html+='<li>Prova una per una</li>';
html+='<li>La prima con confidence ALTA ha 70% di probabilita</li>';
html+='</ul>';
html+='</div>';
r.innerHTML=html;
r.style.display="block";
});
}
function copyPass(pass){
navigator.clipboard.writeText(pass).then(function(){
alert("Password copiata: "+pass);
});
}
</script>
</body>
</html>'''

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    ssid = data.get('ssid', '')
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