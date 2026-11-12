from pathlib import Path
from html import escape
import subprocess,json
R=Path(__file__).resolve().parent
BLUE='#3274A1';ORANGE='#D9824B';PURPLE='#8172B3';GRAY='#718096';INK='#243447';LIGHT='#DDE4EC'
class Fig:
 def __init__(self,w,h,title):self.w=w;self.h=h;self.bg=[];self.edges=[];self.fg=[];self.nodes={};self.text(w/2,44,title,32,True,anchor='middle')
 def rect(self,x,y,w,h,fill='white',stroke=LIGHT,rx=0,layer='fg',dash=False):getattr(self,layer).append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.5" rx="{rx}"'+(' stroke-dasharray="7 5"' if dash else '')+'/>')
 def text(self,x,y,s,size=22,bold=False,color=INK,anchor='start'):self.fg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{600 if bold else 400}" fill="{color}" text-anchor="{anchor}">{escape(str(s))}</text>')
 def path(self,d,color=GRAY,width=1.6,dash=False,arrow=False):self.edges.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"'+(' stroke-dasharray="7 5"' if dash else '')+(f' marker-end="url(#a{color[1:]})"' if arrow else '')+'/>')
 def dot(self,x,y,color):self.edges.append(f'<circle cx="{x}" cy="{y}" r="3.3" fill="{color}"/>')
 def group(self,x,y,w,h,title,color,fill):self.rect(x,y,w,h,fill,color,10,'bg',True);self.text(x+18,y+32,title,25,True,color)
 def badge(self,x,y,t,color=PURPLE):self.rect(x,y,27,25,'white',color,4);self.text(x+13.5,y+18,t,17,True,color,'middle')
 def entity(self,key,x,y,w,title,rows,color,refs=''):
  header=66;step=34;h=header+len(rows)*step+8
  self.rect(x,y,w,h,'white',color);self.rect(x,y,w,header,'#F0F5F9' if color==BLUE else '#FCF3EC' if color==ORANGE else '#F2EFF7',color)
  self.text(x+12,y+27,title,24,True,color);self.text(x+12,y+53,key,18,color=color)
  for i,t in enumerate(refs):self.badge(x+w-33*(len(refs)-i),y+7,t)
  for i,(typ,cn,field) in enumerate(rows):
   yy=y+header+i*step
   self.path(f'M{x},{yy} L{x+w},{yy}',LIGHT,1)
   self.text(x+10,yy+24,typ,14 if '/' in typ else 16,True,color)
   self.text(x+67,yy+24,cn+'  '+field,18)
  self.nodes[key]={'x':x,'y':y,'w':w,'h':h,'rows':{r[2]:y+header+i*step+17 for i,r in enumerate(rows)}}
  return h
 def tile(self,key,x,y,w,title,subtitle,color,lines=()):
  h=114+len(lines)*28;self.rect(x,y,w,h,'white',color,5);self.rect(x,y,6,h,color,color)
  self.text(x+20,y+31,title,24,True,color);self.text(x+20,y+59,key,18,color=color);self.text(x+20,y+89,subtitle,19)
  for i,t in enumerate(lines):self.text(x+20,y+117+i*28,t,18,color=GRAY)
  self.nodes[key]={'x':x,'y':y,'w':w,'h':h}
 def save(self,name):
  defs='<defs>'+''.join(f'<marker id="a{c[1:]}" markerWidth="9" markerHeight="9" refX="2" refY="4.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L9,4.5 L0,9 L2,4.5 z" fill="{c}"/></marker>' for c in [BLUE,ORANGE,PURPLE,GRAY])+'</defs>'
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}"><style>text{{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif}}</style>{defs}<rect width="{self.w}" height="{self.h}" fill="white"/>'+''.join(self.bg+self.edges+self.fg)+'</svg>'
  p=R/'assets'/f'{name}.svg';p.write_text(svg)
  subprocess.run(['rsvg-convert','-w',str(int(self.w*1.7)),'-o',str(R/'previews'/f'{name}.png'),str(p)],check=True)
  subprocess.run(['rsvg-convert','-f','pdf','-o',str(p.with_suffix('.pdf')),str(p)],check=True)
  return self.nodes
