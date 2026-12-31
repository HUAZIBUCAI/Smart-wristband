from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.colors import HexColor as rgb
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
from math import atan2,sin,cos
import json,os
d=json.loads(Path("tmp/list.json").read_text("utf8"))
items,links,extras=d["items"],d["urls"],d["extras"]
for f,a in (('r','msyh'),('b','msyhbd')):
 fm.registerFont(TTFont(f,'C:/Windows/Fonts/'+a+'.ttc',subfontIndex=0))
W,H=1200,848
pw,ph=landscape(A4); scale=pw/W
c=canvas.Canvas('output/pdf/智能手环采购与接线手册.pdf',pagesize=(pw,ph))
c.setTitle('ESP32-S3 老年人智能手环 | 采购与接线手册 V1.0')
c.setAuthor('智能手环毕业设计')
ink='#122D43'; txt='#243F53'; gnd='#4B6071'; dim='#516C80'; light='#F0F5F7'; line='#CAD8DF'; white='#FFFFFF'
teal='#00776F'; aqua='#E3F5F1'; blue='#2464AB'; sky='#EAF3FD'; purple='#7650A1'; orange='#A6500F'; amber='#FFF1DE'; red='#BD392E'; pink='#FDEDEA'
vcc='#C74337'; yel='#F4C35E'; aux='#BA560E'
def box(x,y,w,h,col=white,edge=None,rad=8,lw=1):
 c.setFillColor(rgb(col));c.setLineWidth(lw)
 if edge:c.setStrokeColor(rgb(edge))
 c.roundRect(x,H-y-h,w,h,rad,fill=1,stroke=int(edge is not None))
def ln(x,y,u,v,col=line,sw=1,dash=False):
 c.setStrokeColor(rgb(col));c.setLineWidth(sw)
 if dash:c.setDash(5,4)
 c.line(x,H-y,u,H-v)
 if dash:c.setDash()
def dot(x,y,r=4,col=ink,edge=None):
 c.setFillColor(rgb(col))
 if edge:c.setStrokeColor(rgb(edge));c.setLineWidth(1.6)
 c.circle(x,H-y,r,fill=1,stroke=int(edge is not None))
def poly(p,col):
 a=c.beginPath();a.moveTo(p[0][0],H-p[0][1])
 for x,y in p[1:]:a.lineTo(x,H-y)
 a.close();c.setFillColor(rgb(col));c.drawPath(a,fill=1,stroke=0)
def wire(p,col=teal,w=2.5,arrow=False):
 for a,b in zip(p,p[1:]):ln(*a,*b,col,w)
 if arrow:
  x,y=p[-1];xt,yt=p[-2];angle=atan2(y-yt,x-xt)
  poly([(x,y),(x-11*cos(angle-0.44),y-11*sin(angle-0.44)),(x-11*cos(angle+0.44),y-11*sin(angle+0.44))],col)
def tw(t,s=14,b=0):return fm.stringWidth(str(t),'b' if b else 'r',s)
def tx(x,y,t,s=14,k=txt,b=0,a='l',mx=None):
 t=str(t);fs=s
 if mx and tw(t,s,b)>mx:fs=s*mx/tw(t,s,b)
 if fs<s*.86:print("shrink",int(fs*10)/10,t[:40])
 c.setFont('b' if b else 'r',fs);c.setFillColor(rgb(k))
 {'l':c.drawString,'m':c.drawCentredString,'r':c.drawRightString}[a](x,H-y,t)
def label(x,y,w,t,bg=aqua,cl=teal,s=13):
 box(x,y,w,27,bg,rad=5);tx(x+w/2,y+18.8,t,s,cl,1,'m',w-9)
def title(n,tag,t,sub):
 global pg
 pg=n;c.saveState();c.scale(scale,scale);c.setLineCap(1);c.setLineJoin(1)
 box(0,0,W,7,teal,rad=0)
 tx(42,37,'ESP32-S3     /     智能手环检测与报警系统',14,teal,1)
 tx(1158,37,tag,14,dim,1,'r')
 tx(42,82,t,32,ink,1)
 tx(42,112,sub,15,dim)
 ln(42,129,1158,129,line,1.2)
