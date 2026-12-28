import csv, datetime, collections, sqlite3, pathlib, xlsxwriter
from decimal import Decimal as D
root=pathlib.Path(__file__).resolve().parent
orders=list(csv.DictReader(open(root/'data/orders.csv')))
prod=list(csv.DictReader(open(root/'data/products.csv')))
assert len(orders)==240 and len({o['Order_ID'] for o in orders})==240
products={p['Product_ID']:p for p in prod}
rows=[]
for o in orders:
 p=products[o['Product_ID']]; d=D(o['Discount_Pct']); q=int(o['Quantity']); assert q>0 and 0<=d<=100
 price=D(p['Unit_Price_INR']);cost=D(p['Unit_Cost_INR']);gross=q*price;net=(gross*(1-d/100)).quantize(D('.01'));profit=net-q*cost
 rows.append([o['Order_ID'],datetime.datetime.fromisoformat(o['Order_Date']),o['Region'],o['Channel'],o['Product_ID'],q,int(d),p['Product_Name'],p['Category'],price,cost,gross,net,profit])
tot=[sum(r[12] for r in rows),sum(r[13] for r in rows),len(rows)]
db=sqlite3.connect(root/'data/retail_sales.sqlite')
# Build database if it is absent; these fields are sourced from supplied CSVs.
db.executescript('''CREATE TABLE IF NOT EXISTS products (product_id TEXT PRIMARY KEY,product_name TEXT,category TEXT,unit_price_inr REAL,unit_cost_inr REAL);
CREATE TABLE IF NOT EXISTS orders (order_id TEXT PRIMARY KEY,order_date TEXT,region TEXT,channel TEXT,product_id TEXT REFERENCES products(product_id),quantity INTEGER,discount_pct REAL);''')
db.executemany('INSERT OR IGNORE INTO products VALUES (?,?,?,?,?)',[(p['Product_ID'],p['Product_Name'],p['Category'],float(p['Unit_Price_INR']),float(p['Unit_Cost_INR'])) for p in prod])
db.executemany('INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?,?)',[(o['Order_ID'],o['Order_Date'],o['Region'],o['Channel'],o['Product_ID'],int(o['Quantity']),float(o['Discount_Pct'])) for o in orders])
db.commit()
check=db.execute("select round(sum(o.quantity*p.unit_price_inr*(1-discount_pct/100.0)),2),round(sum(o.quantity*(p.unit_price_inr*(1-discount_pct/100.0)-p.unit_cost_inr)),2),count(*) from orders o join products p using(product_id)").fetchone()
assert [float(x) for x in tot]==list(check), (tot,check)
w=xlsxwriter.Workbook(root/'Retail-Sales-Analysis.xlsx')
w.set_properties({"title":"Retail Sales & Profit Analysis","comments":"AI-assisted worked example; synthetic data."})
navy='#233A59'; purple='#6C53A7'; teal='#147D82'; light='#EDF3F7'; green='#DAF1E7'; text='#29384A'
base={'font_name':'Calibri','font_color':text,'font_size':11}
fmt=lambda **kwargs:w.add_format(base|kwargs)
title=fmt(font_size=22,bold=True,font_color='white',bg_color=navy,valign='vcenter')
sub=fmt(font_size=11,font_color='#52647A',italic=True,text_wrap=True,valign='vcenter')
section=fmt(bold=True,font_color='white',bg_color=navy)
header=fmt(bold=True,font_color='white',bg_color=purple,text_wrap=True,valign='vcenter')
money=fmt(num_format='₹#,##0.00;[Red](₹#,##0.00)')
number=fmt(num_format='#,##0')
pct=fmt(num_format='0.00%')
datefmt=fmt(num_format='yyyy-mm-dd')
desc=fmt(text_wrap=True,valign='top')
kpi_lbl=fmt(bold=True,font_color='white',bg_color=teal,align='center',valign='vcenter')
def kpi_val(code):return fmt(bold=True,font_size=20,bg_color=green,font_color=navy,num_format=code,align='center',valign='vcenter')
dash=w.add_worksheet('Dashboard'); guide=w.add_worksheet('Start Here'); ows=w.add_worksheet('Orders'); pws=w.add_worksheet('Products'); sums=w.add_worksheet('Summaries'); qa=w.add_worksheet('Data Checks')
for sh in [dash,guide,ows,pws,sums,qa]:
 sh.hide_gridlines(2); sh.set_tab_color(teal if sh==dash else purple)
dash.set_column('A:L',13);dash.set_row(0,38);dash.merge_range('A1:L1','RETAIL SALES | Performance Dashboard',title)
dash.merge_range('A2:L2','Synthetic practice data · Sep–Nov 2026 · 3 cities · Excel + SQLite',sub)
for label,lr,vr,fm,form,cache in [
 ('NET SALES','A4:C4','A5:C6',kpi_val('₹#,##0.00'),'=SUM(Orders!M2:M241)',float(tot[0])),
 ('GROSS PROFIT','D4:F4','D5:F6',kpi_val('₹#,##0.00'),'=SUM(Orders!N2:N241)',float(tot[1])),
 ('ORDERS','G4:I4','G5:I6',kpi_val('#,##0'),'=COUNTA(Orders!A2:A241)',tot[2]),
 ('GROSS MARGIN','J4:L4','J5:L6',kpi_val('0.00%'),'=IFERROR(D5/A5,0)',float(tot[1]/tot[0]))]:
 dash.merge_range(lr,label,kpi_lbl); dash.merge_range(vr,'',fm);dash.write_formula(vr.split(':')[0],form,fm,cache)