# Full business model. Reference badges avoid drawing 23 crossing shared-key edges.
f=Fig(1680,1810,'完整业务表关系')
f.group(25,82,1630,220,'共享维度',PURPLE,'#FCFBFE')
for key,x,title,field,cn,tag in [('dim_user',45,'用户','user_id','用户编号','U'),('dim_author',590,'创作者','author_id','创作者编号','A'),('dim_date',1135,'日期','event_date','业务日期','D')]:
 f.entity(key,x,140,500,title,[('PK',cn,field)],PURPLE);f.badge(x+460,147,tag)
f.text(45,285,'U 用户关联     A 创作者关联     D 业务日期关联；事实表右上角的标记对应这些共享维度。',21,color=PURPLE)
f.group(25,335,760,1415,'短视频',BLUE,'#FAFCFE');f.group(815,335,840,1415,'直播',ORANGE,'#FFFCFA')
f.entity('dim_photo',55,410,340,'短视频',[('PK','视频','photo_id'),('FK','创作者','author_id'),('','毫秒时长','duration_ms')],BLUE,'A')
f.entity('dwd_photo_play',425,410,340,'播放记录',[('PK','记录','source_record_id'),('FK','用户','user_id'),('FK','创作者','author_id'),('FK','日期','event_date'),('FK','视频','photo_id'),('','观看毫秒','watch_ms')],BLUE,'UAD')
f.entity('dim_category',55,835,340,'视频类别',[('PK','类别','category_key'),('','一级类别','level_1'),('','四级类别','level_4')],BLUE)
f.entity('bridge_photo_category',55,1200,340,'视频类别关联',[('PK/FK','视频','photo_id'),('PK/FK','类别','category_key')],BLUE)
f.entity('dwd_photo_interaction_source',425,1050,340,'来源汇总互动',[('PK','记录','source_record_id'),('FK','用户','user_id'),('FK','创作者','author_id'),('FK','视频','photo_id'),('','导入批次','ingest_batch')],BLUE,'UA')
# Domain relationships: 1/N labels sit away from both tables and connector paths.
f.path('M400,509 C410,509 410,509 420,509',BLUE);f.text(409,493,'1:N',16,True,BLUE,'middle')
f.path('M400,550 C408,550 408,1185 420,1185',BLUE);f.text(450,900,'1:N',18,True,BLUE)
f.path('M225,1014 L225,1195',BLUE);f.text(249,1110,'1:N',19,True,BLUE)
f.path('M50,530 C34,530 34,1300 50,1300',BLUE);f.text(70,1110,'1:N',18,True,BLUE)
f.text(75,1450,'视频通过关联表对应多个类别',22,True,BLUE)
f.text(75,1490,'来源汇总按原始统计粒度保存',21,color=GRAY)
f.text(75,1525,'有可靠源日期时再按日组织',21,color=GRAY)
# Live content and all six live facts.
f.entity('dim_live_room',845,410,360,'直播场次',[('PK','场次键','room_key'),('','直播原编号','live_id'),('FK','主播','author_id'),('','开始时刻','start_ts'),('','结束时刻','end_ts')],ORANGE,'A')
f.entity('dwd_live_view',1260,410,370,'观看记录',[('PK','记录','source_record_id'),('FK','用户','user_id'),('FK','创作者','author_id'),('FK','日期','event_date'),('FK','场次键','room_key'),('','直播原编号','live_id')],ORANGE,'UAD')
for key,x,y,title,timecol in [('dwd_live_exposure',845,835,'直播曝光','show_ts'),('dwd_live_like',1260,835,'直播点赞','like_ts'),('dwd_live_comment',845,1180,'直播评论','comment_ts'),('dwd_live_share',1260,1180,'直播分享','share_ts')]:
 f.entity(key,x,y,360 if x==845 else 370,title,[('PK','记录','source_record_id'),('FK','用户','user_id'),('FK','创作者','author_id'),('FK','日期','event_date'),('','直播原编号','live_id'),('','行为时刻',timecol)],ORANGE,'UAD')
f.entity('dwd_live_questionnaire',1050,1500,425,'直播问卷',[('PK','回答','source_record_id'),('FK','用户','user_id'),('FK','创作者','author_id'),('','直播原编号','live_id'),('','关联结果','link_status')],ORANGE,'UA')
# Only viewing fact has a formal room_key FK. Raw-ID joins are candidates until checked.
f.path('M1210,455 L1255,455',ORANGE,1.8);f.text(1232,437,'1:N',17,True,ORANGE,'middle')
f.path('M1210,527 L1232,527 L1232,1495',ORANGE,1.5,True)
for key in ['dwd_live_exposure','dwd_live_like','dwd_live_comment','dwd_live_share']:
 n=f.nodes[key];yy=n['rows']['live_id'];xx=n['x']+n['w']+5 if n['x']<1200 else n['x']-5;f.path(f'M1232,{yy} L{xx},{yy}',ORANGE,1.5,True);f.dot(1232,yy,ORANGE)
