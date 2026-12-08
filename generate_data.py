"""SmartCart synthetic data generator.
Builds 12 tables (30,000 orders, 1-30 Nov 2026) into ../data as CSV and SQLite. Fixed seed = reproducible.
Run: python src/generate_data.py
"""
import numpy as np, pandas as pd, sqlite3, datetime as dt, pathlib
DATA=pathlib.Path(__file__).resolve().parent.parent/'data';DATA.mkdir(exist_ok=True)
rng=np.random.default_rng(2026)
START=dt.datetime(2026,11,1); DAYS=30; N=30000
SNAP=dt.datetime(2026,12,7,8,0)
# ---------- reference ----------
cities=[ # city,state,tier,region,weight
('Mumbai','Maharashtra',1,'S',8),('Delhi','Delhi',1,'N',9),('Bengaluru','Karnataka',1,'S',8),('Kolkata','West Bengal',1,'E',8),
('Hyderabad','Telangana',1,'S',5),('Chennai','Tamil Nadu',1,'S',4),('Pune','Maharashtra',1,'S',4),
('Jaipur','Rajasthan',2,'N',4),('Lucknow','Uttar Pradesh',2,'N',4),('Ahmedabad','Gujarat',2,'S',4),('Patna','Bihar',2,'E',4),
('Bhubaneswar','Odisha',2,'E',3),('Guwahati','Assam',2,'E',3),('Indore','Madhya Pradesh',2,'N',3),('Nagpur','Maharashtra',2,'S',2.5),
('Coimbatore','Tamil Nadu',2,'S',2.5),('Kochi','Kerala',2,'S',3),
('Durgapur','West Bengal',3,'E',3),('Siliguri','West Bengal',3,'E',3),('Asansol','West Bengal',3,'E',2.5),('Gorakhpur','Uttar Pradesh',3,'N',3),
('Bareilly','Uttar Pradesh',3,'N',3),('Ranchi','Jharkhand',3,'E',3),('Dehradun','Uttarakhand',3,'N',2.5),('Mysuru','Karnataka',3,'S',2.5),('Nashik','Maharashtra',3,'S',2.5)]
cdf=pd.DataFrame(cities,columns=['city','state','tier','region','w']); cdf['p']=cdf.w/cdf.w.sum()
WH=pd.DataFrame({'warehouse_id':[1,2,3],'warehouse_name':['Kolkata Hub','Gurugram Hub','Bengaluru Hub'],'city':['Kolkata','Gurugram','Bengaluru'],'region':['E','N','S'],'ontime_p':[0.84,0.76,0.72]})
CR=pd.DataFrame({'courier_id':[1,2,3,4],'courier_name':['SwiftShip','BlueRoute','QuickKart Express','RapidLine'],'share':[.35,.25,.22,.18],'rto_mult':[.9,1.3,.95,1.15],'dmg_mult':[.8,1.4,1.0,1.2]})
# ---------- products ----------
cat_def={'Jewellery':(110,6.2,.45,'JW',(.50,.66)),'Clothing':(120,6.8,.40,'CL',(.52,.68)),'Electronics Accessories':(90,6.2,.50,'EL',(.55,.72)),'Home Products':(80,6.9,.50,'HM',(.50,.66))}
styles={'Jewellery':(['Oxidised Silver','Kundan','Gold-Plated','Pearl Drop','Rose Gold','Meenakari'],['Earrings','Bracelet','Necklace Set','Anklet','Ring','Jhumka']),
'Clothing':(['Cotton','Linen','Printed','Embroidered','Denim','Fleece'],['Kurti','Shirt','Palazzo','Jacket','Hoodie','T-Shirt']),
'Electronics Accessories':(['Fast-Charge','Braided','Slim','Shockproof','Mini','Pro'],['Type-C Cable','Phone Case','Wireless Earbuds','Power Bank 10000mAh','Screen Guard','Bluetooth Speaker']),
'Home Products':(['Ceramic','Handcrafted','Scented','Boho','Wooden','Minimal'],['Planter','Candle Set','LED String Lights','Cushion Cover','Wall Clock','Storage Basket'])}
cols=['Red','Blue','Black','White','Green','Gold','Pink','Grey']
rows=[];pid=1
for c,(n,mu,sg,pre,mg) in cat_def.items():
    for i in range(n):
        s=rng.choice(styles[c][0]);it=rng.choice(styles[c][1]);col=rng.choice(cols)
        price=float(np.clip(np.round(np.exp(rng.normal(mu,sg))/10)*10-1,99,4999))
        cost=round(price*rng.uniform(*mg),0)
        rows.append((pid,f'{pre}-{i+1:04d}',f'{s} {it} ({col})',c,price,cost));pid+=1
