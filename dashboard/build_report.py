"""Build two native Power BI pages with a shared, high-resolution canvas.
Run on Windows with Segoe UI and Segoe MDL2 Assets installed.
"""
from pbix_mcp.builder import PBIXBuilder
from pbixray import PBIXRay
from PIL import Image, ImageDraw, ImageFont
import pandas as pd, json,zipfile,io
from pathlib import Path
root=Path(__file__).resolve().parents[1]
path=root/'dashboard/BuySense.pbix'
d=pd.read_csv(root/'data/sessions.csv')
d['Pages']=d.Depth.map({'0-5':'1. 0-5','6-20':'2. 6-20','21-50':'3. 21-50','51+':'4. 51+'})
d['TimeBand']=d.Minutes.map({'0-2':'1. 0-2','>2-10':'2. >2-10','>10-30':'3. >10-30','>30':'4. >30'})
cols=['Period','Visitor','DayType','Pages','TimeBand','Purchase','ProductRelated']
b=PBIXBuilder('BuySense')
b.add_table('Sessions',[dict(name=k,data_type='String' if i<5 else 'Int64') for i,k in enumerate(cols)],rows=d[cols].to_dict('records'))
measures=['Visits','Purchases','Conversion','Pages per visit']
for name,expr,fmt in zip(measures,['COUNTROWS(Sessions)','SUM(Sessions[Purchase])','DIVIDE([Purchases], [Visits])','AVERAGE(Sessions[ProductRelated])'],['#,0','#,0','0.00%','0.0']):
    b.add_measure('Sessions',name,expr,format_string=fmt)
navy='#112F48';teal='#007F78';blue='#3865B5';ink='#15334B';gray='#50657B'
titles=['Executive overview','Customer behavior']
charts=[
 [('Period','Conversion','Purchase rate by month',236,184,1024,200,teal),
  ('Visitor','Purchases','Purchases by visitor type',236,396,506,197,blue),
  ('Visitor','Conversion','Purchase rate by visitor type',754,396,506,197,teal)],
 [('Pages','Conversion','Product pages viewed',236,184,506,200,teal),
  ('TimeBand','Conversion','Minutes on product pages',754,184,506,200,blue),
  ('Visitor','Conversion','Visitor type',236,396,506,197,blue),
  ('DayType','Conversion','Day of visit',754,396,506,197,teal)]]
notes=[
 [('25.35%','November led on conversion.'),('77.0%','Returning visitors drove most purchases.'),('24.91%','New visitors converted most often.')],
 [('25.28%','Conversion for 51+ product pages.'),('25.49%','Conversion above 30 minutes.'),('+2.51 pp','Weekend vs. weekday conversion.')]]
def canvas(i):
    k=3
    im=Image.new('RGB',(1280*k,720*k),'#EFF4F8')
    draw=ImageDraw.Draw(im)
    def rect(x,y,w,h,r,c):
        draw.rounded_rectangle(tuple(int(v*k) for v in (x,y,x+w,y+h)),r*k,fill=c)
    def txt(x,y,s,n=16,c=ink,f='seguisb',align='lm'):
        font=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',int(n*k))
        draw.text((x*k,y*k),s,fill=c,font=font,anchor=align)
    rect(0,0,218,720,0,navy)
    txt(20,34,'\ue7bf',29,'#64E6C4','segmdl2')
    txt(61,34,'BuySense',27,'white','segoeuib')
    txt(20,81,'FILTER THIS PAGE',13,'#A9CADA','segoeuib')
    for y,h,title in [(103,167,'Visitor type'),(286,145,'Day of visit')]:
        rect(14,y,190,h,12,'#FFFFFF');txt(29,y+23,title,16)
    rect(14,449,190,44,9,'#B8F5E3')
    txt(20,520,'In Desktop, use Ctrl + click',13,'#DFEFF7','segoeui')
    txt(20,539,'for tabs and reset.',13,'#DFEFF7','segoeui')
    # Shopping bag in the brand rail
    draw.arc((78*k,568*k,136*k,631*k),180,360,fill='#75DED1',width=5*k)
    rect(52,596,111,79,10,'#0B938C');rect(52,596,91,79,10,'#4DD6BC')
    txt(97,633,'\ue73e',39,navy,'segmdl2','mm')
    txt(108,698,'UCI   /   Online Shoppers',13,'#CCE5EE','seguisb','mm')
    txt(239,34,titles[i],28,ink,'segoeuib')
    txt(239,61,['Purchase volume and conversion across ten observed months','Purchase rate across browsing and visitor groups'][i],15,gray,'segoeui')
    for j,title in enumerate(['Overview','Behavior']):
        x=950+156*j
        rect(x,18,151,42,10,navy if i==j else '#DCE8F0')
        txt(x+75,38,title,16,'white' if i==j else navy,'seguisb','mm')
    for j,(s,g) in enumerate(zip(['Visits','Purchases','Conversion','Product pages / visit'],['\ue716','\ue7bf','\ue9d2','\ue8a5'])):
        x=236+259*j
        rect(x,84,247,88,12,'white')
        rect(x+14,103,49,49,14,['#D8F5EC','#E4EEFF','#D8F5EC','#FFF1D6'][j])
        txt(x+38,127,g,24,[teal,blue,teal,'#9B6100'][j],'segmdl2','mm')
        txt(x+153,103,s,15,gray,'seguisb','mm')
    for _,_,s,x,y,w,h,c in charts[i]:
        rect(x,y,w,h,12,'white');rect(x+16,y+15,5,18,2,c);txt(x+31,y+23,s,17)
    rect(236,605,1024,99,12,'#DBF2EF')
    txt(253,627,'KEY INSIGHTS    /    FULL SAMPLE',13,teal,'segoeuib')
    for j,(v,s) in enumerate(notes[i]):
        x=[253,563,932][j]
        txt(x,654,v,22,navy,'segoeuib');txt(x,681,s,15,ink,'segoeui')
    buf=io.BytesIO();im.save(buf,'PNG');return buf.getvalue()
