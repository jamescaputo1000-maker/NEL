"""Independent US equity TI65 top-50 scan. No Stockbee Google Sheet dependency."""
import json,os,sys,time
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import pandas as pd
import yfinance as yf
from tradingview_screener import Query,Column
OUT=Path('outputs/stockbee50');OUT.mkdir(parents=True,exist_ok=True)
# Broad US common stock universe. TradingView is used only for universe metadata.
q=(Query().select('name','description','exchange','type','close','volume','average_volume_10d_calc','industry')
   .where(Column('exchange').isin(['NASDAQ','NYSE','AMEX']),Column('type')=='stock',Column('close')>2)
   .limit(12000))
_,df=q.get_scanner_data()
df=df.drop_duplicates('name')
df=df[~df['name'].astype(str).str.contains(r'[^A-Z0-9.\-]',regex=True)]
symbols=df['name'].astype(str).tolist();metadata=df.set_index('name').to_dict('index')
rows=[];errors=0;asofs=[]
for start in range(0,len(symbols),80):
 batch=symbols[start:start+80]
 try: hist=yf.download(batch,period='11mo',interval='1d',auto_adjust=True,group_by='ticker',threads=True,progress=False)
 except Exception as e:print('Batch failure',e);errors+=len(batch);continue
 for ticker in batch:
  try:
   x=hist[ticker] if isinstance(hist.columns,pd.MultiIndex) else hist
   x=x.dropna(subset=['Close','High','Low','Volume']);x=x[x['Volume']>0]
   if len(x)<140:continue
   c=x['Close'].astype(float);v=x['Volume'].astype(float)
   if c.iloc[-1]<2:continue
   dollar=float((c.tail(30)*v.tail(30)).mean())
   shares=float(v.tail(10).mean())
   if dollar<5e6 or shares<100000:continue
   ti65=float(c.tail(7).mean()/c.tail(65).mean())
   mdt=float(c.iloc[-1]/c.tail(126).mean())
   adr=float(((x['High']-x['Low'])/x['Low']).tail(14).mean()*100)
   stamp=str(x.index[-1].date());asofs.append(stamp)
   rows.append(dict(ticker=ticker,industry=str(metadata[ticker].get('industry') or ''),close=float(c.iloc[-1]),ti65=ti65,mdt=mdt,dollar_volume=dollar,avg_shares=shares,adr_pct=adr,date=stamp))
  except Exception as e:errors+=1
 print(f'Processed {min(start+80,len(symbols))}/{len(symbols)}',flush=True)
# Enforce one completed close across all names; never mix dates.
if not asofs:raise RuntimeError('No valid data returned')
from collections import Counter
asof=Counter(asofs).most_common(1)[0][0]
rows=[r for r in rows if r['date']==asof]
if len(rows)<300:raise RuntimeError(f'Only {len(rows)} eligible names on {asof}; refusing to overwrite previous output')
rows.sort(key=lambda r:r['ti65'],reverse=True)
selected=rows[:50]
for i,r in enumerate(selected,1):r['rank']=i
payload=dict(asof=asof,generated_at=datetime.now(timezone.utc).isoformat(),method='TI65 SMA7/SMA65',scanned=len(symbols),eligible=len(rows),errors=errors,stocks=selected)
(OUT/f'{asof}.json').write_text(json.dumps(payload,indent=2,allow_nan=False))
(OUT/'latest.json').write_text(json.dumps(payload,indent=2,allow_nan=False))
pd.DataFrame(selected).to_csv(OUT/f'{asof}.csv',index=False)
print('Saved',asof,len(selected),'of',len(rows),'eligible')