P=pd.DataFrame(rows,columns=['product_id','sku','product_name','category','selling_price','cost_price'])
rank=rng.permutation(len(P))+1; P['pop']=1/rank**0.85
cat_boost=P.category.map({'Jewellery':1.0,'Clothing':1.1,'Electronics Accessories':.9,'Home Products':.85}); P['pop']*=cat_boost; P['pop']/=P['pop'].sum()
# ---------- customers & orders ----------
day_w=np.ones(DAYS)
for d in range(DAYS):
    date=START+dt.timedelta(days=d)
    if date.weekday()>=5: day_w[d]*=1.12
    if 3<=d<=7: day_w[d]*=1.30+0.1*(d-3)      # pre-Diwali ramp (Diwali 8 Nov 2026)
    if d in(8,9): day_w[d]*=0.80               # post-festival dip
    if d>=24: day_w[d]*=1.12                   # month-end / early winter sale
day_w/=day_w.sum(); dcount=rng.multinomial(N,day_w)
hour_w=np.array([1,.6,.4,.3,.3,.5,1,1.6,2.2,2.6,2.8,2.8,2.6,2.5,2.4,2.5,2.7,3,3.6,4.2,4.4,3.8,2.4,1.5]);hour_w/=hour_w.sum()
placed=[]
for d,k in enumerate(dcount):
    hrs=rng.choice(24,size=k,p=hour_w); sec=rng.integers(0,3600,size=k)
    for h,s in zip(hrs,sec): placed.append(START+dt.timedelta(days=d,hours=int(h),seconds=int(s)))
placed=sorted(placed)
n_reg=30000
reg_city=rng.choice(len(cdf),size=n_reg,p=cdf.p)
fn=['Aarav','Priya','Rahul','Sneha','Amit','Pooja','Rohan','Anita','Vikram','Neha','Sourav','Ritu','Imran','Fatima','Arjun','Kavya','Debashis','Mousumi','Sandeep','Tanya','Suman','Ayesha','Manoj','Divya']
ln=['Sharma','Das','Khan','Patel','Singh','Roy','Iyer','Mukherjee','Gupta','Reddy','Ali','Banerjee','Verma','Nair','Ghosh','Mishra']
cust=[];  # registered
sign=rng.integers(0,900,size=n_reg)
for i in range(n_reg):
    c=cdf.iloc[reg_city[i]]
    cust.append((i+1,f'{rng.choice(fn)} {rng.choice(ln)}',c.city,c.state,int(c.tier),(dt.date(2026,11,1)-dt.timedelta(days=int(sign[i]))).isoformat(),0))
