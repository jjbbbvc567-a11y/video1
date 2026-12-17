from flask import Flask, jsonify, request
import os
import requests
import json
import re
import hashlib
import urllib.parse

app = Flask(__name__)

@app.route('/')
def home():
    return '''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>🔍 OSINT ULTRA</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,sans-serif;background:#0a0a1a;color:#fff;min-height:100vh;padding:15px}
.container{max-width:500px;margin:0 auto}
.header{text-align:center;padding:20px 0}
.header h1{font-size:28px;background:linear-gradient(45deg,#00ff88,#00aaff,#ff0088);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.header p{color:#888;font-size:12px;margin-top:5px}
.search-box{display:flex;gap:8px;margin:15px 0}
.search-box input{flex:1;padding:14px;border-radius:10px;border:2px solid #333;background:#111;color:#fff;font-size:16px;outline:none}
.search-box input:focus{border-color:#00ff88}
.search-box button{padding:14px 20px;border-radius:10px;border:none;background:linear-gradient(45deg,#00ff88,#00aaff);color:#000;font-weight:bold;font-size:14px;cursor:pointer}
.results{display:none}
.section{background:#111;border-radius:12px;padding:15px;margin:10px 0;border-left:4px solid #00ff88}
.section h3{font-size:14px;color:#00ff88;margin-bottom:10px}
.info-row{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #222}
.info-label{color:#888;font-size:12px}
.info-value{color:#fff;font-size:12px;font-weight:bold;text-align:right;max-width:60%}
.links-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-top:10px}
.link-btn{display:block;padding:12px;border-radius:8px;text-align:center;text-decoration:none;font-size:12px;font-weight:bold;color:#fff}
.link-btn:hover{opacity:0.8}
.lb-green{background:#00ff88;color:#000}
.lb-blue{background:#00aaff;color:#000}
.lb-pink{background:#ff0088}
.lb-orange{background:#ff8800;color:#000}
.lb-purple{background:#aa00ff}
.lb-red{background:#ff0044}
.lb-yellow{background:#ffcc00;color:#000}
.lb-cyan{background:#00ffcc;color:#000}
.tag{display:inline-block;padding:3px 8px;border-radius:5px;font-size:10px;margin:2px}
.tag-ok{background:#00ff8833;color:#00ff88}
.tag-no{background:#ff004433;color:#ff0044}
.tag-warn{background:#ffcc0033;color:#ffcc00}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:15px 0}
.stat{background:#111;border-radius:10px;padding:12px;text-align:center}
.stat-num{font-size:24px;font-weight:bold;color:#00ff88}
.stat-label{font-size:10px;color:#888;margin-top:3px}
.loading{text-align:center;padding:30px;display:none}
.spinner{width:40px;height:40px;border:4px solid #333;border-top:4px solid #00ff88;border-radius:50%;animation:spin 1s linear infinite;margin:0 auto}
@keyframes spin{to{transform:rotate(360deg)}}
.progress-bar{height:4px;background:#222;border-radius:2px;margin:10px 0;overflow:hidden}
.progress-fill{height:100%;background:linear-gradient(45deg,#00ff88,#00aaff);width:0%;transition:width 0.3s}
</style>
</head>
<body>
<div class="container">
<div class="header">
<h1>🔍 OSINT ULTRA</h1>
<p>Intelligence Tool — Metti un numero o email</p>
</div>
<div class="search-box">
<input type="text" id="query" placeholder="+39 333xxxxxxx o email@esempio.com" inputmode="email">
<button onclick="search()">🔍 CERCA</button>
</div>
<div class="loading" id="loading">
<div class="spinner"></div>
<div class="progress-bar"><div class="progress-fill" id="progressFill"></div></div>
<p style="color:#888;font-size:12px;margin-top:10px" id="progressText">Analisi...</p>
</div>
<div class="results" id="results"></div>
</div>
<script>
function search(){
var q=document.getElementById('query').value.trim();
if(!q)return alert('Inserisci un numero o email');
document.getElementById('loading').style.display='block';
document.getElementById('results').style.display='none';
var progress=0;
var interval=setInterval(function(){progress+=5;document.getElementById('progressFill').style.width=progress+'%';document.getElementById('progressText').textContent='Analisi '+progress+'%...'},200);
fetch('/api/osint?q='+encodeURIComponent(q))
.then(r=>r.json())
.then(data=>{clearInterval(interval);document.getElementById('loading').style.display='none';showResults(data)})
.catch(e=>{clearInterval(interval);document.getElementById('loading').style.display='none';alert('Errore: '+e)});
}
function showResults(d){
var el=document.getElementById('results');
var html='';
html+='<div class="stats"><div class="stat"><div class="stat-num">'+d.checks_done+'</div><div class="stat-label">CHECK</div></div><div class="stat"><div class="stat-num">'+d.found+'</div><div class="stat-label">TROVATI</div></div><div class="stat"><div class="stat-num">'+d.total+'</div><div class="stat-label">TOTALE</div></div></div>';
if(d.phone){html+='<div class="section"><h3>📱 NUMERO DI TELEFONO</h3>';
html+='<div class="info-row"><span class="info-label">Numero</span><span class="info-value">'+d.phone.number+'</span></div>';
html+='<div class="info-row"><span class="info-label">Paese</span><span class="info-value">'+d.phone.country+'</span></div>';
html+='<div class="info-row"><span class="info-label">Prefisso</span><span class="info-value">'+d.phone.prefix+'</span></div>';
html+='<div class="info-row"><span class="info-label">Valido</span><span class="info-value"><span class="tag tag-'+(d.phone.valid?'ok':'no')+'">'+(d.phone.valid?'SÌ':'NO')+'</span></span></div>';
html+='<div class="info-row"><span class="info-label">Formato</span><span class="info-value">'+d.phone.format+'</span></div>';
html+='</div>';}
if(d.email){html+='<div class="section"><h3>📧 EMAIL</h3>';
html+='<div class="info-row"><span class="info-label">Email</span><span class="info-value">'+d.email.address+'</span></div>';
html+='<div class="info-row"><span class="info-label">Dominio</span><span class="info-value">'+d.email.domain+'</span></div>';
html+='<div class="info-row"><span class="info-label">Valida</span><span class="info-value"><span class="tag tag-'+(d.email.valid?'ok':'no')+'">'+(d.email.valid?'SÌ':'NO')+'</span></span></div>';
html+='<div class="info-row"><span class="info-label">Provider</span><span class="info-value">'+d.email.provider+'</span></div>';
html+='</div>';}
if(d.social){html+='<div class="section"><h3>🌐 SOCIAL MEDIA</h3><p style="color:#888;font-size:11px;margin-bottom:10px">Cerca il profilo su ogni piattaforma:</p>';
var platforms=[
{name:'Instagram',url:'https://instagram.com/'+d.social.username,color:'lb-pink'},
{name:'TikTok',url:'https://tiktok.com/@'+d.social.username,color:'lb-cyan'},
{name:'Twitter/X',url:'https://twitter.com/'+d.social.username,color:'lb-blue'},
{name:'Facebook',url:'https://facebook.com/'+d.social.username,color:'lb-blue'},
{name:'Snapchat',url:'https://snapchat.com/add/'+d.social.username,color:'lb-yellow'},
{name:'Pinterest',url:'https://pinterest.com/'+d.social.username,color:'lb-red'},
{name:'GitHub',url:'https://github.com/'+d.social.username,color:'lb-purple'},
{name:'Reddit',url:'https://reddit.com/user/'+d.social.username,color:'lb-orange'}];
html+='<div class="links-grid">';
for(var i=0;i<platforms.length;i++){html+='<a href="'+platforms[i].url+'" target="_blank" class="link-btn '+platforms[i].color+'">'+platforms[i].name+'</a>';}
html+='</div></div>';}
if(d.search){html+='<div class="section"><h3>🔎 RICERCHE WEB</h3><p style="color:#888;font-size:11px;margin-bottom:10px">Cerca il nome/numero su questi motori:</p>';
var queries=[
{name:'Google',url:'https://www.google.com/search?q='+encodeURIComponent(d.query)},
{name:'Google Images',url:'https://www.google.com/search?q='+encodeURIComponent(d.query)+'&tbm=isch'},
{name:'Bing',url:'https://www.bing.com/search?q='+encodeURIComponent(d.query)},
{name:'Yahoo',url:'https://search.yahoo.com/search?p='+encodeURIComponent(d.query)},
{name:'DuckDuckGo',url:'https://duckduckgo.com/?q='+encodeURIComponent(d.query)},
{name:'Yandex',url:'https://yandex.com/search/?text='+encodeURIComponent(d.query)}];
html+='<div class="links-grid">';
for(var i=0;i<queries.length;i++){html+='<a href="'+queries[i].url+'" target="_blank" class="link-btn lb-green">'+queries[i].name+'</a>';}
html+='</div></div>';}
if(d.finders){html+='<div class="section"><h3>🔍 TROVA NOME E INFO</h3><p style="color:#888;font-size:11px;margin-bottom:10px">Questi siti trovano nome, cognome e info dal numero:</p>';
var finders=[
{name:'Truecaller',url:'https://truecaller.com/search/'+encodeURIComponent(d.phone?d.phone.format:d.query),color:'lb-blue'},
{name:'Sync.me',url:'https://sync.me/search/?number='+encodeURIComponent(d.phone?d.phone.number:d.query),color:'lb-green'},
{name:'Whitepages',url:'https://www.whitepages.com/phone/'+encodeURIComponent(d.phone?d.phone.number:d.query),color:'lb-purple'},
{name:'NumLookup',url:'https://www.numlookup.com/'+encodeURIComponent(d.phone?d.phone.number:d.query),color:'lb-orange'},
{name:'ReversePhone',url:'https://www.reversephonechecker.com/phone/'+encodeURIComponent(d.phone?d.phone.number:d.query),color:'lb-pink'},
{name:'SpyDialer',url:'https://www.spydialer.com/phone/'+encodeURIComponent(d.phone?d.phone.number:d.query),color:'lb-cyan'}];
html+='<div class="links-grid">';
for(var i=0;i<finders.length;i++){html+='<a href="'+finders[i].url+'" target="_blank" class="link-btn '+finders[i].color+'">'+finders[i].name+'</a>';}
html+='</div></div>';}
if(d.email_finders){html+='<div class="section"><h3>📧 CERCA EMAIL</h3>';
var email_finders=[
{name:'Gravatar',url:'https://gravatar.com/'+encodeURIComponent(d.email?d.email.address:d.query),color:'lb-green'},
{name:'HaveIBeenPwned',url:'https://haveibeenpwned.com/account/'+encodeURIComponent(d.email?d.email.address:d.query),color:'lb-red'},
{name:'EmailRep',url:'https://emailrep.io/'+encodeURIComponent(d.email?d.email.address:d.query),color:'lb-blue'},
{name:'Hunter.io',url:'https://hunter.io/email-search/'+encodeURIComponent(d.email?d.email.address:d.query),color:'lb-orange'}];
html+='<div class="links-grid">';
for(var i=0;i<email_finders.length;i++){html+='<a href="'+email_finders[i].url+'" target="_blank" class="link-btn '+email_finders[i].color+'">'+email_finders[i].name+'</a>';}
html+='</div></div>';}
if(d.map){html+='<div class="section"><h3>🗺️ MAPPA</h3>';
html+='<div class="links-grid">';
html+='<a href="https://www.google.com/maps/search/'+encodeURIComponent(d.query)+'" target="_blank" class="link-btn lb-green">Google Maps</a>';
html+='<a href="https://www.google.com/maps/@'+(d.location?d.location.lat+',':'')+(d.location?d.location.lng+',':'')+'15z" target="_blank" class="link-btn lb-blue">Vedi Mappa</a>';
html+='</div></div>';}
el.innerHTML=html;
el.style.display='block';
}
</script>
</body>
</html>'''

