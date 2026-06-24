import os

APP_CODE = r'''
import json, os
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler

HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "history.json")

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(h):
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(h, f, indent=2)

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Calculator</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',Inter,sans-serif;background:#1a1a2e;color:#e0e0e0;display:flex;align-items:center;justify-content:center;min-height:100vh;padding:20px}
.wrap{display:flex;gap:24px;flex-wrap:wrap;justify-content:center;align-items:flex-start}
.calc{background:#16213e;border-radius:24px;padding:24px;width:380px;box-shadow:0 8px 40px rgba(0,0,0,0.5)}
.disp{background:#0f3460;border-radius:16px;padding:20px;margin-bottom:16px;min-height:90px;display:flex;flex-direction:column;align-items:flex-end;justify-content:flex-end}
.expr{font-size:1rem;opacity:0.6;min-height:24px;word-break:break-all;text-align:right;width:100%}
.res{font-size:2.5rem;font-weight:700;word-break:break-all;text-align:right;width:100%}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.grid button{font-size:1.3rem;font-weight:600;padding:18px 0;border:none;border-radius:14px;cursor:pointer;transition:all 0.15s;background:#1a1a3e;color:#e0e0e0;box-shadow:0 2px 8px rgba(0,0,0,0.3)}
.grid button:hover{background:#2a2a5e;transform:translateY(-2px);box-shadow:0 4px 16px rgba(0,0,0,0.4)}
.grid button:active{transform:scale(0.95)}
.op{background:#ff9500!important;color:#fff!important}
.op:hover{filter:brightness(1.2)}
.eq{background:#007aff!important;color:#fff!important;grid-row:span 2}
.eq:hover{filter:brightness(1.2)}
.clr{background:#ff3b30!important;color:#fff!important}
.hist{background:#16213e;border-radius:24px;padding:24px;width:360px;max-height:520px;overflow-y:auto;box-shadow:0 8px 40px rgba(0,0,0,0.5)}
.hist h2{font-size:1.2rem;margin-bottom:12px}
.hitem{background:#1a1a3e;border:1px solid #2a2a5e;border-radius:12px;padding:12px;margin-bottom:8px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;transition:all 0.15s}
.hitem:hover{border-color:#007aff;transform:translateX(4px)}
.hitem .iexpr{font-weight:600}
.hitem .ires{color:#007aff;font-weight:700}
.hitem .itime{font-size:0.7rem;opacity:0.4}
.hitem .del{background:none;border:none;color:#ff3b30;cursor:pointer;font-size:1.2rem;padding:4px 8px;border-radius:6px}
.hitem .del:hover{background:rgba(255,59,48,0.2)}
.empty{text-align:center;padding:40px;opacity:0.4;font-style:italic}
.toast{position:fixed;bottom:30px;left:50%;transform:translateX(-50%);background:#333;color:#fff;padding:12px 28px;border-radius:12px;font-weight:600;opacity:0;pointer-events:none;transition:all 0.3s;z-index:1000}
.toast.show{opacity:1;transform:translateX(-50%) translateY(-10px)}
.toast.err{background:#ff3b30}
.btn-sm{background:#ff3b30;color:#fff;border:none;border-radius:8px;padding:6px 14px;cursor:pointer;font-weight:600;font-size:0.8rem}
@media(max-width:820px){.wrap{flex-direction:column;align-items:center}.calc,.hist{width:100%;max-width:400px}}
</style>
</head>
<body>
<div class="wrap">
<div class="calc">
<div class="disp"><div class="expr" id="ex"></div><div class="res" id="rr">0</div></div>
<div class="grid">
<button class="clr" onclick="AC()">AC</button>
<button onclick="BS()">&#x232B;</button>
<button class="op" onclick="OP('%')">%</button>
<button class="op" onclick="OP('/')">/</button>
<button onclick="NUM('7')">7</button>
<button onclick="NUM('8')">8</button>
<button onclick="NUM('9')">9</button>
<button class="op" onclick="OP('*')">*</button>
<button onclick="NUM('4')">4</button>
<button onclick="NUM('5')">5</button>
<button onclick="NUM('6')">6</button>
<button class="op" onclick="OP('-')">-</button>
<button onclick="NUM('1')">1</button>
<button onclick="NUM('2')">2</button>
<button onclick="NUM('3')">3</button>
<button class="op" onclick="OP('+')">+</button>
<button onclick="NUM('0')" style="grid-column:span 2">0</button>
<button onclick="DOT()">.</button>
<button class="eq" onclick="CALC()">=</button>
</div>
</div>
<div class="hist">
<h2>History <button class="btn-sm" onclick="CLRH()">Clear</button></h2>
<div id="hl"><div class="empty">No calculations yet</div></div>
</div>
</div>
<div class="toast" id="toast"></div>
<script>
var ex='',ev=!1,hist=[],exEl=document.getElementById('ex'),rrEl=document.getElementById('rr'),hl=document.getElementById('hl'),ts=document.getElementById('toast'),tt;
function toast(m,e){clearTimeout(tt);ts.textContent=m;ts.className='toast show'+(e?' err':'');tt=setTimeout(function(){ts.className='toast'},2500)}
function UPD(){exEl.textContent=ex;if(!ex)rrEl.textContent='0'}
function NUM(n){if(ev){ex='';ev=!1}ex+=n;UPD()}
function DOT(){if(ev){ex='0.';ev=!1;UPD();return}var p=ex.split(/[+\\-*/%]/),l=p[p.length-1];if(l.indexOf('.')===-1){if(l===''||/[+\\-*/%]$/.test(ex))ex+='0.';else ex+='.'}UPD()}
function OP(o){if(!ex&&o!=='-')return;if(ev)ev=!1;var lc=ex.slice(-1);if(['+','-','*','/','%'].indexOf(lc)!==-1){if(o==='-'&&lc!=='-')ex+=o;else if(o!=='-')ex=ex.slice(0,-1)+o}else ex+=o;ev=!1;UPD()}
function AC(){ex='';ev=!1;rrEl.textContent='0';exEl.textContent=''}
function BS(){if(ev){AC();return}ex=ex.slice(0,-1);UPD()}
function CALC(){
if(!ex)return;
var xhr=new XMLHttpRequest();
xhr.open('POST','/calc',true);
xhr.setRequestHeader('Content-Type','application/json');
xhr.onload=function(){
if(xhr.status===200){
var d=JSON.parse(xhr.responseText);
if(d.s){rrEl.textContent=d.r;ev=!0;hist=d.h;RENDER();exEl.textContent=ex+' ='}
else{rrEl.textContent='Err';toast(d.m||'Error',true)}
}else{rrEl.textContent='Err';toast('Server error',true)}
};
xhr.onerror=function(){rrEl.textContent='Err';toast('Network error',true)};
xhr.send(JSON.stringify({e:ex}));
}
function ESC(s){var d=document.createElement('div');d.appendChild(document.createTextNode(s));return d.innerHTML}
function RENDER(){
if(!hist||!hist.length){hl.innerHTML='<div class="empty">No calculations yet</div>';return}
var h='';
for(var i=0;i<hist.length;i++){var it=hist[i];
h+='<div class="hitem" onclick="LOAD('+i+')"><div><div class="iexpr">'+ESC(it.e)+'</div><div class="ires">= '+ESC(it.r)+'</div><div class="itime">'+ESC(it.t)+'</div></div><button class="del" onclick="DEL(event,'+i+')">x</button></div>'}
hl.innerHTML=h}
function LOAD(i){if(hist[i]){ex=hist[i].e;rrEl.textContent=hist[i].r;exEl.textContent=hist[i].e+' =';ev=!0}}
function DEL(e,i){e.stopPropagation();
var xhr=new XMLHttpRequest();
xhr.open('POST','/del',true);
xhr.setRequestHeader('Content-Type','application/json');
xhr.onload=function(){if(xhr.status===200){var d=JSON.parse(xhr.responseText);if(d.s){hist=d.h;RENDER();toast('Deleted')}}};
xhr.send(JSON.stringify({i:i}));}
function CLRH(){
var xhr=new XMLHttpRequest();
xhr.open('POST','/clr',true);
xhr.onload=function(){if(xhr.status===200){var d=JSON.parse(xhr.responseText);if(d.s){hist=[];RENDER();toast('Cleared')}}};
xhr.send();}
RENDER();
</script>
</body>
</html>
"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
            self.end_headers()
            self.wfile.write(PAGE.encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        cl = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(cl)
        data = json.loads(body)
        if self.path == "/calc":
            try:
                expression = data.get("e", "")
                print(f"CALC: {expression}", flush=True)
                result = str(eval(expression))
                entry = {"e": expression, "r": result, "t": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
                history = load_history()
                history.append(entry)
                if len(history) > 50:
                    history = history[-50:]
                save_history(history)
                self._send_json({"s": True, "r": result, "h": history})
            except Exception as e:
                print(f"ERROR: {e}", flush=True)
                self._send_json({"s": False, "m": str(e)}, 400)
        elif self.path == "/del":
            idx = data.get("i", -1)
            history = load_history()
            if 0 <= idx < len(history):
                history.pop(idx)
                save_history(history)
                self._send_json({"s": True, "h": history})
            else:
                self._send_json({"s": False}, 400)
        elif self.path == "/clr":
            save_history([])
            self._send_json({"s": True})
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == "__main__":
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    port = 5000
    print(f"\nCalculator running at http://localhost:{port}", flush=True)
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
'''

# Write the file
with open("app.py", "w", encoding="utf-8") as f:
    f.write(APP_CODE)

print("app.py generated successfully!")