def finish(caption='台架原型   /   设计参考，接线前按实物丝印与原理图复核'):
 ln(42,800,1158,800,line,1.2)
 tx(42,827,caption,12.7,dim)
 tx(1158,827,f'V1.0      /      {pg:02d}    of    09',13,teal,1,'r')
 c.restoreState();c.showPage()
def href(x,y,t,key,w=220,sz=13):
 tx(x,y,t,sz,blue,1,mx=w);u=min(w,tw(t,sz,1));ln(x,y+3,x+u,y+3,blue,.6)
 c.linkURL(links[key],(x,H-y-4,x+u,H-y+sz+2),relative=1,thickness=0)
def photo(fn,x,y,w,h):
 c.drawImage('手环方案/'+fn+'.png',x,H-y-h,w,h,mask='auto',preserveAspectRatio=True,anchor='c')
def note(y,heading,detail,col=teal,bg=aqua):
 box(42,y,1116,48,bg,rad=6);tx(59,y+30,heading,15,col,1);tx(217,y+30,detail,14,txt,mx=922)
def row(x,y,t,v,w=480):
 tx(x,y,t,15,ink,1);tx(x+120,y,v,14,txt,mx=w-120)
def val(a):return f'{a:.2f}'.rstrip('0').rstrip('.')
def sumcost(group,i):return sum(r[4]*r[i] for r in items if r[0][0] in group)
def price(group):return '¥'+val(sumcost(group,5))+' 至 ¥'+val(sumcost(group,6))
title(1,'01    /    方案概览','老年人智能手环采购与接线手册','独立短信求救、腕部传感和手机监护   /   主控采用 ESP32-S3-DevKitC-1 v1.1，通信板采用 Air780EGT。')
photo('手环正反面',42,151,647,364)
tx(42,540,'外观概念图',14,teal,1);tx(145,540,'定制电路板后的设计目标，屏幕读数为示意。',14,dim)
tx(724,176,'先买台架件，再定手环尺寸',23,ink,1)
tx(724,213,'单套台架预计支出',15,dim)
tx(724,256,price('ABC'),32,teal,1)
for i,(k,v) in enumerate([('A   主板、传感器与通信',price('A')),('B   报警与驱动电路',price('B')),('C   供电和连接辅料',price('C'))]):
 y=298+i*43;tx(724,y,k,15,ink,1);tx(1156,y,v,16,ink,1,'r');ln(724,y+13,1156,y+13)
tx(724,429,'按需另配工具及移动电源，已有的可以直接复用。',14,dim)
tx(724,456,'预算为备款估算，未向商家询价。未含运费、制板、',14,dim)
tx(724,480,'SIM 卡资费和云服务。采购表可更改数量及价格。',14,dim)
tx(724,539,'第 2–3 页采购   /   第 4–7 页接线   /   第 8–9 页验证',14,teal,1)
ln(42,565,1158,565)
for i,(tag,tt,body) in enumerate([
 ('01','先验收主控和通信板',['索要两面实拍、排针图和串口电平说明。','先完成 AT 通信、户外定位和短信收件测试。']),
 ('02','台架分体演示',['将传感器短线引到腕带，电源和开发板放在盒内。','两块完整开发板无法直接装入图示小表壳。']),
 ('03','再做小型化设计',['按实测峰值和续航选电池、充电管理与稳压器。','尺寸、天线、皮肤接触和温升需另做样机验证。'])]):
 x=42+i*376
 tx(x,605,tag,15,teal,1);tx(x+36,605,tt,19,ink,1)
 for j,t in enumerate(body):tx(x,640+j*26,t,14,txt,mx=356)