reg_w=rng.gamma(4,1,size=n_reg);reg_w/=reg_w.sum()
cat_names=list(cat_def);
Pcat=P.category.values;Ppop=P['pop'].values
line_n=rng.choice([1,2,3,4],size=N,p=[.62,.25,.10,.03])
qty_choices=[1,2,3,4,5,6];qty_p=[.84,.11,.03,.012,.005,.003]
orders=[];lines=[];cust_id=n_reg;oid=1;odid=1
is_guest=rng.random(N)<0.25
for i in range(N):
    if is_guest[i]:
        cust_id+=1;c=cdf.iloc[rng.choice(len(cdf),p=cdf.p)]
        cust.append((cust_id,'Guest Customer',c.city,c.state,int(c.tier),placed[i].date().isoformat(),1));cid=cust_id;tier=int(c.tier);city=c.city;region=c.region
    else:
        j=rng.choice(n_reg,p=reg_w);cid=j+1;r=cust[j];cc=cdf[cdf.city==r[2]].iloc[0];tier=int(cc.tier);city=cc.city;region=cc.region
    pids=rng.choice(len(P),size=line_n[i],replace=False,p=Ppop)
    amt=0;cats=[]
    ls=[]
    for pi in pids:
        q=int(rng.choice(qty_choices,p=qty_p));pr=P.selling_price.iat[pi];amt+=q*pr;cats.append(Pcat[pi]);ls.append((odid,oid,int(P.product_id.iat[pi]),q,pr,q*pr));odid+=1
    lines+=ls
    orders.append(dict(order_id=oid,customer_id=cid,order_date=placed[i],city=city,tier=tier,region=region,order_amount=amt,primary_cat=cats[0],n_lines=len(pids),guest=int(is_guest[i])));oid+=1
O=pd.DataFrame(orders);L=pd.DataFrame(lines,columns=['order_detail_id','order_id','product_id','quantity','unit_price','line_amount'])
# ---------- behaviour ----------
O['payment_mode']=rng.choice(['UPI','Card','COD','Net Banking/Wallet'],size=N,p=[.38,.20,.32,.10])
O['warehouse_id']=O.region.map({'E':1,'N':2,'S':3})
O['courier_id']=rng.choice(CR.courier_id,size=N,p=CR.share)
festive=O.order_date.dt.day.between(4,8).values
status=np.array(['Delivered']*N,dtype=object);reason=np.array([None]*N,dtype=object)
prepaid=(O.payment_mode!='COD').values
pay_fail=prepaid&(rng.random(N)<0.030)
r2=rng.random(N)
oos=(~pay_fail)&(r2<0.016*(1+0.25*festive))
r3=rng.random(N); delayc=(~pay_fail)&(~oos)&(r3<0.0145)
r4=rng.random(N); mind=(~pay_fail)&(~oos)&(~delayc)&(r4<0.017*(1+0.3*(O.payment_mode=='COD').values))
r5=rng.random(N); longd=(~pay_fail)&(~oos)&(~delayc)&(~mind)&(r5<0.0085*(1+0.5*(O.tier==3).values))
cancel=pay_fail|oos|delayc|mind|longd
reason[pay_fail]='Payment Failure';reason[oos]='Out of Stock';reason[delayc]='Delayed Dispatch';reason[mind]='Customer Changed Mind';reason[longd]='Long Delivery Estimate'
status[cancel]='Cancelled'
O['cancel_reason']=reason
# dispatch & delivery
ontime_p=O.warehouse_id.map(dict(zip(WH.warehouse_id,WH.ontime_p))).values-0.10*festive
ontime=rng.random(N)<ontime_p
due=O.order_date+pd.to_timedelta(24,unit='h')
disp=[None]*N;deliv=[None]*N;rto_at=[None]*N;rto_reason=[None]*N;sstat=['']*N;delay_h=np.zeros(N)
rto_base=np.where(prepaid,0.030,0.200)*np.select([O.tier==1,O.tier==2,O.tier==3],[.75,1.0,1.45])
rto_p=rto_base*O.courier_id.map(dict(zip(CR.courier_id,CR.rto_mult))).values
rto=rng.random(N)<rto_p
rr=['Customer Unavailable','Refused at Delivery','Incorrect Address','COD Amount Not Ready','Unreachable Phone']
lagr={1:(2,4),2:(3,6),3:(4,8)}
for i in range(N):
    if status[i]=='Cancelled':
        o=O.order_date.iat[i]
        if reason[i]=='Payment Failure': ca=o+dt.timedelta(minutes=int(rng.integers(2,30)))
        elif reason[i]=='Out of Stock': ca=o+dt.timedelta(hours=float(rng.uniform(4,48)))
        elif reason[i]=='Delayed Dispatch': ca=due.iat[i]+dt.timedelta(hours=float(rng.uniform(2,40)))
        elif reason[i]=='Customer Changed Mind': ca=o+dt.timedelta(hours=float(rng.uniform(1,24)))
        else: ca=o+dt.timedelta(hours=float(rng.uniform(1,12)))
        O.loc[i,'cancel_at']=ca; continue
    d_due=due.iat[i]
    if ontime[i]: dd=O.order_date.iat[i]+dt.timedelta(hours=float(rng.uniform(3,23.5)))
    else: dd=d_due+dt.timedelta(hours=float(rng.uniform(3,76)))
    delay_h[i]=max(0,(dd-d_due).total_seconds()/3600)
    disp[i]=dd
    lo,hi=lagr[int(O.tier.iat[i])]; lag=dt.timedelta(days=float(rng.uniform(lo,hi)))
    if rto[i]:
        rto_at[i]=dd+lag+dt.timedelta(days=float(rng.uniform(2,5)));rto_reason[i]=rr[int(rng.choice(5,p=[.28,.25,.22,.15,.10]))]
        sstat[i]='RTO';status[i]='RTO'
        if rto_at[i]>SNAP: sstat[i]='In Transit';status[i]='Pending';rto_at[i]=None;rto_reason[i]=None
    else:
        deliv[i]=dd+lag;sstat[i]='Delivered'
        if deliv[i]>SNAP: deliv[i]=None;sstat[i]='In Transit';status[i]='Pending'
