from pathlib import Path
from html import escape
import subprocess
R=Path(__file__).resolve().parent
INK='#243447';MUTED='#64748B';LINE='#9AAABC';BLUE='#3274A1';PURPLE='#8172B3';ORANGE='#D9824B'
class S:
 def __init__(self,title,h):
  self.w=1440;self.h=h;self.bg=[];self.lines=[];self.fg=[]
  self.t(720,43,title,32,True,anchor='middle')
 def raw(self,s,layer='fg'):getattr(self,layer).append(s)
 def rect(self,x,y,w,h,fill='white',stroke=LINE,rx=8,dash=False,layer='fg'):
  self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"'+(' stroke-dasharray="7 5"' if dash else '')+'/>',layer)
 def t(self,x,y,t,size=23,bold=False,color=INK,anchor='start'):
  self.raw(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{600 if bold else 400}" fill="{color}" text-anchor="{anchor}">{escape(str(t))}</text>')
 def path(self,d,color=LINE,sw=1.8,arrow=False,dash=False,layer='lines'):
  self.raw(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'+(' marker-end="url(#a-'+color[1:]+')"' if arrow else '')+(' marker-start="url(#a-'+color[1:]+')"' if arrow=='both' else '')+(' stroke-dasharray="7 5"' if dash else '')+'/>',layer)
 def circle(self,x,y,r,fill='white',stroke=LINE,layer='fg'):
  self.raw(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>',layer)
 def title(self,x,y,name,sub=None):
  self.t(x,y,name,25,True,anchor='middle')
  if sub:self.t(x,y+29,sub,19,color=MUTED,anchor='middle')
 def group(self,x,y,w,h,title,color=PURPLE,fill='#FAF9FC'):
  self.rect(x,y,w,h,fill,color,12,True,'bg');self.t(x+19,y+30,title,22,True,color)
 def cube(self,x,y,scale=1,color=PURPLE):
  self.raw(f'<g transform="translate({x} {y}) scale({scale})"><path d="M0,12 L25,0 L50,12 L50,43 L25,56 L0,43 Z" fill="#F3F0F8" stroke="{color}" stroke-width="1.5"/><path d="M0,12 L25,25 L50,12 M25,25 L25,56" fill="none" stroke="{color}" stroke-width="1.5"/></g>')
 def server(self,x,y,w=140,h=95,color=BLUE):
  self.rect(x,y,w,h,'#F7FAFC',color,6)
  for yy in [y+15,y+42,y+69]:
   self.rect(x+10,yy,w-20,16,'white',color,2);self.circle(x+w-24,yy+8,2,color,color)
 def db(self,x,y,w=150,h=110,color=PURPLE):
  self.raw(f'<path d="M{x},{y+20} L{x},{y+h-20} C{x},{y+h+5} {x+w},{y+h+5} {x+w},{y+h-20} L{x+w},{y+20}" fill="#F3F0F8" stroke="{color}" stroke-width="1.7"/>')
  for yy in [y+20+(h-40)*i/2 for i in range(3)]:
   self.raw(f'<path d="M{x},{yy} C{x},{yy+24} {x+w},{yy+24} {x+w},{yy}" fill="none" stroke="{color}" stroke-width="1.5"/>')
  self.raw(f'<ellipse cx="{x+w/2}" cy="{y+20}" rx="{w/2}" ry="20" fill="#F3F0F8" stroke="{color}" stroke-width="1.7"/>')
 def page(self,x,y,w=74,h=92,color=BLUE,label=None):
  self.raw(f'<path d="M{x},{y} L{x+w-18},{y} L{x+w},{y+18} L{x+w},{y+h} L{x},{y+h} Z M{x+w-18},{y} L{x+w-18},{y+18} L{x+w},{y+18}" fill="white" stroke="{color}" stroke-width="1.6"/>')
  if label:self.t(x+w/2,y+h*.58,label,18,True,color,anchor='middle')
  else:
   for i in range(3):self.path(f'M{x+14},{y+34+i*15} L{x+w-13},{y+34+i*15}',color,1.4,layer='fg')
 def monitor(self,x,y,w=240,h=150,color=BLUE,chart=True):
  self.rect(x,y,w,h,'#FAFCFE',color,9);self.path(f'M{x+w/2},{y+h} L{x+w/2},{y+h+23} M{x+w/2-40},{y+h+24} L{x+w/2+40},{y+h+24}',color,3,layer='fg')
  self.path(f'M{x+1},{y+25} L{x+w-1},{y+25}',color,1.4,layer='fg')
  for i in range(3):self.circle(x+13+i*13,y+13,3,color,color)
  if chart:
   for i,v in enumerate([29,47,33,64,48]):self.rect(x+25+i*26,y+h-20-v,17,v,'#DCE9F2',BLUE,0)
   self.path(f'M{x+25},{y+66} C{x+60},{y+45} {x+95},{y+80} {x+145},{y+48} C{x+160},{y+38} {x+190},{y+60} {x+w-18},{y+38}',PURPLE,2.5,layer='fg')
 def chip(self,x,y,w=120,h=110,label='ARM64'):
  for i in range(7):
   a=x+14+i*(w-28)/6;b=y+14+i*(h-28)/6
   self.path(f'M{a},{y-9} L{a},{y} M{a},{y+h} L{a},{y+h+9} M{x-9},{b} L{x},{b} M{x+w},{b} L{x+w+9},{b}',MUTED,2,layer='fg')
  self.rect(x,y,w,h,'#F4F1F8',PURPLE,5);self.rect(x+13,y+13,w-26,h-26,'white',PURPLE,3);self.t(x+w/2,y+h/2+7,label,22,True,PURPLE,'middle')
 def ram(self,x,y,w=205):
  self.rect(x,y,w,60,'#EEF4F8',BLUE,3)
  for i in range(5):self.rect(x+12+i*37,y+12,27,31,'white',BLUE,2)
  for i in range(18):self.path(f'M{x+8+i*11},{y+60} L{x+8+i*11},{y+68}',BLUE,3,layer='fg')
 def ssd(self,x,y,w=205,h=90):
  self.rect(x,y,w,h,'#F4F7FA',MUTED,8);self.rect(x+19,y+19,54,49,'white',MUTED,3)
  self.t(x+w-26,y+49,'SSD',25,True,MUTED,'end')
  for i in range(4):self.circle(x+11+(i%2)*(w-22),y+10+(i//2)*(h-20),2,'white',MUTED)
 def save(self,name):
  colors=[LINE,BLUE,PURPLE,MUTED,ORANGE]
  defs='<defs>'+''.join(f'<marker id="a-{c[1:]}" markerWidth="10" markerHeight="10" refX="3" refY="5" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M0,0 L10,5 L0,10 L3,5 z" fill="{c}"/></marker>' for c in colors)+'</defs>'
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{self.h}" viewBox="0 0 1440 {self.h}"><style>text{{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif}}</style>{defs}<rect width="1440" height="{self.h}" fill="white"/>'+''.join(self.bg+self.lines+self.fg)+'</svg>'
  p=R/'assets'/f'{name}.svg';p.write_text(svg)
  subprocess.run(['rsvg-convert','-w','2160','-o',str(R/'previews'/f'{name}.png'),str(p)],check=True)
  subprocess.run(['rsvg-convert','-f','pdf','-o',str(p.with_suffix('.pdf')),str(p)],check=True)
# SERVICE TOPOLOGY: metadata and block data are separate paths.
s=S('软件部署与服务连接',950)
s.group(25,82,1390,628,'Docker 容器网络  warehouse-net',MUTED,'#FDFDFE')
s.group(510,130,870,225,'表与分区元数据',PURPLE,'#FBFAFD')
s.group(510,385,870,275,'HDFS 文件与数据块',BLUE,'#F8FBFD')
# launch client terminal
s.rect(62,160,335,102,'#243447','#243447',8)
s.t(84,191,'> pipeline.sh',22,True,'white');s.t(84,226,'spark-submit jobs/*.py',19,color='#DAE6EF')
s.path('M229,267 L229,334',MUTED,2,True);s.t(253,304,'启动批任务',20,color=MUTED)
# Spark container
s.rect(62,346,335,208,'white',PURPLE,9);s.cube(83,365,.8);s.t(155,398,'Spark 3.5.8',26,True,PURPLE);s.t(155,429,'local[6]',23,color=MUTED)
for i in range(6):s.rect(90+i*47,466,34,34,'#EAE5F3',PURPLE,4)
s.t(230,530,'6 个任务执行线程',20,color=MUTED,anchor='middle')
# metadata service symbol: small table catalog
s.cube(556,197,.65);s.rect(604,192,155,74,'white',PURPLE,3)
for j in range(1,4):s.path(f'M604,{192+j*18} L759,{192+j*18}',PURPLE,1.2,layer='fg')
for xx in [645,700]:s.path(f'M{xx},192 L{xx},266',PURPLE,1.2,layer='fg')
s.title(668,302,'Hive Metastore','3.1.3  /  :9083')
s.db(1115,180,155,100);s.title(1193,307,'MySQL 8.4','元数据库  /  :3306')
s.path('M785,228 L1100,228',PURPLE,2,True);s.t(945,208,'JDBC',20,color=PURPLE,anchor='middle')
# NN directory icon and DN block rack
s.server(590,438,160,94);s.t(670,568,'NameNode',25,True,BLUE,'middle');s.t(670,596,'目录与块位置  /  :8020',19,color=MUTED,anchor='middle')
s.rect(1088,434,210,100,'white',BLUE,7)
for row in range(2):
 for col in range(4):
  x=1105+col*47;y=451+row*33;s.rect(x,y,34,23,'#DCE9F2' if col%2==0 else '#ECE7F5',BLUE if col%2==0 else PURPLE,2)
s.title(1193,568,'DataNode','Parquet 数据块')
# clear labeled connections
s.path('M402,390 C455,390 456,230 544,230',PURPLE,2,True,True);s.t(440,274,'查表',20,color=PURPLE,anchor='middle')
s.path('M402,443 L578,443',BLUE,2,True,True);s.t(452,420,'块位置',19,color=BLUE,anchor='middle')
s.path('M1081,492 L772,492',MUTED,1.8,True,True);s.t(932,472,'心跳与块汇报',20,color=MUTED,anchor='middle')
s.path('M402,520 C460,520 450,632 560,632 L1320,632 C1360,632 1360,500 1312,500',BLUE,2.7,'both');s.t(850,615,'直接读写数据块',22,True,BLUE,'middle')
# exported local snapshot and front-end
s.page(565,752,65,78,BLUE,'ADS');s.page(650,765,65,78,PURPLE,'版本')
s.t(640,875,'本机发布目录',22,True,anchor='middle')
s.monitor(1080,742,230,115,BLUE);s.t(1195,916,'Streamlit / Plotly',22,True,anchor='middle')
s.path('M230,559 C230,681 340,790 551,790',MUTED,1.8,True);s.t(355,690,'导出结果',20,color=MUTED,anchor='middle')
s.path('M724,800 L1066,800',BLUE,2,True);s.t(892,779,'页面读取固定发布版本',21,color=BLUE,anchor='middle')
s.save('software-topology')
# HARDWARE: physical device -> virtualization -> container allocation -> disk mounts.
s=S('本机硬件与虚拟化部署',925)
s.rect(25,82,1390,808,'#FCFDFE',MUTED,14,layer='bg')
s.t(52,119,'一台物理 Mac',25,True);s.t(52,149,'Apple Silicon / macOS',21,color=MUTED)
# physical components on left
s.chip(104,208,150,130,'ARM64');s.title(180,387,'Apple Silicon','Spark 使用 6 个执行线程')
s.ram(78,453,205);s.title(180,563,'48 GB 统一内存')
s.ssd(78,641,205,90);s.title(180,777,'本地 SSD','数据与发布文件持久化')
# physical-to-virtual boundary
s.group(365,153,1015,465,'Docker Desktop 的 Linux ARM64 虚拟机',PURPLE,'#FBFAFD')
s.t(394,214,'Docker Engine',24,True,PURPLE);s.path('M394,231 L1350,231',PURPLE,1.4,layer='fg')
# container silhouettes as actual nested cubes, not paragraphs
names=[('Spark','14 GiB'),('Metastore','2 GiB'),('MySQL','2 GiB'),('NameNode','1 GiB'),('DataNode','2 GiB')]
for i,(name,mem) in enumerate(names):
 x=398+i*192
 s.cube(x+39,275,1.45,PURPLE if i<3 else BLUE)
 s.t(x+76,390,name,23,True,anchor='middle');s.t(x+76,421,mem,23,color=MUTED,anchor='middle')
# six vCPU slots visual
s.t(397,485,'执行并发',21,True)
for i in range(6):s.rect(517+i*52,460,39,37,'#EAE5F3',PURPLE,4);s.t(536+i*52,486,i+1,19,color=PURPLE,anchor='middle')
s.t(865,486,'local[6]',22,True,PURPLE)
# runtime allocation to memory bar
s.t(397,542,'容器内存预算 24 GiB',22,True);s.t(1085,542,'含预留 3 GiB',21,color=MUTED)
s.path('M270,274 C315,274 312,319 349,319',PURPLE,2,True)
s.path('M288,483 C315,483 312,529 349,529',PURPLE,2,True)
# proportional segmented allocation graphic
x=398;y=565;width=950;amounts=[14,2,2,1,2,3];colors=[PURPLE,'#A294C8','#BDB2D9',BLUE,'#70A0BF','#E7EDF2']
for amount,c in zip(amounts,colors):
 w=width*amount/24;s.rect(x,y,w,28,c,'white',0);x+=w
s.t(397,682,'持久化挂载',22,True)
# mounted files storage glyphs and links to physical SSD
for i,(a,b,c) in enumerate([('HDFS','数据块',BLUE),('MySQL','元数据',PURPLE),('publish/','ADS 结果',BLUE)]):
 xx=487+i*300;s.db(xx,733,125,74,c);s.t(xx+62,840,a,23,True,anchor='middle');s.t(xx+62,869,b,20,color=MUTED,anchor='middle')
s.path('M290,687 C340,687 340,712 410,712 L1250,712',BLUE,2)
for xx in [549,849,1149]:s.path(f'M{xx},712 L{xx},719',BLUE,1.8,True)
s.t(49,859,'运行前保留至少 120 GiB 可用磁盘',19,color=MUTED)
s.save('hardware-deployment')
# SQL RUNTIME: trace a real warehouse query through an operator tree into task partitions.
s=S('Spark SQL 开发与运行机制',1060)
s.page(42,116,84,98,BLUE,'SQL');s.t(84,246,'建表与聚合',20,anchor='middle')
s.page(42,288,84,98,PURPLE,'.py');s.t(84,418,'PySpark',21,anchor='middle')
s.group(180,82,1225,836,'Spark 容器中的本地应用  local[6]',PURPLE,'#FCFBFD')
s.t(207,137,'Driver  驱动程序',26,True,PURPLE)
# plans are distinct operator diagrams rather than descriptive text panels
stage_x=[230,520,810,1100]
for x,title,sub in zip(stage_x,['解析与分析','逻辑优化','物理计划','任务调度'],['绑定表与字段','裁剪列与分区','选择执行算子','划分 Stage']):
 s.t(x+105,196,title,25,True,anchor='middle');s.t(x+105,226,sub,20,color=MUTED,anchor='middle')
# first logical tree: aggregate-filter-scan
for x in stage_x[:3]:
 for yy in [260,320,380]:s.rect(x,yy,210,36,'white',PURPLE,4)
 s.path(f'M{x+105},301 L{x+105},309',PURPLE,1.5,True)
 s.path(f'M{x+105},361 L{x+105},369',PURPLE,1.5,True)
for x,labels in zip(stage_x[:3],[['逻辑聚合','筛选条件','待解析的数据表'],['聚合','列裁剪与筛选','已解析的数据表'],['最终聚合','数据重分区','局部聚合']]):
 for yy,label in zip([288,348,408],labels):s.t(x+105,yy,label,19,color=PURPLE,anchor='middle')
s.rect(810,440,210,36,'white',PURPLE,4);s.t(915,468,'扫描 Parquet',19,color=PURPLE,anchor='middle');s.path('M915,421 L915,429',PURPLE,1.5,True)
# scheduling DAG glyph
for xx,yy,tt in [(1185,275,'S1'),(1185,375,'S2')]:s.circle(xx,yy,27,'#EAE5F3',PURPLE);s.t(xx,yy+8,tt,20,True,PURPLE,'middle')
s.path('M1185,307 L1185,335',PURPLE,1.8,True)
s.t(1231,284,'扫描',19,color=MUTED);s.t(1231,384,'聚合',19,color=MUTED)
for x in [451,741,1031]:s.path(f'M{x},325 L{x+58},325',PURPLE,2,True)
s.path('M131,164 C150,164 152,284 216,284',BLUE,2,True)
s.path('M131,336 C150,336 158,348 216,348',PURPLE,2,True)
# Catalog resolves fields. Icon appears between query planning and execution, with separate link.
s.db(60,516,112,79,PURPLE);s.t(116,631,'Hive Metastore',19,True,anchor='middle')
s.path('M177,555 C205,555 206,456 335,456 C353,456 363,444 363,436',PURPLE,1.8,True,True)
s.t(215,493,'查询表与分区',19,color=PURPLE)
# Local execution: same application boundary explicitly contains a 6-slot executor.
s.group(229,519,1117,328,'本地执行线程池  同一 JVM 内最多并行 6 个 Task',BLUE,'#F8FBFD')
s.path('M1185,408 L1185,506',PURPLE,2,True);s.t(1210,470,'下发任务',20,color=PURPLE)
# three visual stages; each block displays partitions and transformation, not prose.
for x,label in [(264,'扫描与局部聚合'),(665,'Shuffle'),(1064,'最终聚合')]:s.t(x+110,586,label,24,True,BLUE,'middle')
for i in range(6):
 x=264+(i%3)*72;y=620+(i//3)*72;s.rect(x,y,56,49,'#DCE9F2',BLUE,5);s.t(x+28,y+32,'P'+str(i+1),20,True,BLUE,'middle')
# Shuffle bucket paths explicitly fan out / regroup partitions.
for j in range(3):
 yy=626+j*53;s.rect(677,yy,195,36,'white',BLUE,3);s.t(774,yy+25,'按 user_id 分组',18,color=BLUE,anchor='middle')
s.path('M480,645 C552,645 584,643 663,643',BLUE,1.8,True)
s.path('M480,721 C548,721 582,749 663,749',BLUE,1.8,True)
s.path('M480,665 C551,665 579,696 663,696',BLUE,1.8,True)
# result group with simple aggregate bars
s.rect(1090,635,182,130,'white',BLUE,6)
for i,v in enumerate([26,56,40,72]):s.rect(1110+i*36,744-v,22,v,'#DBD3EB',PURPLE,1)
s.path('M878,643 C943,643 969,674 1076,674',BLUE,1.8,True)
s.path('M878,696 L1076,696',BLUE,1.8,True)
s.path('M878,749 C947,749 977,720 1076,720',BLUE,1.8,True)
s.t(374,810,'输入分区示意',20,color=MUTED,anchor='middle');s.t(1181,810,'聚合结果',20,color=MUTED,anchor='middle')
# storage layer: read and write arrows end on the real input/output datasets.
s.page(289,944,70,76,BLUE,'DWD')
s.t(482,981,'HDFS / Parquet',24,True,BLUE)
s.path('M335,939 C335,902 335,875 335,861',BLUE,2,True);s.t(359,910,'读入',20,color=BLUE)
s.page(1146,944,72,76,PURPLE,'DWS')
s.path('M1190,852 L1190,930',BLUE,2,True);s.t(1214,904,'写出',20,color=BLUE)

s.save('spark-runtime')
print('Rendered three diagrams')
