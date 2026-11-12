import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
const R=process.env.KLM3_PROJECT_ROOT || path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const SKILL='/Users/baakarshan/.codex/plugins/cache/openai-primary-runtime/presentations/26.1111.10930/skills/presentations';
const PY='/Users/baakarshan/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
const D=JSON.parse(await fs.readFile(path.join(R,'.build/presentation/data.json'),'utf8'));
const P=Presentation.create({slideSize:{width:1280,height:720}});
const C={blue:'#3274A1',orange:'#D9824B',purple:'#8172B3',red:'#BF5B5A',text:'#243447',muted:'#64748B',line:'#D9E1E9'};
const FONT='PingFang SC';
P.theme.defaultFont=FONT;
const source='来源：https://huggingface.co/datasets/imgkkk2004/KuaiLive-M3/tree/417923d442a793b3e92cc7e079dd4b73fe706c30\n运行版本：'+D.version;
const num=x=>Number(x).toLocaleString('en-US');
function text(slide,content,x,y,w,h,size=24,color=C.text,bold=false){
 const q=slide.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 q.text=content;q.text.style={typeface:FONT,fontSize:size,color,bold};return q;
}
function slide(title,sub=''){
 const s=P.slides.add();s.background.fill='#FFFFFF';
 text(s,title,55,32,1170,55,34,C.text,true);
 if(sub)text(s,sub,57,98,1165,42,18,C.muted);
 s.shapes.add({geometry:'rect',position:{left:57,top:91,width:58,height:3},fill:C.purple,line:{fill:'none',width:0}});
 text(s,'KuaiLive-M3  公开样本',57,677,450,22,13,C.muted);
 text(s,String(P.slides.items.length).padStart(2,'0'),1165,677,55,22,13,C.muted);
 s.speakerNotes.text=source;return s;
}
async function img(s,name,x=60,y=150,w=1160,h=490){
 const file=path.join(R,name);const b=await fs.readFile(file);
 s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:'image/png',alt:name.split('/').at(-1),fit:'contain',position:{left:x,top:y,width:w,height:h}});
}
function table(s,values,widths,y=170,h=400){
 const t=s.tables.add({rows:values.length,columns:values[0].length,left:60,top:y,width:1160,height:h,values,columnWidths:widths});
 t.borders.assign({fill:C.line,style:'solid',width:0.7});
 for(let r=0;r<values.length;r++)for(let c=0;c<values[r].length;c++){
  const cell=t.getCell(r,c);cell.fill=r===0?'#EAF1F7':'#FFFFFF';cell.text.style={typeface:FONT,fontSize:20,bold:r===0,color:C.text};
 }
 return t;
}
function chart(s,type,title,categories,series,opts={}){
 return s.charts.add(type,{position:{left:65,top:160,width:1150,height:475},title,titleTextStyle:{typeface:FONT,fontSize:22,fill:C.text},categories,series,hasLegend:series.length>1,
 legend:{position:'bottom',textStyle:{typeface:FONT,fontSize:17,fill:C.muted}},
 xAxis:{textStyle:{typeface:FONT,fontSize:15,fill:C.muted}},yAxis:{textStyle:{typeface:FONT,fontSize:15,fill:C.muted},majorGridlines:{fill:'#E9EDF2',width:0.7,style:'solid'}},...opts});
}
function big(s,label,value,x,y,color=C.purple){text(s,value,x,y,340,70,44,color,true);text(s,label,x,y+75,340,45,21,C.muted);}
let s=slide('短视频与直播用户行为数仓系统','设计与实现');
text(s,'KuaiLive-M3',60,210,650,95,68,C.text,true);
text(s,'离线分层数仓与内容运营分析',63,332,1000,65,34,C.purple);
text(s,'HDFS   Hive Metastore   Spark SQL   Parquet',65,425,1100,50,25,C.muted);
text(s,'小组成员与分工待填写',65,565,1100,45,22,C.muted);
s=slide('1.项目背景','在统一用户与创作者标识下，理解短视频和直播行为');
text(s,'两种内容场景共享用户和创作者，\n播放、观看、曝光与互动记录具有不同粒度。',65,195,1120,100,31);
text(s,'将来源记录整理为可追踪的分层数据，\n支持内容运营分析，并为后续跨域研究保留基础。',65,360,1120,130,31);
s=slide('2.需求分析','五个页面使用同一发布版本，支持单日、自然周和完整区间');
table(s,[['分析主题','展示内容'],['整体概况','活跃用户、观看次数、观看时长'],['用户行为','星期与小时、时长分布与分位数'],['内容与创作者','创作者排行、类别排行、互动表现'],['跨域行为','群体重合、后续直播观看与观察不足'],['数据质量','清洗对账、隔离记录和维度关联']],[300,860],165,440);
s=slide('3.概念设计','用户、短视频、直播场次和创作者共享关联关系');
await img(s,'artifacts/design/entities.png',60,147,850,500);
text(s,'用户和创作者\n作为共享维度。\n\n短视频与类别\n通过关联表连接。\n\n日期统一到\nAsia/Shanghai。',960,205,270,380,24);
s=slide('4.逻辑设计','事实表按各自来源记录粒度建设');
table(s,[['事实表','单行含义'],['dwd_photo_play','一次短视频播放'],['dwd_live_view','一次直播观看'],['dwd_live_exposure','一次直播曝光'],['dwd_live_like / comment / share','一条对应互动事件'],['dwd_live_questionnaire','一条原始问卷记录'],['dwd_photo_interaction_source','一条来源互动汇总，保留原粒度']],[610,550],158,430);
s=slide('4.逻辑设计','维度与标识保持一致，保留来源记录编号');
table(s,[['维度与关联表','关键标识','内容'],['dim_user','user_id','公开用户'],['dim_author','author_id','创作者档案'],['dim_photo','photo_id','视频元数据'],['dim_live_room','room_key','直播场次与时间区间'],['dim_category / dim_date','category_key / event_date','类别路径与日期'],['bridge_photo_category','photo_id / category_key','视频和类别的关联']],[480,360,320],158,440);
s=slide('4.逻辑设计','短视频播放的事实与维度关联');
await img(s,'artifacts/design/core-photo-model-slides.png',110,140,1060,510);
text(s,'PK 标识    FK 关联字段    视频类别通过 bridge_photo_category 关联。',220,650,1000,28,18,C.muted);
s=slide('4.逻辑设计','直播观看的事实与维度关联');
await img(s,'artifacts/design/core-live-model-slides.png',110,140,1060,510);
text(s,'PK 标识    FK 关联字段    维度到事实为 1:N（一对多）',260,650,900,28,18,C.muted);
s=slide('5.物理设计','Spark 通过元数据定位 HDFS 文件，实际容器网络为 klm3-warehouse');
await img(s,'artifacts/design/software-topology.png');
s=slide('6.系统实现','6.1开发工具和部署平台');
await img(s,'artifacts/design/hardware-deployment.png',60,145,810,495);
text(s,'OrbStack Linux ARM64\n\nSpark local[6]\n驱动内存 10 GB\n\nMySQL 8.4.13\nHive Metastore 3.1.3\n\nHDFS 3.4.2\nSpark 3.5.8',920,175,310,420,24);
s=slide('6.系统实现','6.1开发工具和部署平台  Spark 执行过程');
await img(s,'artifacts/design/spark-runtime.png');
s=slide('6.系统实现','6.2 数据来源  固定仓库版本并核验全部文件');
const actual=D.sources.filter(x=>/photo_play|live_interaction|live_show|live_like|live_comment|live_share|photo_interaction/.test(x.file));
const names={photo_play:'短视频播放',live_interaction:'直播观看',live_show:'直播曝光',live_like:'直播点赞',live_comment:'直播评论',live_share:'直播分享',photo_interaction:'短视频互动汇总'};
chart(s,'bar','主要行为来源记录数（百万条）',actual.map(x=>names[x.file.split('.')[0]]),[{name:'来源记录',values:actual.map(x=>x.rows/1000000),fill:C.blue}],{barOptions:{direction:'bar',grouping:'clustered'},hasLegend:false});
s.speakerNotes.text+='\n15个非嵌入文件，13,888,239,960字节。共388,597,366条来源记录。';
s=slide('6.系统实现','6.3 ETL  原始记录保留，异常记录单独追踪');
await img(s,'artifacts/design/processing.png',60,155,1160,395);
text(s,'统一 ID、UTC 时间与毫秒单位。隔离非法时间和负数指标，保留有效重复观看。',65,575,1150,60,24);
s=slide('6.系统实现','6.4 数据分层');
await img(s,'artifacts/design/architecture.png',60,155,780,485);
text(s,'ODS 保留来源\n\nDWD 统一行为明细\n\nDWS 按日期汇总\n\nADS 输出展示统计\n\nDIM 提供共享维度',900,170,330,430,26);
s=slide('6.系统实现','6.5 KPI  人数按所选周期重新去重');
table(s,[['指标','计算方法'],['活跃用户','周期内有效观看的不同用户数'],['观看次数与时长','有效明细计数与观看时长求和'],['完整播放比例','完整播放次数 / 有效播放标记次数'],['互动观看比例','有互动观看数 / 互动字段有效观看数'],['两域重合比例','交集人数 / 并集人数'],['后续直播观看比例','匹配起点数 / 完整观察起点数']],[320,840],160,430);
s=slide('7.多维分析与可视化','整体概况');
const overview=D.tables.ads_overview_day;
const ov=D.tables.ads_cross_domain_period;const period=ov.find(x=>x.period_id.startsWith('all:')).period_id;
const user=ov.find(x=>x.period_id===period&&x.entity==='user_id');
big(s,'活跃用户',num(user.union_count),65,170);big(s,'观看次数',num(overview.reduce((a,x)=>a+x.view_count,0)),450,170);big(s,'两域共同用户',num(user.intersection_count),850,170);
const days=[...new Set(overview.map(x=>x.stat_date.slice(5,10)))].sort();
const ss=['photo','live'].map((domain,i)=>({name:i?'直播':'短视频',values:days.map(d=>overview.find(x=>x.domain===domain&&x.stat_date.slice(5,10)===d)?.viewer_count??0),fill:i?C.orange:C.blue}));
chart(s,'line','两域每日活跃用户',days,ss,{position:{left:65,top:325,width:1150,height:325},lineOptions:{smooth:false}});
s=slide('7.多维分析与可视化','用户行为  星期与小时平均观看次数');await img(s,`artifacts/figures/${D.profile}/slides/hourly-activity.png`,60,142,1160,505);
s=slide('7.多维分析与可视化','内容与创作者  完整区间观看次数排行');await img(s,`artifacts/figures/${D.profile}/slides/creator-ranking.png`,60,142,1160,505);
s=slide('7.多维分析与可视化','跨域行为  每日首次有效短视频结束后，匹配同用户同创作者直播');
const f=D.tables.ads_cross_domain_followup_day;
const totals=[24,168].map(h=>f.filter(x=>x.window_hours===h).reduce((a,x)=>({eligible:a.eligible+x.eligible_anchor_count,matched:a.matched+x.matched_anchor_count,censored:a.censored+x.censored_anchor_count}),{eligible:0,matched:0,censored:0}));
table(s,[['观察窗口','完整观察起点','匹配起点','后续观看比例','观察不足'],...totals.map((x,i)=>[i?'7天':'24小时',num(x.eligible),num(x.matched),(100*x.matched/x.eligible).toFixed(2)+'%',num(x.censored)])],[170,265,230,230,265],185,225);
text(s,'观察截止于北京时间 2026 年 4 月 1 日零时。\n直播开始时间严格晚于短视频结束时间，窗口右端包含在内。',65,480,1150,95,25);
s=slide('7.多维分析与可视化','跨域行为  每日比例与观察不足');await img(s,`artifacts/figures/${D.profile}/slides/cross-domain-followup.png`,60,142,1160,505);
s=slide('7.多维分析与可视化','数据质量与验收');
const q=D.tables.ads_quality_summary;const iso=q.filter(x=>x.rule==='quarantined_rows').reduce((a,x)=>a+Number(x.actual),0);
big(s,'阻断检查失败',num(q.filter(x=>x.blocking&&!x.passed).length),65,165);big(s,'隔离记录',num(iso),450,165);big(s,'质量检查项',num(q.length),850,165);
table(s,[['验收内容','复核方式'],['来源与分层结果','加载数量、清洗数量和跨层观看次数及时长对账'],['跨域窗口','24小时、7天边界与观察不足测试'],['重跑与发布','业务指纹、分区覆盖、表切换失败恢复'],['交互展示','逐页执行、筛选、下载与ADS结果核对']],[290,870],340,280);
if(D.profile==='full'){s=slide('7.多维分析与可视化','完整公开样本的交互展示页面');await img(s,'artifacts/screenshots/14-full-overview.png',60,142,1160,510);}
s=slide('8.结语','保留可复用数据与完整运行证据');
text(s,'完成真实来源接入、维度建模和离线分层加工，\n通过五个页面展示内容运营与跨域行为。',65,195,1150,130,33);
text(s,'代码、环境锁文件、表定义、质量结果、图形源文件\n及开发过程记录共同支持复核与后续开发。',65,385,1150,130,30,C.purple);
for(const [i,sl] of P.slides.items.entries()){
 const blob=await P.export({slide:sl,format:'png',scale:1});await fs.writeFile(path.join(R,'.build/presentation',`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await blob.arrayBuffer()));
}
const candidate=path.join(R,'.build/presentation/candidate.pptx');await(await PresentationFile.exportPptx(P)).save(candidate);
const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
await fs.rm(path.join(R,'.build/presentation/validation.json'),{force:true});
const finalPath=path.join(R,'deliverables/答辩汇报.pptx');
const backupPath=path.join(R,'.build/presentation',`previous-${Date.now()}.pptx`);
let backedUp=false;
try { await fs.rename(finalPath,backupPath); backedUp=true; } catch(e) { if(e.code!=='ENOENT') throw e; }
let res;
try { res=await finalizePresentation({workspaceDir:R,candidatePath:candidate,finalPath:path.join(R,'deliverables/答辩汇报.pptx'),pythonExecutable:PY,integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...[3,5,6,15,19,21].flatMap(n=>['--require-native-table-slide',String(n)])],fontPolicy:{basis:'design',families:[FONT]},requiredNativeChartOwnerSlides:[12,16],requiredNativeTableOwnerSlides:[3,5,6,15,19,21],materializeLiteralChartWorkbooks:true,verifyArtifactToolImport:true,receiptPath:path.join(R,'.build/presentation/validation.json')});
} catch(e) { if(backedUp) await fs.copyFile(backupPath,finalPath); throw e; }
console.log(res);