def lit(s):
    return {'expr':{'Literal':{'Value':s}}}
def val(v):return lit("'"+v+"'")
def color(c):return {'solid':{'color':val(c)}}
def props(**p):return [{'properties':p}]
yes,no=lit('true'),lit('false')
def field(x):return dict(table='Sessions',column=x)
pages=[]
for i,name in enumerate(titles):
    vs=[]
    def add(t,x,y,w,h,**cfg):
        vs.append(dict(name=f'{100*i+len(vs)+1:020x}',type=t,x=x,y=y,width=w,height=h,config=cfg))
    for j,m in enumerate(measures):add('card',302+259*j,116,174,49,measure=m)
    for col,y,h in [('Visitor',140,123),('DayType',324,99)]:add('slicer',24,y,170,h,column=field(col))
    for col,m,s,x,y,w,h,c in charts[i]:
        add('clusteredColumnChart',x+10,y+42,w-20,h-48,category=field(col),measure=m,sort={'by':col,'direction':'asc'})
    for x,y,w in [(14,449,190),(950+156*(1-i),18,151)]:add('textbox',x,y,w,43)
    pages.append(vs);b.add_page(name,vs)
raw=b.build()
with zipfile.ZipFile(io.BytesIO(raw)) as z,zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as dest:
    for item in z.namelist():
        data=z.read(item)
        if item=='[Content_Types].xml':
            data=data.replace(b'</Types>',b'<Default Extension="png" ContentType="" /></Types>')
        if item=='Report/Layout':
            layout=json.loads(data.decode('utf-16-le'))
            items=[]
            layout['resourcePackages']=[dict(resourcePackage=dict(name='RegisteredResources',type=1,disabled=False,items=items))]
            for i,section in enumerate(layout['sections']):
                fname=f'canvas{i}.png'
                dest.writestr('Report/StaticResources/RegisteredResources/'+fname,canvas(i))
                items.append(dict(type=100,path=fname,name=fname))
                img={'image':{'name':val(fname),'url':{'expr':{'ResourcePackageItem':dict(PackageName='RegisteredResources',PackageType=1,ItemName=fname)}},'scaling':val('Fit')}}
                section['config']=json.dumps(dict(objects=dict(background=props(image=img,transparency=lit('0D')))))
                for j,(container,v) in enumerate(zip(section['visualContainers'],pages[i])):
                    cf=json.loads(container['config']);sv=cf['singleVisual']
                    vc=dict(background=props(show=no),title=props(show=no),border=props(show=no))
                    sv['vcObjects']=vc
                    if v['type']=='card':
                        sv['objects']=dict(labels=props(labelDisplayUnits=lit('1D'),fontSize=lit('23D'),color=color(navy)),categoryLabels=props(show=no))
                    elif v['type']=='slicer':
                        sv['objects']=dict(header=props(show=no),items=props(textSize=lit('12D'),fontColor=color(ink)),selection=props(singleSelect=no,selectAllCheckboxEnabled=no))
                    elif v['type']=='clusteredColumnChart':
                        c=charts[i][j-6][-1]
                        sv['objects']=dict(dataPoint=props(defaultColor=color(c)),categoryAxis=props(showAxisTitle=no,fontSize=lit('10D')),valueAxis=props(show=no,showAxisTitle=no),labels=props(show=yes,fontSize=lit('10D'),labelDisplayUnits=lit('1D'),color=color(ink),labelPosition=val('OutsideEnd')))
                    else:
                        sv.clear();sv.update(visualType='actionButton',vcObjects=vc,objects=dict(outline=props(show=no),fill=props(show=no),icon=props(show=no)))
                        action=dict(show=yes,type=val('ClearAllSlicers'))
                        if j==len(pages[i])-1:action=dict(show=yes,type=val('PageNavigation'),navigationSection=val(layout['sections'][1-i]['name']))
                        vc['visualLink']=props(**action)
                    container['config']=json.dumps(cf)
            data=json.dumps(layout).encode('utf-16-le')
        dest.writestr(item,data)
v=PBIXRay(str(path)).get_table('Sessions')
pd.testing.assert_frame_equal(v[cols].sort_values(cols).reset_index(drop=True),d[cols].sort_values(cols).reset_index(drop=True),check_dtype=False)
print(len(v),v.Purchase.sum(),path)