# stuck orders: convert some delivered/in-transit into awaiting-dispatch / delayed-in-transit backlog
cand=np.where((status=='Delivered')&(O.order_date>=dt.datetime(2026,11,20)))[0]
stuck=rng.choice(cand,size=420,replace=False)
for i in stuck:
    disp[i]=None;deliv[i]=None;sstat[i]='Awaiting Dispatch';status[i]='Pending';delay_h[i]=(SNAP-due.iat[i]).total_seconds()/3600
cand2=np.where((status=='Delivered')&(O.order_date>=dt.datetime(2026,11,5))&(O.order_date<dt.datetime(2026,11,26)))[0]
for i in rng.choice(cand2,size=520,replace=False):
    deliv[i]=None;sstat[i]='In Transit';status[i]='Pending'
O['order_status']=status
for c,v in [('dispatched_at',disp),('delivered_at',deliv),('rto_at',rto_at)]:O[c]=pd.to_datetime(pd.Series(v))
O['rto_reason']=rto_reason;O['ship_status']=sstat;O['dispatch_due']=due;O['dispatch_delay_h']=np.round(delay_h,1)
O['ontime']=np.where(O.dispatched_at.notna(),(O.dispatched_at<=O.dispatch_due).astype(int),np.where(O.order_status=='Pending',0,np.nan))
# ---------- returns ----------
dmg_mult=O.courier_id.map(dict(zip(CR.courier_id,CR.dmg_mult))).values
retp={'Jewellery':.052,'Clothing':.090,'Electronics Accessories':.064,'Home Products':.045}
reasons={'Jewellery':(['Damaged Product','Not as Described','Wrong Item Received','Quality Issue','Changed Mind'],[.30,.26,.12,.20,.12]),
'Clothing':(['Size/Fit Issue','Not as Described','Damaged Product','Wrong Item Received','Quality Issue','Changed Mind'],[.36,.20,.10,.10,.14,.10]),
'Electronics Accessories':(['Damaged Product','Not as Described','Wrong Item Received','Quality Issue','Changed Mind'],[.30,.16,.10,.34,.10]),
'Home Products':(['Damaged Product','Not as Described','Wrong Item Received','Quality Issue','Changed Mind'],[.46,.16,.10,.18,.10])}
Lc=L.merge(P[['product_id','category']],on='product_id')
rets=[];rid=1
deliv_idx=np.where(O.delivered_at.notna())[0]
byorder=Lc.groupby('order_id')
for i in deliv_idx:
    oidx=O.order_id.iat[i];ls=byorder.get_group(oidx);pc=O.primary_cat.iat[i]
    if rng.random()<retp[pc]*dmg_mult[i]*(1.0 if rng.random()>0 else 1):
        l=ls.iloc[int(rng.integers(len(ls)))];cat=l.category
        rs,pp=reasons[cat];reas=str(rng.choice(rs,p=pp))
        ra=O.delivered_at.iat[i]+dt.timedelta(days=float(rng.uniform(0.5,7)))
        if ra>SNAP: continue
        u=rng.random()
        if u<.07: st='Rejected';pu=None
        else:
            pu=ra+dt.timedelta(days=float(rng.uniform(1,4)))
            if pu>SNAP: st='Approved - Pickup Pending';pu=None
            elif rng.random()<.07: st='Pickup Done - Refund Pending'
            else: st='Closed'
        if st=='Rejected': pu=None
        rets.append((rid,int(l.order_detail_id),oidx,ra,reas,st,pu,int(l.quantity)));rid+=1