note(725,'下单前的关键条件','只选带 5 V USB 输入、3.3 V 主 AT 串口的 Air780EGT 核心板。请卖家确认实际版本，不能只凭型号判断。',red,pink)
finish('毕业设计原型   /   本手册给出设计与验证方法，尚未经过实物联调或医疗验证。')
def bom(start,end,num,tt,sub):
 title(num,'02    /    物料清单',tt,sub)
 box(42,148,1116,36,ink,rad=4)
 for x,s in zip([53,110,225,495,568,681],['编号','部件','采购关键词及规格','数量','单价估算 / 元','下单核对项']):tx(x,172,s,14,white,1)
 h=34 if end-start==17 else 36
 for j,(key,cat,desc,unit,q,lo,hi,t,ref) in enumerate(items[start:end]):
  y=184+j*h
  if j%2==0:box(42,y,1116,h,light,rad=0)
  if key in ['B01','C01','D01']:ln(42,y,1158,y,teal,1.2)
  tx(53,y+h*.66,key,13.5,teal if key[0]!='D' else orange,1)
  tx(110,y+h*.66,cat,13.6,ink,1,mx=110)
  tx(225,y+h*.66,desc,13.4,txt,mx=257)
  tx(495,y+h*.66,f'{q} {unit}',13.4,txt)
  tx(568,y+h*.66,val(lo)+'–'+val(hi) if hi else '另计',13.6,ink)
  tx(681,y+h*.66,t,13.2,txt,mx=467)
 tx(42,787,('A、B、C 为台架清单。B 类其余辅料续见下一页。套装已有的天线、线材与排针无需重复购买。' if num==2 else 'D 类为按需选购。上拉电阻先查再装，工具优先借用。需要移动演示时，可用三口成品电源替代三个 USB 供电来源。'),13,dim)
 finish('估算以人民币计，按实际销售包装核价。核心器件的选型资料和链接见第 9 页。')
bom(0,17,2,'主控、感测与报警器件','A 类负责测量和通信，B 类负责交互。采购模块时优先选择带排针、有电路图的 3.3 V 兼容版本。')
bom(17,33,3,'无源器件、供电与工具','B 类延续上一页。C 类按主控接电脑、通信板和报警驱动各用一个独立 USB 口估算。D 类不计入台架小计。')

title(4,'03    /    总接线图','模块与 ESP32-S3 的连接总览','按端子名接线。实心圆表示电气连接，只有交叉线且无圆点处不相连。图中 IO 后的数字均为 GPIO 编号。')
box(496,154,236,571,ink,rad=13)
tx(614,186,'U1    ESP32-S3',21,white,1,'m')
tx(614,209,'DevKitC-1   N16R8',14,'#BADAD9',1,'m')
ln(514,218,714,218,'#507382')
rails=[(315,'3V3',vcc),(356,'GND',gnd),(397,'SDA',teal),(438,'SCL',blue)]
for j,(x,s,col) in enumerate(rails):
 tx(x,168,s,12.4,col,1,'m')
 wire([(x,180),(x,694)],col,2.1)
for j,(x,s,col) in enumerate(rails):
 y=[234,279,314,350][j]
 for u,_,_ in rails[j+1:]:dot(u,y,4.0,white)
 wire([(x,y),(496,y)],col,2.1);dot(x,y,4,col);dot(496,y,5,col,white)
 tx(511,y+5,['3V3','GND','IO8','IO9'][j],15,white,1)
for i,(id,name,kind,addr) in enumerate([('U2','LSM6DS3TR-C','运动与计步','0x6A'),('U3','MAX30102','心率与佩戴','0x57'),('U4','TMP117','腕部温度','0x48'),('U5','SSD1306','OLED 显示','0x3C')]):
 y=184+i*137
 box(42,y,240,125 if not i else 112,light,line,7)
 tx(55,y+24,id,13,teal,1)
 tx(55,y+47,name,16,ink,1);tx(55,y+69,kind,13,dim)
 label(55,y+78,67,addr,aqua,teal)
 for j,(x,s,col) in enumerate(rails):
  ey=y+17+22*j
  tx(268,ey+5,('VCC' if i==3 else 'VIN') if j==0 else s,13.3,col,1,'r')
  for u,_,_ in rails[:j]:dot(u,ey,3.7,white)
  ln(282,ey,x,ey,col,1.9);dot(x,ey,3.7,col);dot(282,ey,3.3,col)
for u,_,_ in rails:dot(u,290,4.0,white)
for y in [314,350]:dot(468,y,4,white)
wire([(282,290),(468,290),(468,376),(496,376)],purple,2.1)
dot(282,290,3.3,purple);dot(496,376,5,purple,white)
tx(268,295,'INT1',13.5,purple,1,'r');tx(511,381,'IO4',15,white,1)
def anchor(y,t,s,col=teal,direction=1):
 tx(717,y+5,t,14,white,1,'r');tx(878,y+5,s,14,col,1)
 coords=[(732,y),(860,y)]
 wire(coords if direction==1 else coords[::-1],col,2.3,direction!=0);dot(732,y,4.2,col,white)
 if not direction:dot(860,y,4,col)
