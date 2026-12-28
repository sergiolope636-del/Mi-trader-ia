import os, requests
from flask import Flask, request, jsonify
app = Flask(__name__)
ACTIVOS = {
"EURUSD=X":("EUR/USD OTC","OTC"),"GBPUSD=X":("GBP/USD OTC","OTC"),"USDJPY=X":("USD/JPY OTC","OTC"),"AUDUSD=X":("AUD/USD OTC","OTC"),"USDCAD=X":("USD/CAD OTC","OTC"),"USDCHF=X":("USD/CHF OTC","OTC"),"NZDUSD=X":("NZD/USD OTC","OTC"),"EURGBP=X":("EUR/GBP OTC","OTC"),"EURJPY=X":("EUR/JPY OTC","OTC"),"GBPJPY=X":("GBP/JPY OTC","OTC"),"AUDJPY=X":("AUD/JPY OTC","OTC"),"EURAUD=X":("EUR/AUD OTC","OTC"),"GBPAUD=X":("GBP/AUD OTC","OTC"),"EURCAD=X":("EUR/CAD OTC","OTC"),"GBPCAD=X":("GBP/CAD OTC","OTC"),"AUDCAD=X":("AUD/CAD OTC","OTC"),"CHFJPY=X":("CHF/JPY OTC","OTC"),"CADJPY=X":("CAD/JPY OTC","OTC"),"EURCHF=X":("EUR/CHF OTC","OTC"),"GBPCHF=X":("GBP/CHF OTC","OTC"),"NZDJPY=X":("NZD/JPY OTC","OTC"),
"BTC-USD":("BTC/USD","Cripto"),"ETH-USD":("ETH/USD","Cripto"),"SOL-USD":("SOL/USD","Cripto"),"XRP-USD":("XRP/USD","Cripto"),"DOGE-USD":("DOGE/USD","Cripto"),"ADA-USD":("ADA/USD","Cripto"),"SUI-USD":("SUI/USD","Cripto"),"ONDO-USD":("ONDO/USD","Cripto"),"BNB-USD":("BNB/USD","Cripto"),"LTC-USD":("LTC/USD","Cripto"),"LINK-USD":("LINK/USD","Cripto"),"AVAX-USD":("AVAX/USD","Cripto"),"DOT-USD":("DOT/USD","Cripto"),"NEAR-USD":("NEAR/USD","Cripto"),"PEPE-USD":("PEPE/USD","Cripto"),"RENDER-USD":("RENDER/USD","Cripto"),"FET-USD":("FET/USD","Cripto"),"SHIB-USD":("SHIB/USD","Cripto"),"TRX-USD":("TRX/USD","Cripto"),"XLM-USD":("XLM/USD","Cripto"),"HBAR-USD":("HBAR/USD","Cripto"),"FIL-USD":("FIL/USD","Cripto"),"APT-USD":("APT/USD","Cripto"),"ARB-USD":("ARB/USD","Cripto"),"OP-USD":("OP/USD","Cripto"),"INJ-USD":("INJ/USD","Cripto"),"SEI-USD":("SEI/USD","Cripto"),"WLD-USD":("WLD/USD","Cripto"),
"^GSPC":("S&P 500","Indices"),"^IXIC":("NASDAQ","Indices"),"^DJI":("Dow Jones","Indices"),"^GDAXI":("DAX","Indices"),"^FTSE":("FTSE 100","Indices"),"^N225":("Nikkei 225","Indices"),"^HSI":("Hang Seng","Indices"),"^FCHI":("CAC 40","Indices"),
"GC=F":("Oro","Materias"),"SI=F":("Plata","Materias"),"CL=F":("Petroleo","Materias"),"NG=F":("Gas Natural","Materias"),"HG=F":("Cobre","Materias"),"PL=F":("Platino","Materias"),"KC=F":("Cafe","Materias"),"CC=F":("Cacao","Materias")}
def precios(s):
 r=requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?interval=1m&range=1d",headers={"User-Agent":"Mozilla/5.0"},timeout=10)
 d=r.json()["chart"]["result"][0]["indicators"]["quote"][0]["close"]
 return [x for x in d if x is not None]
def ema(v,n):
 k=2/(n+1);e=v[0]
 for x in v[1:]:e=x*k+e*(1-k)
 return e
def rsi(v,n=14):
 g=l=0
 for i in range(-n,0):
  d=v[i]-v[i-1]
  g+=max(d,0);l+=max(-d,0)
 return 100 if l==0 else 100-100/(1+(g/n)/(l/n))
@app.route("/analizar",methods=["POST"])
def analizar():
 d=request.get_json(force=True);s=d["simbolo"];est=d.get("estrategia","Tendencia")
 try:
  v=precios(s)
  if len(v)<30:raise ValueError("Sin datos")
  p=v[-1];r=rsi(v);sma=sum(v[-20:])/20
  macd=ema(v,12)-ema(v,26);des=(sum((x-sma)**2 for x in v[-20:])/20)**.5
  sup,inf=sma+2*des,sma-2*des;puntos=0
  puntos+=1 if r>50 else -1
  puntos+=1 if p>sma else -1
  puntos+=1 if macd>0 else -1
  puntos+=1 if p>(sup+inf)/2 else -1
  if est=="Impulso":puntos+=2 if v[-1]>v[-5] else -2
  elif est=="Rebote":puntos+=2 if r<35 else -2 if r>65 else 0
  elif est=="Ruptura":puntos+=2 if p>=max(v[-20:-1]) else -2 if p<=min(v[-20:-1]) else 0
  else:puntos+=2 if ema(v,9)>ema(v,21) else -2
  sube=puntos>=0;conf=min(97,55+abs(puntos)*7)
  return jsonify(activo=ACTIVOS[s][0],direccion="CALL" if sube else "PUT",confianza=conf,rsi=round(r,1),sma=round(sma,5),macd=round(macd,5),bollinger=f"{inf:.5f} - {sup:.5f}",precio=p,estrategia=est,vencimiento=d.get("vencimiento","1 min"))
 except Exception as e:return jsonify(error=str(e)),400