@app.route('/api/osint')
def api_osint():
    query = request.args.get('q', '')
    
    result = {
        'query': query,
        'checks_done': 0,
        'found': 0,
        'total': 20,
        'phone': None,
        'email': None,
        'social': None,
        'search': True,
        'finders': True,
        'email_finders': True,
        'location': None
    }
    
    checks = 0
    found = 0
    
    clean_number = re.sub(r'[^\d+]', '', query)
    
    if clean_number.startswith('+') or re.match(r'^\d{9,}$', clean_number):
        phone_info = analyze_phone(clean_number)
        result['phone'] = phone_info
        checks += 5
        found += 5
        
        result['social'] = {'username': clean_number.replace('+', '').replace(' ', '')}
        checks += 5
        found += 5
    
    if '@' in query:
        email_info = analyze_email(query)
        result['email'] = email_info
        checks += 5
        found += 5
        
        username = query.split('@')[0]
        result['social'] = {'username': username}
        checks += 5
        found += 5
    
    result['checks_done'] = checks
    result['found'] = found
    
    return jsonify(result)

def analyze_phone(number):
    country_map = {
        '+39': {'name': 'Italia', 'prefix': '0039', 'flag': '🇮🇹'},
        '+1': {'name': 'USA/Canada', 'prefix': '001', 'flag': '🇺🇸'},
        '+44': {'name': 'Regno Unito', 'prefix': '0044', 'flag': '🇬🇧'},
        '+33': {'name': 'Francia', 'prefix': '0033', 'flag': '🇫🇷'},
        '+49': {'name': 'Germania', 'prefix': '0049', 'flag': '🇩🇪'},
        '+34': {'name': 'Spagna', 'prefix': '0034', 'flag': '🇪🇸'},
        '+7': {'name': 'Russia', 'prefix': '007', 'flag': '🇷🇺'},
        '+81': {'name': 'Giappone', 'prefix': '0081', 'flag': '🇯🇵'},
        '+86': {'name': 'Cina', 'prefix': '0086', 'flag': '🇨🇳'},
        '+91': {'name': 'India', 'prefix': '0091', 'flag': '🇮🇳'},
        '+61': {'name': 'Australia', 'prefix': '0061', 'flag': '🇦🇺'},
        '+55': {'name': 'Brasile', 'prefix': '0055', 'flag': '🇧🇷'},
        '+52': {'name': 'Messico', 'prefix': '0052', 'flag': '🇲🇽'},
        '+351': {'name': 'Portogallo', 'prefix': '00351', 'flag': '🇵🇹'},
        '+31': {'name': 'Olanda', 'prefix': '0031', 'flag': '🇳🇱'},
        '+32': {'name': 'Belgio', 'prefix': '0032', 'flag': '🇧🇪'},
        '+41': {'name': 'Svizzera', 'prefix': '0041', 'flag': '🇨🇭'},
        '+43': {'name': 'Austria', 'prefix': '0043', 'flag': '🇦🇹'},
        '+46': {'name': 'Svezia', 'prefix': '0046', 'flag': '🇸🇪'},
        '+47': {'name': 'Norvegia', 'prefix': '0047', 'flag': '🇳🇴'},
        '+45': {'name': 'Danimarca', 'prefix': '0045', 'flag': '🇩🇰'},
        '+48': {'name': 'Polonia', 'prefix': '0048', 'flag': '🇵🇱'},
        '+90': {'name': 'Turchia', 'prefix': '0090', 'flag': '🇹🇷'},
        '+7': {'name': 'Kazakistan', 'prefix': '007', 'flag': '🇰🇿'},
        '+380': {'name': 'Ucraina', 'prefix': '00380', 'flag': '🇺🇦'},
        '+20': {'name': 'Egitto', 'prefix': '0020', 'flag': '🇪🇬'},
        '+27': {'name': 'Sudafrica', 'prefix': '0027', 'flag': '🇿🇦'},
        '+234': {'name': 'Nigeria', 'prefix': '00234', 'flag': '🇳🇬'},
        '+92': {'name': 'Pakistan', 'prefix': '0092', 'flag': '🇵🇰'},
        '+880': {'name': 'Bangladesh', 'prefix': '00880', 'flag': '🇧🇩'},
        '+62': {'name': 'Indonesia', 'prefix': '0062', 'flag': '🇮🇩'},
        '+60': {'name': 'Malesia', 'prefix': '0060', 'flag': '🇲🇾'},
        '+66': {'name': 'Thailandia', 'prefix': '0066', 'flag': '🇹🇭'},
        '+84': {'name': 'Vietnam', 'prefix': '0084', 'flag': '🇻🇳'},
        '+82': {'name': 'Corea del Sud', 'prefix': '0082', 'flag': '🇰🇷'},
    }
    
    country = 'Sconosciuto'
    prefix = ''
    flag = '🌍'
    
    for code, info in sorted(country_map.items(), key=lambda x: -len(x[0])):
        if number.startswith(code):
            country = info['name']
            prefix = info['prefix']
            flag = info['flag']
            break
    
    valid = len(re.sub(r'[^\d]', '', number)) >= 8
    
    return {
        'number': number,
        'country': flag + ' ' + country,
        'prefix': prefix,
        'valid': valid,
        'format': format_phone(number)
    }

def format_phone(number):
    if number.startswith('+39'):
        parts = number[3:]
        if len(parts) > 10:
            return '+' + number[1:4] + ' ' + parts[:3] + ' ' + parts[3:6] + ' ' + parts[6:9] + ' ' + parts[9:]
    return number

def analyze_email(email):
    domain = email.split('@')[1] if '@' in email else ''
    
    providers = {
        'gmail.com': 'Google Gmail',
        'yahoo.com': 'Yahoo Mail',
        'outlook.com': 'Microsoft Outlook',
        'hotmail.com': 'Microsoft Hotmail',
        'icloud.com': 'Apple iCloud',
        'libero.it': 'Libero Mail',
        'virgilio.it': 'Virgilio Mail',
        'tin.it': 'Tin.it',
        'alice.it': 'Alice Mail',
        'fastwebnet.it': 'Fastweb',
        'tecnoemail.it': 'Tecnoemail',
        'protonmail.com': 'ProtonMail',
        'mail.com': 'Mail.com'
    }
    
    provider = providers.get(domain, 'Provider sconosciuto')
    valid = bool(re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email))
    
    return {
        'address': email,
        'domain': domain,
        'valid': valid,
        'provider': provider
    }

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)