def dev(y,h,t):
 box(860,y,298,h,white,line,8)
 box(860,y,298,43,light,rad=7);tx(875,y+28,t,16,ink,1)
dev(154,210,'U6   Air780EGT 核心板')
anchor(233,'IO17   TX1','主串口 RXD',purple)
anchor(262,'IO18   RX1','主串口 TXD',blue,-1)
anchor(290,'GND','GND',gnd,0)
tx(877,323,'USB 5 V 独立供电，配两根天线',13.8,txt)
tx(877,347,'需 3.3 V 串口电平，见第 6 页',13.8,red,1)
dev(391,142,'人机交互   /   常开按键')
anchor(456,'IO6','K1   SOS 键接地',teal,-1)
anchor(487,'IO7','K2   取消键接地',teal,-1)
tx(877,519,'各用 10 kΩ 上拉至 3V3',13.6,dim)
dev(558,167,'报警驱动   /   两路独立开关')
anchor(626,'IO10','R1 → Q1 → 振动马达',aux)
anchor(661,'IO11','R2 → Q2 → 蜂鸣器',aux)
tx(877,694,'负载用 AUX5，源极共地',13.5,txt)
tx(877,715,'驱动及保护元件详见第 7 页',13,dim)
tx(514,439,'GPIO5',13.4,'#B3D9DD',1);tx(514,462,'预留',13.3,'#B3D9DD')
ln(514,544,715,544,'#507382')
tx(514,579,'USB 转 UART',14,white,1);tx(514,602,'电脑供电及下载',13,'#B3D9DD')
tx(514,699,'只用 J1 排针',14,white,1)
note(739,'电源分配','四块 I²C 板共用主控 3V3。通信板独立取电，声振电路另取 5 V。所有 GND 相连，三路 USB 正极不要相连。',red,pink)
finish('图 1   /   信号分配总览。模块框内引脚顺序方便读图，实物顺序以丝印为准。')
title(5,'04    /    主控与传感器','对照排针找到每个传感器接口','正面朝上，将板载天线置于上方、USB 置于下方。左侧 J1 自上而下编号，右侧 J3 本方案全部留空。')
tx(42,165,'U1   正面排针定位',18,ink,1)
tx(463,165,'四块模块共享同一条 I²C 总线',18,ink,1)
j1=['3V3','3V3','RST','4','5','6','7','15','16','17','18','8','3','46','9','10','11','12','13','14','5V','G']
j3=['G','TX','RX','1','2','42','41','40','39','38','37','36','35','0','45','48','47','21','20','19','G','G']
roles={1:('传感器电源',vcc),4:('六轴 INT1',purple),6:('SOS 键',teal),7:('取消键',teal),10:('主控 TX1',purple),11:('主控 RX1',blue),12:('数据 SDA',teal),15:('时钟 SCL',blue),16:('马达驱动',aux),17:('蜂鸣驱动',aux),22:('公共地',gnd)}
box(190,189,196,555,ink,rad=11)
tx(203,207,'J1',12,white,1);tx(372,207,'J3',12,white,1,'r')
box(242,190,92,54,'#29475B',rad=1)
for k in range(4):
 x=250+19*k
 wire([(x,226),(x,200),(x+9,200),(x+9,226),(x+19,226)],yel,1.7)
box(242,246,92,130,'#CCDAE0',rad=3)
tx(288,284,'ESP32',17,ink,1,'m');tx(288,310,'S3',19,ink,1,'m');tx(288,343,'N16R8',13,ink,1,'m')
box(258,466,60,60,'#061B28',rad=3)
for x in (250,324):dot(x,635,12,'#B2CCCF');dot(x,635,8,'#456579')
for x in (224,303):box(x,705,49,39,'#C6D6DD',rad=1);tx(x+24.5,727,'USB',11,ink,1,'m')
for i,(left,right) in enumerate(zip(j1,j3),1):
 y=226+(i-1)*22.0
 tx(172,y+4,'%02d'%i,11.8,dim,0,'r')
 dot(201,y,4.3,yel if i in roles else '#718D98');dot(375,y,4,'#718D98')
 tx(214,y+4,left,12.6,yel if i in roles else '#D3E3EB',1)
 tx(363,y+4,right,12.5,'#D3E3EB',0,'r')
 if i in roles:
  name,co=roles[i];tx(133,y+5,name,13.5,co,1,'r');ln(139,y,150,y,co,1.9);ln(177,y,195,y,co,1.8)
