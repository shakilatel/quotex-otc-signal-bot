import os
import requests
from flask import Flask, jsonify, request, Response

app = Flask(__name__)
BASE = "https://otcharts.com"
KEY = os.environ.get("OTCHARTS_API_KEY", "").strip()

PAGE = r"""<!doctype html><html lang="bn"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#101827"><title>Quotex OTC Free Signal</title><style>
*{box-sizing:border-box}body{margin:0;background:#0b1220;color:#eef4ff;font:16px system-ui,sans-serif}main{max-width:620px;margin:auto;padding:20px 14px}.card{background:#142033;border:1px solid #2a3a52;border-radius:16px;padding:16px;margin:12px 0}h1{font-size:24px}label{display:block;color:#a9b8cc;margin:12px 0 6px}select,button{width:100%;padding:14px;border-radius:10px;border:1px solid #35465f;background:#0b1423;color:#eef4ff;font:inherit}button{background:#69a9ff;color:#071426;font-weight:800;margin-top:12px}.warn{background:#302918;color:#f8df9b;padding:12px;border-radius:8px;font-size:14px}.muted{color:#a9b8cc;line-height:1.5}.signal{text-align:center;font-size:42px;font-weight:900;margin:12px}.UP{color:#36d399}.DOWN{color:#fb7185}.WAIT{color:#fbbf24}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.metric{background:#0b1423;padding:10px;border-radius:10px;text-align:center;font-size:13px}.metric b{display:block;margin-top:5px}.status{font-size:13px;color:#a9b8cc;white-space:pre-wrap}</style><main><p style="color:#9fc5ff">ANDROID • FREE • QUOTEX OTC</p><h1>Quotex OTC Signal Bot</h1><p class="muted">সর্বশেষ candle এনে RSI, EMA ও MACD দিয়ে বিশ্লেষণ করে।</p><section class="card"><div class="warn">Free API-তে live streaming নেই। Analyze চাপলে একবার নতুন candle data আনা হবে। Free quota সীমিত—বারবার চাপবে না।</div><label>Quotex OTC Pair</label><select id="symbol"><option>লোড হচ্ছে…</option></select><label>Timeframe</label><select id="tf"><option value="60">১ মিনিট</option><option value="300">৫ মিনিট</option></select><button id="go">ডেটা এনে বিশ্লেষণ করো</button><p id="status" class="status">Pair লোড হচ্ছে…</p></section><section class="card" id="out" hidden><h2>বিশ্লেষণের ফল</h2><div id="sig" class="signal WAIT">WAIT</div><p id="why" class="muted"></p><div class="grid"><div class="metric">RSI 14<b id="rsi">—</b></div><div class="metric">EMA 9 / 21<b id="ema">—</b></div><div class="metric">MACD<b id="macd">—</b></div></div></section><section class="card"><b>সতর্কতা</b><p class="muted">এটি কেবল টেকনিক্যাল বিশ্লেষণ; জয়ের নিশ্চয়তা নয়। কোনো trade execute করে না। Demo account-এ পরীক্ষা করো।</p></section></main><script>
const $=x=>document.getElementById(x);
function ema(a,p){let k=2/(p+1),v=a[0];for(let i=1;i<a.length;i++)v=a[i]*k+v*(1-k);return v}
function rsi(a,p=14){let g=0,l=0;for(let i=a.length-p;i<a.length;i++){let d=a[i]-a[i-1];if(d>0)g+=d;else l-=d}return l===0?100:100-100/(1+g/l)}
async function load(){try{let r=await fetch('/api/symbols'),d=await r.json();if(!r.ok)throw Error(d.error||'API '+r.status);let arr=d.symbols||[];if(!arr.length)throw Error('Quotex Free instruments পাওয়া যায়নি');$('symbol').innerHTML='';arr.forEach(x=>{let o=document.createElement('option');o.value=x.symbol;o.textContent=(x.name||x.symbol)+' — '+x.symbol;$('symbol').append(o)});$('status').textContent=arr.length+'টি Pair পাওয়া গেছে।'}catch(e){$('status').textContent='Pair load error: '+e.message;$('symbol').innerHTML='<option value="">Pair পাওয়া যায়নি</option>'}}
$('go').onclick=async()=>{let b=$('go');b.disabled=true;b.textContent='বিশ্লেষণ হচ্ছে…';try{let u='/api/candles?symbol='+encodeURIComponent($('symbol').value)+'&tf='+$('tf').value;let r=await fetch(u),d=await r.json();if(!r.ok)throw Error(d.error||'API '+r.status);let rows=d.candles||[],c=rows.map(x=>Number(x.close));if(c.length<30||c.some(x=>!Number.isFinite(x)))throw Error('যথেষ্ট candle data নেই');let e9=ema(c.slice(-60),9),e21=ema(c.slice(-80),21),rv=rsi(c),m=ema(c.slice(-60),12)-ema(c.slice(-60),26),score=(e9>e21?1:-1)+(m>0?1:-1)+(rv>52&&rv<70?1:rv<48&&rv>30?-1:0),s=score>=2&&rv<70?'UP':score<=-2&&rv>30?'DOWN':'WAIT';$('out').hidden=false;$('sig').textContent=s;$('sig').className='signal '+s;$('why').textContent=s==='WAIT'?'ইন্ডিকেটর একমত নয়—অপেক্ষা করো।':'কিছু ইন্ডিকেটর '+s+' দিক সমর্থন করছে; নিশ্চিত পূর্বাভাস নয়।';$('rsi').textContent=rv.toFixed(1);$('ema').textContent=e9.toFixed(5)+' / '+e21.toFixed(5);$('macd').textContent=m.toFixed(6);$('status').textContent='সফলভাবে candle data এসেছে।'}catch(e){$('status').textContent='সমস্যা: '+e.message}finally{b.disabled=false;b.textContent='ডেটা এনে বিশ্লেষণ করো'}};
load();
</script></html>"""

@app.get("/")
def home():
    return Response(PAGE, mimetype="text/html")

@app.get("/api/symbols")
def symbols():
    if not KEY:
        return jsonify(error="Render Environment-এ OTCHARTS_API_KEY সেট করা নেই।"), 500
    try:
        r=requests.get(BASE+"/v1/symbols",headers={"Authorization":"Bearer "+KEY},params={"venue":"quotex"},timeout=20)
        return Response(r.text,status=r.status_code,mimetype="application/json")
    except requests.RequestException as e:
        return jsonify(error=str(e)),502

@app.get("/api/candles")
def candles():
    if not KEY:
        return jsonify(error="Render Environment-এ OTCHARTS_API_KEY সেট করা নেই।"),500
    symbol=request.args.get("symbol","")
    tf=request.args.get("tf","60")
    if not symbol or tf not in {"60","300"}:
        return jsonify(error="Pair বা timeframe সঠিক নয়।"),400
    try:
        r=requests.get(BASE+"/v1/candles",headers={"Authorization":"Bearer "+KEY},
            params={"venue":"quotex","symbol":symbol,"tf":tf,"limit":100},timeout=25)
        return Response(r.text,status=r.status_code,mimetype="application/json")
    except requests.RequestException as e:
        return jsonify(error=str(e)),502

if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",8080)))