headers=['Order_ID','Order_Date','Region','Channel','Product_ID','Quantity','Discount_Pct','Product_Name','Category','Unit_Price_INR','Unit_Cost_INR','Gross_Sales_INR','Net_Sales_INR','Profit_INR']
ows.set_column('A:A',12);ows.set_column('B:B',13);ows.set_column('C:E',14);ows.set_column('F:G',12);ows.set_column('H:I',21);ows.set_column('J:N',18);ows.freeze_panes(1,5)
pws.set_column('A:A',15);pws.set_column('B:C',24);pws.set_column('D:E',18)
pws.add_table(0,0,len(prod),4,{'columns':[{'header':x} for x in prod[0]],'style':'Table Style Medium 9'})
for i,p in enumerate(prod,1):
 pws.write_row(i,0,[p['Product_ID'],p['Product_Name'],p['Category']]);pws.write_number(i,3,float(p['Unit_Price_INR']),money);pws.write_number(i,4,float(p['Unit_Cost_INR']),money)
ows.add_table(0,0,len(rows),len(headers)-1,{'columns':[{'header':h} for h in headers],'style':'Table Style Medium 9'})
for i,r in enumerate(rows,1):
 e=i+1
 for j,val in enumerate(r[:7]):
  if j==1:ows.write_datetime(i,j,val,datefmt)
  else:ows.write(i,j,val)
 for j,col in enumerate(range(2,6),7):
  val=r[j];ows.write_formula(i,j,f'=VLOOKUP(E{e},Products!$A$2:$E$9,{col},FALSE)',money if j>=9 else None,float(val) if j>=9 else val)
 for j,formula in enumerate([f'=F{e}*J{e}',f'=ROUND(L{e}*(1-G{e}/100),2)',f'=ROUND(M{e}-F{e}*K{e},2)'],11):
  ows.write_formula(i,j,formula,money,float(r[j]))
sums.set_column('A:A',25);sums.set_column('B:B',13);sums.set_column('C:D',19);sums.set_column('E:E',15);sums.freeze_panes(2,0)
sums.merge_range('A1:E1','Formula-based analysis tables',title);sums.set_row(0,32)
ranges={}
for key,vals,index,col,start in [
 ('Month',[datetime.datetime(2026,m,1) for m in (9,10,11)],1,'B',2),
 ('Region',sorted({r[2] for r in rows}),2,'C',9),
 ('Category',sorted({r[8] for r in rows}),8,'I',16),
 ('Product',sorted({r[7] for r in rows},key=lambda v:-sum(r[12] for r in rows if r[7]==v)),7,'H',23),
 ('Channel',sorted({r[3] for r in rows}),3,'D',35),
 ('Discount',sorted({r[6] for r in rows}),6,'G',41)]:
 sums.merge_range(start-1,0,start-1,4,key+' performance',section)
 sums.write_row(start,0,[key,'Orders','Net Sales','Gross Profit','Margin'],header)
 for i,val in enumerate(vals,start+1):
  n=i+1
  group=[r for r in rows if (r[1].year,r[1].month)==(val.year,val.month)] if key=='Month' else [r for r in rows if r[index]==val]
  amount=sum(r[12] for r in group); profit=sum(r[13] for r in group)
  if key=='Month':
   sums.write_datetime(i,0,val,fmt(num_format='mmm yyyy')); crit=f'Orders!$B$2:$B$241,">="&A{n},Orders!$B$2:$B$241,"<"&EDATE(A{n},1)'
   formulas=[f'=COUNTIFS({crit})',f'=SUMIFS(Orders!$M$2:$M$241,{crit})',f'=SUMIFS(Orders!$N$2:$N$241,{crit})']
  else:
   sums.write(i,0,val)
   crit=f'Orders!${col}$2:${col}$241,A{n}'
   formulas=[f'=COUNTIF({crit})',f'=SUMIF({crit.split(",")[0]},A{n},Orders!$M$2:$M$241)',f'=SUMIF({crit.split(",")[0]},A{n},Orders!$N$2:$N$241)']
  for j,formula,cache,fm in zip([1,2,3,4],formulas+[f'=IFERROR(D{n}/C{n},0)'],[len(group),amount,profit,profit/amount],[number,money,money,pct]):sums.write_formula(i,j,formula,fm,float(cache))
 ranges[key]=(start+1,start+len(vals))
 sums.conditional_format(start+1,4,start+len(vals),4,{'type':'data_bar','bar_color':'#95C7B3'})