@app.route("/")
def inicio():
 return PAGINA.replace("__A__",str([{"s":s,"n":n,"c":c} for s,(n,c) in ACTIVOS.items()]))
PAGINA="""<!doctype html><html lang=es><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Mi Trade IA</title><style>
body{background:#0b1220;color:#fff;font-family:Arial;margin:0;padding:16px}h1{text-align:center}.stats,.tabs,.estr{display:flex;gap:6px}.stats div{flex:1;background:#16213a;border-radius:12px;padding:12px;text-align:center}button{border:0;border-radius:20px;padding:10px}.tabs button,.estr button{flex:1}.on{background:#e11d48;color:#fff}input{width:100%;padding:12px;border-radius:10px;border:0;box-sizing:border-box;margin:10px 0}.lista{max-height:280px;overflow:auto}.lista button{display:block;width:100%;text-align:left;background:#16213a;color:#fff;margin:5px 0;border-radius:10px;padding:13px}.lista .on{background:#e11d48}#analizar{width:100%;background:#e11d48;color:#fff;font-size:18px;margin-top:14px;padding:16px}#res{background:#16213a;border-radius:12px;padding:16px;margin-top:14px;text-align:center}.nieve{position:fixed;top:-10px;animation:cae linear infinite;pointer-events:none}@keyframes cae{to{transform:translateY(110vh)}}
</style></head><body><h1>Mi Trade IA</h1><div class=stats><div>Positivas<br><b id=pos>0</b></div><div>Negativas<br><b id=neg>0</b></div><div>% Acierto<br><b id=pct>0%</b></div></div><div class=tabs id=tabs></div><input id=buscar placeholder='Buscar activo...'><div class=lista id=lista></div><label>Vencimiento: <b id=vtxt>1 min</b></label><input type=range id=venc min=0 max=5 value=2><div class=estr id=estr></div><button id=analizar>Analizar el mercado</button><div id=res>Escoge un activo y analiza</div>
<script>
const A=__A__;let cat='OTC',sel=A[0].s,est='Tendencia',ult=null;const VEN=['15s','30s','1 min','2 min','5 min','15 min'];
let h=JSON.parse(localStorage.getItem('h')||'[]');
for(let i=0;i<40;i++){let n=document.createElement('div');n.className='nieve';n.textContent='❄';n.style.left=Math.random()*100+'vw';n.style.animationDuration=5+Math.random()*6+'s';document.body.appendChild(n)}
function stats(){let p=h.filter(x=>x.r=='Positiva').length,n=h.length-p;pos.textContent=p;neg.textContent=n;pct.textContent=(h.length?Math.round(p/h.length*100):0)+'%'}
function pintar(){tabs.innerHTML=['OTC','Cripto','Indices','Materias'].map(c=>`<button class="${c==cat?'on':''}" onclick="cat='${c}';pintar()">${c}</button>`).join('');let q=buscar.value.toLowerCase();lista.innerHTML=A.filter(a=>a.c==cat&&a.n.toLowerCase().includes(q)).map(a=>`<button class="${a.s==sel?'on':''}" onclick="sel='${a.s}';pintar()">${a.n}</button>`).join('');estr.innerHTML=['Tendencia','Impulso','Rebote','Ruptura'].map(e=>`<button class="${e==est?'on':''}" onclick="est='${e}';pintar()">${e}</button>`).join('');stats()}
buscar.oninput=pintar;venc.oninput=()=>vtxt.textContent=VEN[venc.value];
function marcar(r){h.push({...ult,r});localStorage.setItem('h',JSON.stringify(h));stats();res.innerHTML+='<p>Marcada: '+r+'</p>'}
function historial(){res.innerHTML='<h3>Historial</h3>'+(h.slice().reverse().map(x=>`<p>${x.activo} ${x.direccion} ${x.confianza}% - ${x.r}</p>`).join('')||'Sin registros')}
analizar.onclick=async()=>{res.textContent='Analizando...';let r=await fetch('/analizar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({simbolo:sel,estrategia:est,vencimiento:VEN[venc.value]})});let d=await r.json();ult=d;res.innerHTML=d.error?'Error: '+d.error:`<h2>${d.activo}</h2><h1 style="color:${d.direccion=='CALL'?'#22c55e':'#ef4444'}">${d.direccion=='CALL'?'⬆ Subida':'⬇ Bajada'}</h1><p>Confianza ${d.confianza}%</p><p>RSI: ${d.rsi}<br>Tendencia SMA: ${d.sma}<br>MACD: ${d.macd}<br>Bollinger: ${d.bollinger}<br>Precio: ${d.precio}</p><p>${d.estrategia} | ${d.vencimiento}</p><button onclick="marcar('Positiva')">Positiva</button> <button onclick="marcar('Negativa')">Negativa</button><br><br><button onclick="analizar.click()">Nuevo analisis</button> <button onclick="historial()">Ver historial</button>`};
pintar();
</script></body></html>"""
if __name__=="__main__":app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
