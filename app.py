import os, io, csv, json, math, re
from datetime import datetime, timezone, timedelta
from typing import Optional
import requests
import pandas as pd
import yfinance as yf
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from docx import Document
from docx.shared import Inches, Pt

APP_NAME = "NSE Global Stock Intelligence"
NSE_LIST_URL = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"
CACHE_FILE = "/tmp/nse_universe.csv"
app = FastAPI(title=APP_NAME, version="0.1.0")

def load_universe():
    # Public NSE equity list; access can be restricted or changed by NSE.
    try:
        r = requests.get(NSE_LIST_URL, timeout=20, headers={"User-Agent":"Mozilla/5.0"})
        r.raise_for_status()
        df = pd.read_csv(io.BytesIO(r.content))
        df.columns = [str(c).strip() for c in df.columns]
        symbol_col = next((c for c in df.columns if c.upper() == "SYMBOL"), None)
        name_col = next((c for c in df.columns if "NAME" in c.upper()), None)
        if not symbol_col:
            raise ValueError("NSE symbol column not found")
        out = pd.DataFrame({
            "symbol": df[symbol_col].astype(str).str.strip(),
            "name": df[name_col].astype(str).str.strip() if name_col else ""
        })
        out = out[out.symbol.str.match(r"^[A-Z0-9&_-]+$", na=False)].drop_duplicates("symbol")
        out.to_csv(CACHE_FILE, index=False)
        return out
    except Exception:
        if os.path.exists(CACHE_FILE):
            return pd.read_csv(CACHE_FILE).fillna("")
        return pd.DataFrame(columns=["symbol","name"])

def get_quotes(symbols):
    rows=[]
    if not symbols: return rows
    # Yahoo Finance's .NS endpoint is an unofficial source; availability and terms can change.
    try:
        tickers = [s + ".NS" for s in symbols[:100]]
        data = yf.download(tickers=tickers, period="5d", interval="1d",
                           group_by="ticker", auto_adjust=True, progress=False, threads=True)
        for s in symbols[:100]:
            try:
                close = data[s+".NS"]["Close"].dropna()
                if len(close):
                    price=float(close.iloc[-1])
                    prev=float(close.iloc[-2]) if len(close)>1 else price
                    rows.append({"symbol":s,"price":price,"change_pct":((price/prev)-1)*100 if prev else 0,
                                 "price_date":str(close.index[-1].date()),"status":"indicative"})
            except Exception: pass
    except Exception: pass
    return rows

def score_row(q):
    # Transparent MVP score: price momentum only. Not a validated investment signal.
    momentum=max(-10,min(10,float(q.get("change_pct",0))))
    score=round(50 + momentum*2,1)
    label="Positive" if score>=60 else ("Negative" if score<=40 else "Neutral")
    return {**q,"score":score,"signal":label,"confidence":"Low — price-only MVP"}

def dashboard_data():
    uni=load_universe()
    syms=uni.symbol.tolist()
    quotes=get_quotes(syms)
    name_map=dict(zip(uni.symbol,uni.name))
    items=[score_row({**q,"name":name_map.get(q["symbol"],"")}) for q in quotes]
    items.sort(key=lambda x:x["score"], reverse=True)
    return {"updated_at":datetime.now(timezone.utc).isoformat(),"universe_count":len(uni),
            "quoted_count":len(items),"data_status":"Live/indicative where provider responds; otherwise unavailable",
            "stocks":items}

@app.get("/", response_class=HTMLResponse)
def home():
    return HTMLResponse(open("static/index.html",encoding="utf-8").read())

@app.get("/api/dashboard")
def dashboard():
    return JSONResponse(dashboard_data())

@app.get("/api/search")
def search(q: str = Query("",max_length=50)):
    data=dashboard_data()
    q=q.upper().strip()
    return {"stocks":[x for x in data["stocks"] if q in x["symbol"] or q in x.get("name","").upper()][:50]}

@app.get("/api/report.docx")
def report():
    data=dashboard_data()
    doc=Document()
    sec=doc.sections[0]
    sec.top_margin=Inches(.55); sec.bottom_margin=Inches(.55)
    doc.add_heading("NSE Global Stock Intelligence",0)
    doc.add_paragraph("Daily research snapshot | Generated (UTC): "+data["updated_at"])
    doc.add_paragraph("Coverage universe loaded: "+str(data["universe_count"])+" | Quotes returned: "+str(data["quoted_count"]))
    doc.add_heading("Important data and methodology notice",level=1)
    doc.add_paragraph("This MVP does not aggregate proprietary hedge-fund or brokerage research. Its current score is a simple one-day price-momentum indicator, not a recommendation or investment advice. Prices may be delayed, incomplete or unavailable. Verify all information with the exchange and original research provider.")
    doc.add_heading("Highest-scoring available stocks",level=1)
    table=doc.add_table(rows=1, cols=6)
    table.style="Light Shading Accent 1"
    headers=["Symbol","Company","Price (INR)","1-day change","Score","Data date"]
    for c,h in zip(table.rows[0].cells,headers): c.text=h
    for x in data["stocks"][:50]:
        cells=table.add_row().cells
        vals=[x["symbol"],x.get("name",""),f'{x["price"]:.2f}',f'{x["change_pct"]:.2f}%',str(x["score"]),x["price_date"]]
        for c,v in zip(cells,vals): c.text=str(v)
    doc.add_heading("Source and limitations",level=1)
    doc.add_paragraph("Universe: NSE public equity list endpoint (subject to NSE access and terms). Indicative quote feed: Yahoo Finance/yfinance (unofficial; subject to provider terms and availability). No claim is made that every global analyst, institution, hedge fund or recommendation has been captured.")
    doc.add_paragraph("Before using this report, check source timestamps, corporate actions, liquidity, fundamentals, valuation and independent research. A high score is not a Buy rating.")
    buf=io.BytesIO(); doc.save(buf); buf.seek(0)
    filename="NSE_Global_Intelligence_"+datetime.now().strftime("%Y%m%d")+".docx"
    return StreamingResponse(buf,media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition":f'attachment; filename="{filename}"'})

@app.get("/health")
def health(): return {"ok":True,"service":APP_NAME}