tx(284,770,'USB 接口朝下',13.5,dim,1,'m')
box(462,185,696,38,ink,rad=4)
for x,t in zip([476,682,785,865,948,1040],['模块','电源正','地','SDA','SCL','地址']):tx(x,210,t,14,white,1)
for i,(tt,v,a) in enumerate([('U2  LSM6DS3TR-C','VIN','0x6A'),('U3  MAX30102','VIN','0x57'),('U4  TMP117','VIN','0x48'),('U5  SSD1306','VCC','0x3C')]):
 y=223+49*i
 if i%2==0:box(462,y,696,49,light,rad=0)
 for x,t,k in zip([476,682,785,865,948,1040],[tt,'3V3','GND','IO8','IO9',a],[ink,vcc,gnd,teal,blue,txt]):tx(x,y+31,t,14.3,k,1)
ln(462,419,1158,419)
for j,(t,v) in enumerate([
 ('U2   运动','INT1 接 IO4。模块 CS 保持高电平，SA0 低为 0x6A，高为 0x6B。'),
 ('U3   脉搏','INT 暂不接，定时读取 FIFO。仅限带稳压和主机侧电平匹配的模块。'),
 ('U4   温度','ADDR 低为 0x48，ALERT 悬空。温度接触面与主控、电源分开。'),
 ('U5   显示','四针板按丝印接，核对 VCC 与 GND。若扫到 0x3D，修改屏幕地址。')]):
 y=452+j*42;tx(464,y,t,14.6,teal,1);tx(574,y,v,14.1,txt,mx=580)
box(462,610,696,165,sky,rad=6)
tx(480,641,'通电后逐块扫描',17,blue,1)
for i,t in enumerate(['初始化 Wire.begin(8, 9, 100000)，以 100 kHz 起测。每加一块前先断电。','空闲时 SDA 和 SCL 应接近 3.3 V。先查板载上拉，再决定是否补 D01。','短线起测时可将每根信号线的等效上拉选在 2.2 至 4.7 kΩ 附近。','若多个上拉并联后过强，按模块原理图减少并联上拉，勿把上拉接到 5 V。']):
 tx(480,670+i*27,t,14.3,txt,mx=657)
finish('图 2   /   J1-12 表示左排第 12 针，对应 GPIO8。原版丝印 G 表示 GND。不同版本请查厂商引脚表。')

title(6,'05    /    4G 与供电','先确认电平，再接通信板','只适用于带 5 V USB 稳压输入且主串口为 3.3 V 逻辑的核心板。主串口、调试串口、GNSS 输出口用途不同。')
box(42,155,329,223,ink,rad=8)
box(822,155,336,223,light,line,rad=8)
tx(62,187,'U1    ESP32-S3',20,white,1);tx(842,187,'U6    Air780EGT Core',20,ink,1)
for i,(a,b,t,col) in enumerate([('J1-10    IO17   /   TX1','UART_RXD   主串口接收','主控发送',purple),('J1-11    IO18   /   RX1','UART_TXD   主串口发送','主控接收',blue),('J1-22    GND','GND   信号参考地','共地',gnd)]):
 y=235+i*53
 tx(61,y+6,a,16,white,1);tx(843,y+6,b,16,ink,1)
 pts=[(371,y),(822,y)];wire(pts[::-1] if i==1 else pts,col,3,i<2)
 dot(371,y,4.4,col,white);dot(822,y,4,col) if i==2 else None
 tx(595,y-10,t,14,col,1,'m')