R=pd.DataFrame(rets,columns=['return_id','order_detail_id','order_id','requested_at','return_reason','return_status','pickup_at','return_qty'])
R['category']=R.order_detail_id.map(Lc.set_index('order_detail_id').category)
O['returned']=O.order_id.isin(R[R.return_status!='Rejected'].order_id).astype(int)
# ---------- refunds ----------
rf=[];fid=1;amt_by_line=L.set_index('order_detail_id').line_amount
def pdays(mu,sg): return float(np.clip(rng.lognormal(np.log(mu),sg),0.5,40))
for _,r in R.iterrows():
    if r.return_status in('Rejected','Approved - Pickup Pending'):continue
    ini=r.pickup_at+dt.timedelta(days=float(rng.uniform(.5,2)));d=pdays(11.0,.45)
    paid=ini+dt.timedelta(days=d)
    st='Paid' if paid<=SNAP else ('Approved' if rng.random()<.6 else 'Pending')
    if r.return_status=='Pickup Done - Refund Pending' and st=='Paid': st='Pending';paid=None
    rf.append((fid,int(r.order_id),int(r.return_id),'Return',float(amt_by_line[r.order_detail_id]),st,ini,paid if st=='Paid' else None));fid+=1
for i in np.where((status=='Cancelled')&prepaid&(O.cancel_reason!='Payment Failure').values)[0]:
    ini=O.cancel_at.iat[i]+dt.timedelta(hours=float(rng.uniform(1,12)));paid=ini+dt.timedelta(days=pdays(5.0,.4))
    st='Paid' if paid<=SNAP else 'Pending'
    rf.append((fid,int(O.order_id.iat[i]),None,'Cancellation',float(O.order_amount.iat[i]),st,ini,paid if st=='Paid' else None));fid+=1
for i in np.where((O.order_status=='RTO').values&prepaid)[0]:
    ini=O.rto_at.iat[i]+dt.timedelta(days=float(rng.uniform(1,3)));paid=ini+dt.timedelta(days=pdays(8.0,.4))
    st='Paid' if paid<=SNAP else 'Pending'
    rf.append((fid,int(O.order_id.iat[i]),None,'RTO',float(O.order_amount.iat[i]),st,ini,paid if st=='Paid' else None));fid+=1
RF=pd.DataFrame(rf,columns=['refund_id','order_id','return_id','refund_type','refund_amount','refund_status','initiated_at','paid_at'])
RF['refund_ref']=['RF'+str(20260000000+int(x)*7919) for x in RF.refund_id]
# ---------- payments ----------
pay=[]
for i in range(N):
    m=O.payment_mode.iat[i];s=status[i]
    if m=='COD': ps='COD Collected' if s=='Delivered' else ('COD Not Collected' if s in('RTO','Cancelled') else 'COD Pending')
    else: ps='Failed' if reason[i]=='Payment Failure' else 'Success'
    pay.append((i+1,int(O.order_id.iat[i]),O.order_amount.iat[i],m,ps))
