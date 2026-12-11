"""Draw source-based technical figures used by the course report."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT=Path(__file__).resolve().parents[1]/'.runtime/report-assets'
OUT.mkdir(parents=True,exist_ok=True)
font=lambda size,b=False:ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),size)
ink='#283b4a';line='#506477';fill='#e9eef2'
def canvas(w,h):
    im=Image.new('RGB',(w,h),'white');return im,ImageDraw.Draw(im)
def box(d,xy,title,lines):
    x,y,x2,y2=xy;d.rectangle(xy,outline=line,width=3);d.rectangle((x,y,x2,y+55),fill=fill,outline=line,width=3)
    d.text(((x+x2)/2,y+27),title,font=font(29,True),anchor='mm',fill=ink)
    for i,t in enumerate(lines):d.text((x+20,y+75+i*39),t,font=font(25),fill=ink)
def arrow(d,pts):
    d.line(pts,fill=line,width=3);x,y=pts[-1];a,b=pts[-2];dx,dy=x-a,y-b
    if abs(dx)>abs(dy):s=1 if dx>0 else -1;tri=[(x,y),(x-s*13,y-7),(x-s*13,y+7)]
    else:s=1 if dy>0 else -1;tri=[(x,y),(x-7,y-s*13),(x+7,y-s*13)]
    d.polygon(tri,fill=line)
im,d=canvas(1600,840)
box(d,(40,35,545,270),'districts',['PK  id','name (UNIQUE)'])
box(d,(980,35,1560,370),'rooms',['PK  id','FK  district_id → districts.id','FK  owner_id → users.id','title, price, area, status, …'])
box(d,(40,455,545,785),'users',['PK  id','email (UNIQUE)','name, phone','password_hash, role, active'])
box(d,(980,500,1560,785),'favorites',['PK, FK  user_id → users.id','PK, FK  room_id → rooms.id','created_at'])
d.line([(545,145),(980,145)],fill=line,width=3);d.text((570,104),'1',font=font(27,True),fill=ink);d.text((940,104),'N',font=font(27,True),fill=ink)
d.line([(545,530),(740,530),(740,285),(980,285)],fill=line,width=3);d.text((565,490),'1',font=font(27,True),fill=ink);d.text((940,242),'N',font=font(27,True),fill=ink)
d.line([(545,660),(980,660)],fill=line,width=3);d.text((570,620),'1',font=font(27,True),fill=ink);d.text((940,620),'N',font=font(27,True),fill=ink)
d.line([(1270,370),(1270,500)],fill=line,width=3);d.text((1290,380),'1',font=font(27,True),fill=ink);d.text((1290,455),'N',font=font(27,True),fill=ink)
im.save(OUT/'erd.png')
im,d=canvas(1760,590)
box(d,(20,65,270,235),'Trình duyệt',['HTTP request'])
box(d,(335,65,655,235),'Controller',['SecurityFilter','Servlet'])
box(d,(720,65,1030,235),'Service',['Validation','RoomService'])
box(d,(1095,65,1365,235),'DAO',['PreparedStatement','JDBC'])
box(d,(1430,65,1740,235),'Cơ sở dữ liệu',['MySQL / MariaDB'])
for x1,x2 in [(270,335),(655,720),(1030,1095),(1365,1430)]:arrow(d,[(x1,135),(x2,135)])
box(d,(335,390,655,555),'View',['JSP / JSTL','EL + c:out'])
arrow(d,[(495,235),(495,390)]);arrow(d,[(335,470),(145,470),(145,235)])
d.text((165,485),'HTML response',font=font(23),fill=ink)
arrow(d,[(1230,235),(1230,310),(570,310),(570,235)])
d.text((750,320),'Model / dữ liệu truy vấn',font=font(24),fill=ink)
im.save(OUT/'mvc.png')
print(OUT)