def chart(kind,group,cols,heading,place,axis_pct=False):
 c=w.add_chart({'type':kind});lo,hi=ranges[group]
 if group=='Product':hi=lo+4
 for j in cols:
  c.add_series({'name':['Summaries',lo-1,j],'categories':['Summaries',lo,0,hi,0],'values':['Summaries',lo,j,hi,j],'fill':{'color':teal if j!=3 else purple},'line':{'color':teal if j!=3 else purple,'width':2.3},'marker':{'type':'circle','size':6} if kind=='line' else {'type':'none'}})
 c.set_title({'name':heading,'name_font':{'size':12,'bold':True,'color':navy}});c.set_legend({'position':'bottom'} if len(cols)>1 else {'none':True})
 c.set_chartarea({'border':{'none':True},'fill':{'color':'white'}});c.set_plotarea({'border':{'none':True}})
 if axis_pct:c.set_y_axis({'num_format':'0%','min':0})
 elif kind=='bar':c.set_x_axis({'num_format':'₹#,##0'})
 else:c.set_y_axis({'num_format':'₹#,##0','min':0})
 c.set_size({'width':555,'height':275});dash.insert_chart(place,c,{'x_offset':4,'y_offset':4})
chart('line','Month',[2,3],'Monthly sales and gross profit','A8')
chart('column','Region',[2,3],'Region performance','G8')
chart('bar','Product',[2],'Top five products by net sales','A23')
chart('column','Discount',[4],'Gross margin by discount %','G23',True)
dash.set_row(38,35);dash.merge_range('A39:L39','Interpretation: Hyderabad leads revenue; November revenue peaks, but its margin is lower than October. Discount groups differ by product mix, so do not infer causation.',sub)
guide.set_column('A:A',28);guide.set_column('B:B',105);guide.set_row(0,35);guide.merge_range('A1:B1','Start here | Learn the analysis',title)
for i,(a,b) in enumerate([
 ('Scope','240 fictional orders, 8 products, three cities. This workbook is a worked AI-assisted practice reference, not a real business case.'),
 ('Step 1: Inspect','Orders A:G are original input; Products A:E are lookup data. Data Checks verifies order count, duplicated IDs, join matches and invalid values.'),
 ('Step 2: Lookup','In the starter workbook, type =VLOOKUP(E2,Products!$A$2:$E$9,2,FALSE) in H2. In I2, change 2 to 3; in J2 and K2 use 4 and 5. Drag down.'),
 ('Step 3: Calculate','L2 = F2*J2; M2 = ROUND(L2*(1-G2/100),2); N2 = ROUND(M2-F2*K2,2). Discount_Pct stores 5 as 5%, not 0.05.'),
 ('Step 4: Summarize','Use SUM, COUNTIF, SUMIF, SUMIFS to calculate each category, or independently recreate using PivotTables. The workbook uses formula summaries, not PivotTables.'),
 ('Step 5: Reconcile','Execute SQL script in DB Browser for SQLite. Compare order count, net sales, gross profit and margin with Dashboard.'),
 ('Step 6: Explain','Why do margin percentages need total profit divided by total sales? Which city leads? Which discount group has the least margin? Explain without looking.'),
 ('Interview readiness','Reproduce formulas and SQL first. Be honest about AI-assisted reference work. No claim of real business results, Power BI work or independent authorship.')
],2):
 guide.write(i,0,a,section);guide.write(i,1,b,desc);guide.set_row(i,46)
qa.set_column('A:A',33);qa.set_column('B:C',19);qa.set_column('D:D',60);qa.merge_range('A1:D1','Data quality & reconciliation',title)
qa.write_row(2,0,['Check','Actual','Expected','Meaning'],header)
for i,(label,formula,val,expected,explain) in enumerate([
 ('Order rows','=COUNTA(Orders!A2:A241)',240,240,'Compare with SQLite count.'),
 ('Missing data','=COUNTBLANK(Orders!A2:G241)',0,0,'All original fields populated.'),
 ('Duplicate identifier rows','=SUMPRODUCT(--(COUNTIF(Orders!A2:A241,Orders!A2:A241)>1))',0,0,'Counts all rows belonging to repeated IDs.'),
 ('Lookup errors','=SUMPRODUCT(--ISERROR(Orders!H2:H241))',0,0,'Every order joins to product lookup.'),
 ('Invalid quantity','=COUNTIF(Orders!F2:F241,"<=0")',0,0,'All quantities greater than zero.'),
 ('Invalid discount','=COUNTIF(Orders!G2:G241,"<0")+COUNTIF(Orders!G2:G241,">100")',0,0,'Discount between 0 and 100 inclusive.'),
 ('Net sales vs SQL','=SUM(Orders!M2:M241)',float(tot[0]),check[0],'Expected value from SQLite independently.'),
 ('Gross profit vs SQL','=SUM(Orders!N2:N241)',float(tot[1]),check[1],'Expected value from SQLite independently.')
],3):
 qa.write(i,0,label);qa.write_formula(i,1,formula,money if i>=9 else number,val);qa.write(i,2,expected,money if i>=9 else number);qa.write(i,3,explain)
qa.conditional_format('B4:B11',{'type':'formula','criteria':'=ABS(B4-C4)<0.001','format':fmt(bg_color=green)})
w.close()
db.close()
print('Workbook ready:',tot)