PAY=pd.DataFrame(pay,columns=['payment_id','order_id','amount','payment_mode','payment_status'])
# ---------- inventory ----------
units=L.merge(O[['order_id','order_status']],on='order_id');sold=units[units.order_status!='Cancelled'].groupby('product_id').quantity.sum().reindex(P.product_id).fillna(0).values
reserved=units[units.order_status=='Pending'].groupby('product_id').quantity.sum().reindex(P.product_id).fillna(0).values.astype(int)
reorder=np.maximum(10,np.round(sold/30*7)).astype(int)
mult=rng.choice([0,0.4,0.8,1.5,3,5],size=len(P),p=[.035,.07,.06,.20,.35,.285])
avail=np.round(reorder*mult+rng.integers(0,6,size=len(P))*(mult>0)).astype(int)
INV=pd.DataFrame({'product_id':P.product_id,'available_stock':avail,'reserved_stock':reserved,'reorder_level':reorder,'last_updated':SNAP})
mism=rng.random(len(P))<(0.095+0.5*P['pop'].values/P['pop'].max()*0.1)
sysq=avail+reserved;phys=sysq+np.where(mism,rng.choice([-1,1],size=len(P))*rng.integers(1,16,size=len(P)),0);phys=np.maximum(phys,0)
AUD=pd.DataFrame({'audit_id':range(1,len(P)+1),'product_id':P.product_id,'audit_date':[(dt.date(2026,11,20)+dt.timedelta(days=int(x))).isoformat() for x in rng.integers(0,10,size=len(P))],'system_stock':sysq,'physical_stock':phys})
AUD['match']=(AUD.system_stock==AUD.physical_stock).astype(int)
# ---------- tables out ----------
CUST=pd.DataFrame(cust,columns=['customer_id','customer_name','city','state','city_tier','registered_on','is_guest'])
ORD=O[['order_id','customer_id','order_date','order_amount','payment_mode','order_status','cancel_reason','cancel_at','warehouse_id','courier_id']].copy()
SH=O.loc[O.order_status!='Cancelled',['order_id','courier_id','warehouse_id','dispatch_due','dispatched_at','delivered_at','rto_at','ship_status','rto_reason','dispatch_delay_h']].copy()
SH.insert(0,'shipment_id',range(1,len(SH)+1)); SH=SH.rename(columns={'ship_status':'shipment_status'})
PR=P[['product_id','sku','product_name','category','selling_price','cost_price']]
R2=R[['return_id','order_detail_id','order_id','requested_at','return_reason','return_status','pickup_at','return_qty']]
tabs=dict(customers=CUST,products=PR,warehouses=WH.drop(columns=['ontime_p']),couriers=CR[['courier_id','courier_name']],orders=ORD,order_details=L,payments=PAY,inventory=INV,stock_audit=AUD.drop(columns=['match']),shipments=SH,returns=R2,refunds=RF)
con=sqlite3.connect(str(DATA/'smartcart.db'))
for k,v in tabs.items():
    v2=v.copy()
    for c in v2.columns:
        if str(v2[c].dtype).startswith('datetime'): v2[c]=v2[c].dt.strftime('%Y-%m-%d %H:%M:%S')
    v2.to_csv(str(DATA/f'{k}.csv'),index=False); v2.to_sql(k,con,if_exists='replace',index=False)
con.close()
# flat file for Excel/Power BI
print(O.order_status.value_counts());print('rev',O.order_amount.sum(),'aov',O.order_amount.mean())
print('cancel%',(O.order_status=='Cancelled').mean(),'dispatched',O.dispatched_at.notna().sum(),'RTO%',(O.order_status=='RTO').sum()/O.dispatched_at.notna().sum())
print('deliv',O.delivered_at.notna().sum(),'returns',len(R),'ret%',(O.returned.sum()/O.delivered_at.notna().sum()))
print('ontime',O.ontime.mean(),'acc',AUD.match.mean(),'refund d',((RF.paid_at-RF.initiated_at).dt.total_seconds()/86400).mean())
print(RF.refund_status.value_counts(),len(RF),'cust',len(CUST))
