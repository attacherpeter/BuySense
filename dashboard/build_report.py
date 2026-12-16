from pbix_mcp.builder import PBIXBuilder
from pbixray import PBIXRay
import pandas as pd, json,zipfile,io
from pathlib import Path
root=Path(__file__).resolve().parents[1]
path=root/'dashboard/BuySense.pbix'
d=pd.read_csv(root/'data/sessions.csv')
d['Pages']=d.Depth.map({'0-5':'1. 0-5','6-20':'2. 6-20','21-50':'3. 21-50','51+':'4. 51+'})
cols=['Period','Visitor','DayType','Pages','Purchase','ProductRelated']
b=PBIXBuilder('BuySense')
b.add_table('Sessions',[dict(name=k,data_type='String' if i<4 else 'Int64') for i,k in enumerate(cols)],rows=d[cols].to_dict('records'))
measures=['Visits','Purchases','Conversion','Pages per visit']
for name,expr,fmt in zip(measures,['COUNTROWS(Sessions)','SUM(Sessions[Purchase])','DIVIDE([Purchases], [Visits])','AVERAGE(Sessions[ProductRelated])'],['#,0','#,0','0.00%','0.0']):
    b.add_measure('Sessions',name,expr,format_string=fmt)
vs=[]
def add(t,x,y,w,h,**cfg):
    vs.append(dict(name=f'{len(vs)+1:020x}',type=t,x=x,y=y,width=w,height=h,config=cfg))
def field(x):return dict(table='Sessions',column=x)
def label(s):return {'expr':{'Literal':{'Value':s}}}
def box(x,y,w,h,s,size,color):
    add('textbox',x,y,w,h)
    vs[-1]['objects']={'general':[{'properties':{'paragraphs':[{'textRuns':[{'value':s,'textStyle':{'fontFamily':'Segoe UI Semibold','fontSize':str(size)+'pt','color':color}}]}]}}]}
box(24,8,870,56,'BuySense   /   Online purchase behavior',24,'#143451')
for i,m in enumerate(measures):add('card',24+234*i,78,218,110,measure=m)
for col,y,h in [('Visitor',95,180),('DayType',312,145)]:add('slicer',1000,y,248,h,column=field(col))
for col,m,x,y,w in [('Period','Conversion',24,215,931),('Pages','Conversion',24,442,460),('Visitor','Purchases',495,442,460)]:
    add('clusteredColumnChart',x,y,w,207,category=field(col),measure=m,sort={'by':col,'direction':'asc'})
box(998,480,262,170,'Full sample   /   New visitors convert more often (24.9%), but returning visitors account for 1,470 of 1,908 purchases.',13,'#086E66')
box(25,666,1225,43,'UCI   /   10 observed months. January and April are absent. Conversion is the share of visits with a purchase.',11,'#425974')
b.add_page('Conversion overview',vs)
raw=b.build()
print(b.validate(raw))
with zipfile.ZipFile(io.BytesIO(raw)) as z,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as dest:
    for item in z.namelist():
        data=z.read(item)
        if item=='Report/Layout':
            layout=json.loads(data.decode('utf-16-le'))
            for c,v in zip(layout['sections'][0]['visualContainers'],vs):
                cf=json.loads(c['config'])
                sv=cf['singleVisual']
                if v['type']=='textbox':sv['objects']=v['objects']
                else:
                    assert sv.get('projections'),v
                    if v['type']=='clusteredColumnChart':
                        title={'Period':'Conversion by month','Pages':'Conversion by product pages viewed','Visitor':'Purchases by visitor type'}[v['config']['category']['column']]
                        sv['vcObjects']={'title':[{'properties':{'show':label('true'),'text':label("'"+title+"'")}}]}
                        sv['objects']={'dataPoint':[{'properties':{'defaultColor':{'solid':{'color':label("'#0B837C'")}}}}]}
                    if v['type']=='card':sv['objects']={'labels':[{'properties':{'labelDisplayUnits':label('1D'),'fontSize':label('28D')}}]}
                c['config']=json.dumps(cf)
            data=json.dumps(layout).encode('utf-16-le')
        dest.writestr(item,data)
print(b.validate(path.read_bytes()))
model=PBIXRay(str(path))
v=model.get_table('Sessions')
print(v.shape,v.Purchase.sum(),v.ProductRelated.mean())
assert len(v)==12330 and v.Purchase.sum()==1908
pd.testing.assert_frame_equal(v[cols].sort_values(cols).reset_index(drop=True),d[cols].sort_values(cols).reset_index(drop=True),check_dtype=False)
print(model.dax_measures.to_string())