f.text(1215,760,'编号核对',18,color=ORANGE,anchor='end')
f.text(840,1787,'1:N 表示一对多；橙色虚线按 live_id 核对唯一性或时间，问卷保留关联结果。',21,color=GRAY,anchor='middle')
er=f.save('complete-business-model')
assert len(er)==15
# Dependency graph: the six DWS and eight ADS have exact names, with a separate detail bypass.
f=Fig(1680,1880,'分层表加工依赖')
f.group(25,82,460,220,'ODS 原始表',GRAY,'#FCFDFE')
for i,(title,color) in enumerate([('短视频',BLUE),('直播',ORANGE),('元数据',PURPLE)]):
 x=55+i*143;f.rect(x,140,112,82,'white',color,3);f.text(x+56,177,title,21,True,color,'middle');f.text(x+56,207,'CSV / PQ',16,color=color,anchor='middle')
f.text(50,267,'按源版本原样接入，保存来源与记录位置',19,color=GRAY)
f.group(610,82,1045,220,'DIM 维度与类别关联',PURPLE,'#FCFBFE')
for i,(cn,key) in enumerate([('用户','dim_user'),('创作者','dim_author'),('日期','dim_date'),('视频','dim_photo'),('直播场次','dim_live_room'),('类别','dim_category'),('视频类别关联','bridge_photo_category')]):
 x=630+(i%4)*254;y=137+(i//4)*74;f.rect(x,y,235,60,'white',PURPLE,4);f.text(x+12,y+24,cn,21,True,PURPLE);f.text(x+12,y+47,key,16,color=PURPLE)
f.group(25,349,475,1325,'DWD 行为明细',GRAY,'#FCFDFE')
f.group(600,349,475,1325,'DWS 每日汇总',GRAY,'#FCFDFE')
f.group(1175,349,480,1325,'ADS 展示结果',GRAY,'#FCFDFE')
f.path('M255,307 L255,336',GRAY,1.6,arrow=True);f.text(280,332,'清洗',19,color=GRAY)
f.path('M490,173 L598,173',PURPLE,1.6,arrow=True);f.text(547,151,'整理维度',18,color=PURPLE,anchor='middle')
f.path('M615,273 C535,273 540,325 510,325',PURPLE,1.6,True,True);f.text(530,261,'维度关联',18,color=PURPLE)
dwd=[('dwd_photo_play','短视频播放','逐次播放与完播',BLUE),('dwd_live_view','直播观看','逐次观看与会话内互动',ORANGE),('dwd_live_exposure','直播曝光','未进入直播间的曝光',ORANGE),('dwd_live_like','直播点赞','逐次点赞操作',ORANGE),('dwd_live_comment','直播评论','评论明细',ORANGE),('dwd_live_share','直播分享','分享明细与结果',ORANGE),('dwd_photo_interaction_source','短视频来源汇总','保留来源统计粒度',BLUE),('dwd_live_questionnaire','直播问卷','回答与关联结果',ORANGE)]
for i,(key,cn,sub,c) in enumerate(dwd):f.tile(key,45,398+i*154,435,cn,sub,c)
dws=[('dws_user_domain_day','用户每日行为','日期 + domain + 用户'),('dws_author_domain_day','创作者每日表现','日期 + domain + 创作者'),('dws_domain_day','两域每日概况','日期 + domain'),('dws_photo_day','视频每日表现','日期 + 视频'),('dws_live_room_day','场次每日表现','日期 + 场次'),('dws_category_day','类别每日表现','日期 + 类别')]
for i,(key,cn,sub) in enumerate(dws):f.tile(key,620,398+i*211,435,cn,sub,PURPLE)
ads=[('ads_overview_day','整体概况','次数、时长与活跃用户'),('ads_creator_rank','创作者与内容排行','作者排行与内容表现'),('ads_category_rank','类别排行','按类别汇总与比较'),('ads_hourly_activity','观看时段','按小时统计与去重'),('ads_cross_domain_period','两域用户与作者重合','按所选周期重建集合'),('ads_cross_domain_followup_day','后续直播观看','同用户同作者 24h / 7d'),('ads_followup_lag_hist','首次后续观看间隔','按首次匹配间隔分组'),('ads_quality_summary','数据质量','加载、异常、关联与对账')]
for i,(key,cn,sub) in enumerate(ads):f.tile(key,1195,398+i*154,440,cn,sub,PURPLE)
# Watch sources have separate buses so video-only and live-only aggregates remain distinct.
for bus,key,c,targets in [(530,'dwd_photo_play',BLUE,[0,1,2,3,5]),(570,'dwd_live_view',ORANGE,[0,1,2,4])]:
 n=f.nodes[key];sy=n['y']+68;target_ys=[f.nodes[dws[i][0]]['y']+58+(14 if c==ORANGE and i<3 else 0) for i in targets]
 f.path(f'M485,{sy} C{bus-10},{sy} {bus},{sy} {bus},{sy}',c,1.8);f.path(f'M{bus},{min(target_ys+[sy])} L{bus},{max(target_ys+[sy])}',c,1.7)
 for yy in target_ys:f.path(f'M{bus},{yy} L608,{yy}',c,1.6,arrow=True);f.dot(bus,yy,c)
f.text(550,386,'按日分组',19,color=GRAY,anchor='middle')
# Main daily aggregates and content detail inputs.
connections=[('dws_user_domain_day','ads_overview_day'),('dws_domain_day','ads_overview_day'),('dws_author_domain_day','ads_creator_rank'),('dws_photo_day','ads_creator_rank'),('dws_live_room_day','ads_creator_rank'),('dws_category_day','ads_category_rank')]
for j,(a,b) in enumerate(connections):
 u=f.nodes[a];v=f.nodes[b];sy=u['y']+68;ty=v['y']+54+(j%3)*17;xx=1100+(j%3)*16
 f.path(f'M1060,{sy} C{xx},{sy} {xx},{ty} 1183,{ty}',PURPLE,1.5,arrow=True)
# A dedicated bottom route represents direct recomputation from detail, not a false DWS dependency.
f.rect(30,1734,1620,114,'#FAF8FD',PURPLE,8,'bg')
f.text(50,1770,'明细回查与质量检查',24,True,PURPLE)
f.text(50,1806,'观看明细：小时、周期去重、跨域窗口    事件与来源汇总：独立统计    问卷：关联后辅助展示',21,color=PURPLE)
# collector from all DWD facts follows the left inner border, outside the table bodies
f.path('M35,450 L35,1699 C35,1720 45,1730 80,1730',GRAY,1.2,True,True)
for i,(key,*_) in enumerate(dwd):
 yy=f.nodes[key]['y']+74;f.path(f'M40,{yy} L35,{yy}',GRAY,1.2,True)
# Watching facts alone supply temporal and period recomputation.
watch_targets=['ads_creator_rank','ads_hourly_activity','ads_cross_domain_period','ads_cross_domain_followup_day','ads_followup_lag_hist']
targets=[(key,f.nodes[key]['y']+(106 if key=='ads_creator_rank' else 90)) for key in watch_targets]
f.path('M505,489 L505,1693 C505,1708 1115,1708 1115,1693 L1115,'+str(min(y for _,y in targets)),PURPLE,1.7,True)
for key in ['dwd_photo_play','dwd_live_view']:
 yy=f.nodes[key]['y']+91;f.path(f'M485,{yy} L505,{yy}',PURPLE,1.5,True);f.dot(505,yy,PURPLE)
for key,yy in targets:
 f.path(f'M1115,{yy} L1183,{yy}',PURPLE,1.6,True,True);f.dot(1115,yy,PURPLE)
# Quality consumes all source records and run/check logs, on its own route.
qy=f.nodes['ads_quality_summary']['y']+90
f.path(f'M1155,1730 L1155,{qy+18} Q1155,{qy} 1173,{qy} L1183,{qy}',GRAY,1.6,True,True)
f.text(1230,1706,'质量检查结果',19,color=GRAY,anchor='middle')
lineage=f.save('warehouse-table-lineage')
(R/'model-manifest.json').write_text(json.dumps({'business_tables':list(er),'lineage_tables':list(lineage),'dws':dws,'ads':ads,'connections':connections},ensure_ascii=False,indent=2))
print('Rendered 15-table model and table lineage')