note(395,'禁止接错电压','合宙文档列出模组默认 I/O 为 1.8 V。若核心板仍为 1.8 V，先断开 TX、RX，改选 3.3 V 版或配专用双电源 UART 转换板。',red,pink)
tx(42,482,'三路供电如何连接',19,ink,1)
tx(663,482,'通信板启动与验收',19,ink,1)
for i,(a,b,cc) in enumerate([('电脑 USB','U1 的 USB 转 UART 口',teal),('适配器 A 口   5 V / 2 A','U6 的 USB 供电口',blue),('适配器 B 口   5 V / 0.5 A','P1 取电端子 → AUX5',aux)]):
 y=503+i*62
 box(42,y,224,45,light,rad=4);tx(154,y+29,a,14.2,ink,1,'m')
 wire([(267,y+22),(349,y+22)],cc,2.4,True)
 box(352,y,267,45,light,rad=4);tx(485,y+29,b,14.2,cc,1,'m')
for i,t in enumerate(['额定能力为下限。双口同时输出总计至少 5 V / 3 A。','P1 负极、U6 GND、U1 GND 和传感器地连在一起。','三路正极各自独立，USB 5 V 不能接到 U6 的 VBAT。']):
 tx(43,706+i*28,t,14.3,txt,mx=571)
for i,(tag,t,u) in enumerate([('01','断电装卡和天线','LTE 接通信天线，GNSS 接匹配的定位天线。'),('02','单独给核心板上电','按板载电源键或按板卡说明自启。核对电平后断电接线。'),('03','测试 AT 通信','按固件波特率通信，先试 115200、8N1。AT 应回复 OK。'),('04','验证短信与定位','AT+CPIN? 检查 SIM，用 AT+CMGS 测试收件。'),('05','室外开阔处测试','AT+CGNSPWR=1 后查 AT+CGNSINF，核对定位有效位。')]):
 y=519+i*56
 tx(664,y,tag,13.6,teal,1);tx(702,y,t,15.5,ink,1);tx(702,y+23,u,14,txt,mx=455)
finish('图 3   /   按核心板主 UART 信号名接线，未核定核心板排针物理序号。PIN100 是模组配置脚，请勿照编号短接排针。')
title(7,'06    /    实体按键与报警驱动','SOS、取消按钮与两路报警驱动','台架统一选 5 V 马达和 5 V 两脚有源蜂鸣器。GPIO 只控制开关管，负载电流由 P1 的 AUX5 提供。')
def resistance(x,y,r,vertical=False):
 if vertical:
  box(x-6,y,12,40,white,ink,1,1.7);tx(x+16,y+25,r,13,ink,1)
 else:
  box(x,y-6,51,12,white,ink,1,1.7);tx(x+25.5,y-15,r,12.8,ink,1,'m')
def key(x,i,key,io,r):
 y=150;box(x,y,542,151,light,rad=7)
 tx(x+17,y+29,key,16.3,ink,1)
 tx(x+16,y+94,io,15,teal,1)
 ln(x+87,y+89,x+309,y+89,teal,2.3)
 ln(x+203,y+26,x+203,y+89,vcc,2.0)
 dot(x+203,y+89,4,teal);resistance(x+203,y+36,r+'  10 kΩ',True)
 tx(x+203,y+19,'3V3',13.3,vcc,1,'m')
 dot(x+309,y+89,4,white,ink);dot(x+358,y+89,4,white,ink)
 ln(x+312,y+87,x+355,y+66,ink,2.2)
 ln(x+362,y+89,x+455,y+89,gnd,2.3)
 tx(x+462,y+94,'GND',14,gnd,1)
 tx(x+17,y+132,'长按 3 秒主动发送求救请求' if i==1 else '自动预警 15 秒内按下，取消本次待发短信',14,dim)
key(42,1,'K1   红色 SOS','IO6','R5')
key(616,2,'K2   取消','IO7','R6')
def driver(x,i):
 y=320
 box(x,y,542,355,white,line,8)
 tx(x+17,y+29,('振动马达    M1' if i==1 else '有源蜂鸣器    BZ1'),17,ink,1)
 tx(x+510,y+29,'高电平开启',13,teal,1,'r')
 tx(x+18,y+69,'AUX5',14.5,aux,1)
 ln(x+80,y+64,x+485,y+64,aux,2.5)
 ln(x+260,y+64,x+260,y+192,aux,2.3)
 box(x+200,y+94,120,53,amber,aux,6,1.5)
 tx(x+260,y+125,'M1    5 V' if i==1 else 'BZ1    5 V',15,aux,1,'m')
 tx(x+271,y+89,'+',15,aux,1);tx(x+271,y+162,'−',15,ink,1)
 wire([(x+260,y+147),(x+260,y+191)],ink,2.3)
 wire([(x+260,y+173),(x+450,y+173),(x+450,y+120)],ink,2.1)
 dot(x+260,y+173,3.5,ink)
 ln(x+450,y+64,x+450,y+110,aux,2.1);dot(x+450,y+64,3.8,aux);dot(x+260,y+64,3.8,aux)
 poly([(x+438,y+132),(x+462,y+132),(x+450,y+110)],ink)
 ln(x+437,y+110,x+463,y+110,ink,2.8)
 tx(x+471,y+111,'K',13,aux,1);tx(x+471,y+140,'A',13,ink,1)
 tx(x+414,y+97,'D'+str(i),13.5,ink,1,'r')
 tx(x+414,y+144,'1N5819',12.5,dim,1,'r')
 if i==1:
  ln(x+121,y+64,x+121,y+113,aux,2)
  ln(x+106,y+113,x+136,y+113,ink,2);ln(x+106,y+123,x+136,y+123,ink,2)
  wire([(x+121,y+123),(x+121,y+173),(x+260,y+173)],ink,2.1)
  dot(x+121,y+64,3.8,aux)
  tx(x+99,y+110,'C1',13,ink,1,'r');tx(x+99,y+136,'100 nF',13,ink,1,'r')
 box(x+204,y+192,112,70,sky,blue,5,1.5)
 tx(x+260,y+211,'D',13,blue,1,'m')
 tx(x+211,y+233,'G',13,blue,1);tx(x+264,y+234,'Q'+str(i),16,ink,1,'m');tx(x+260,y+256,'S',13,blue,1,'m')
 tx(x+335,y+218,'AO3400A',15,blue,1);tx(x+335,y+242,'N 沟道 MOS 管',13,dim)
 tx(x+17,y+233,'IO10' if i==1 else 'IO11',14.3,teal,1)
 ln(x+61,y+228,x+204,y+228,teal,2.3);resistance(x+79,y+228,'R'+str(i)+'  100 Ω')
 ln(x+161,y+228,x+161,y+325,gnd,2);dot(x+161,y+228,4,teal)
 box(x+155,y+263,12,38,white,ink,1,1.7);tx(x+145,y+287,'R'+str(i+2)+'  10 kΩ',13,ink,1,'r')
 ln(x+260,y+262,x+260,y+325,gnd,2.3);ln(x+80,y+325,x+485,y+325,gnd,2.5)
 dot(x+161,y+325,3.8,gnd);dot(x+260,y+325,3.8,gnd)
 tx(x+18,y+330,'GND',14.5,gnd,1)
driver(42,1);driver(616,2)
tx(42,706,'P1 电源入口',15,teal,1);tx(180,706,'在 AUX5 与 GND 之间并联 C2（100 nF）和 C3（470 µF / 10 V），C3 条纹负极接地。上电前将 IO10、IO11 默认设为低。',14,txt,mx=978)
note(732,'二极管方向','D1、D2 的 K 端有色环，接到 AUX5。A 端接各自负载负极。Q1、Q2 的方框按 G、D、S 端子名连接，勿按图形方位猜脚序。',red,pink)
finish('图 4   /   按键按下为低。软件消抖可从 30 ms 起测。所有 GND 相连，两个开关管的漏极各自独立。')

title(8,'07    /    功能与验收','九项扩展分别需要什么','下表是硬件支持范围与后续开发任务。BLE 近距离查看和 4G 远程监护共享传感器，短信求救可独立于手机和云端运行。')
box(42,149,1116,41,ink,rad=5)
for x,t in zip([56,104,321,560],['项','功能','使用现有硬件','软件任务与验收方法']):tx(x,175,t,14.5,white,1)
def wrap(t,s,w):
 rows=[];buf=''
 for v in t:
  if tw(buf+v,s)>w and v not in '，。、。；）':rows.append(buf);buf=''
  buf+=v
 if buf:rows.append(buf)
 return rows
for i,(tt,hw,task) in enumerate(extras):
 y=190+i*55
 if not i%2:box(42,y,1116,55,light,rad=0)
 tx(56,y+33,f'{i+1:02d}',14,teal,1);tx(104,y+33,tt,15,ink,1,mx=210);tx(321,y+33,hw,14.2,txt,mx=227)
 z=wrap(task,14,567)
 for j,rowtext in enumerate(z):tx(560,y+33-(len(z)-1)*10+j*21,rowtext,14,txt)
ln(42,686,1158,686)
tx(42,718,'从台架到腕上',17,teal,1)
tx(194,718,'先测三路耗电和发射峰值，再按表壳净空间选择带保护及温度检测的单节锂电池、匹配的充电管理与稳压方案。',14,txt,mx=955)
tx(194,746,'表壳需预留天线净空、遮光圈、腕温导热面和防误触按键。定制板再按需增加电量计，图中电量图标仅作示意。',14,txt,mx=955)
tx(194,774,'台架不接裸电芯。定制板的电池、充电电流、天线和外壳尺寸尚未定型，不计入本次开发板采购。',14,txt,mx=955)
finish('测试用假人、软垫模拟或公开腕部数据，不让老人试摔。腕温和光学脉率只用于原型演示。')
title(9,'08    /    上电检查与资料','按次序联调，记录实际收件结果','首次上电只接一个子系统。每次增加或改动线路前都先断电。测试短信应注明“毕业设计测试”，发送给本人测试号码。')
photo('佩戴场景',758,151,400,267)
tx(958,440,'佩戴概念图   /   正面求救，侧键取消',13.3,dim,1,'m')
for j,(ti,detail) in enumerate([
 ('核对电源','用万用表核对正负极、辅助 5 V 和传感器 3.3 V。各路 GND 导通，电源轨无短路。'),
 ('扫描总线','逐个接入 U2 至 U5，记录四个地址。确认静止时合加速度约为 1 g，观察脉搏波。'),
 ('验证按键','长按 SOS 可触发手动求救。模拟自动预警后按取消，确认待发短信被撤销。'),
 ('检查声振','先分别短时开启两路，再同时开启。检查复位、温升、屏幕花屏和 I²C 丢数。'),
 ('测试定位','室外对比经纬度和时间。室内无定位先发求助，旧坐标带时间，定位后只补发一次。'),
 ('核对送达','分别测试有网、断网和恢复。记录收件时间和次数，模块返回 OK 不代表手机已收到。'),
 ('验证续航','分别测待机、测量、定位和发信功耗，检查低电量时的报警和唤醒。')]):
 y=173+42*j
 tx(42,y,'%02d'%(j+1),13.8,teal,1);tx(78,y,ti,15,ink,1)
 tx(168,y,detail,13.9,txt,mx=563)
 ln(42,y+16,733,y+16)
note(463,'发给商家核对','请提供核心板双面照、主串口针脚图及电平配置。是否可 USB 5 V 供电、3.3 V 串口直连、用所选 SIM 发短信并读取 GNSS？')
tx(42,551,'技术依据',19,ink,1);tx(163,551,'点击蓝色标题可打开原厂资料或参考板说明。具体模块的输入电压与丝印仍需对照实际版本。',14,dim)
sources=[('ESP','乐鑫 DevKitC-1 v1.1 排针表'),('AIR','合宙核心板资料与电平说明'),('AT','合宙 AT 指令手册'),('ST','ST 六轴传感器和计步功能'),('IMU','LSM6DS3TR-C 参考板引脚'),('PPG','ADI MAX30102 数据手册'),('TMP','TMP117 参考板地址和接线'),('THERM','TI 腕温测量布局指南'),('OLED','SSD1306 显示板接口'),('MOS','AO3400A 导通参数'),('DRV','MOS 驱动与续流接法'),('I2C','I²C 接线与上拉电阻')]
for i,(k,t) in enumerate(sources):
 x=42+(i%3)*375;y=594+(i//3)*48
 tx(x,y,'%02d'%(i+1),12.7,dim,1);href(x+33,y,t,k,329,14.5)
finish('只在取得授权后分享位置和健康数据。腕部跌倒检测可能误报或漏报，原型不能作为唯一求救手段。')
c.save()

