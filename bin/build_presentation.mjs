import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const {Presentation,PresentationFile}=await import(pathToFileURL(process.env.KLM3_ARTIFACT_MODULE || '/Users/baakarshan/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs').href);
const R=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const specs=JSON.parse(await fs.readFile(path.join(R,'.lark-slides/plan/VEaxsD0julT1v8dlXgXcZYJFneh/content.json'),'utf8'));
const P=Presentation.create({slideSize:{width:960,height:540}});const FONT='PingFang SC';P.theme.defaultFont=FONT;
const colors=['#3274A1','#D9824B','#8172B3'];const out=path.join(R,'.build/redesign/slides');await fs.mkdir(out,{recursive:true});
function text(s,value,x,y,w,h,size=20,color='#243447',bold=false,align='left'){
 const q=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});q.text=value;q.text.style={typeface:FONT,fontSize:size,color,bold,alignment:align,verticalAlignment:'middle',insets:0,wrap:'square'};return q;
}
const nativeChartPages=[],nativeTablePages=[];
for(const [i,p] of specs.entries()){
 const s=P.slides.add();s.background.fill='#FFFFFF';
 if(p.chapter)text(s,p.chapter,48,28,864,22,13,'#64748B');
 text(s,p.title,48,65,864,62,30,'#243447',true);
 if(p.big){for(const [j,[value,label]] of p.big.entries()){const w=864/p.big.length,x=48+j*w;text(s,value,x,215,w,90,54,colors[j],true,'center');text(s,label,x,312,w,40,22,'#243447',false,'center');}}
 else if(p.chart){
  nativeChartPages.push(i+1);const q=p.chart;
  s.charts.add(q.type==='column'?'bar':q.type,{position:{left:60,top:132,width:840,height:318},categories:q.categories,series:q.series.map(x=>({name:x.name,values:x.values,fill:x.color})),hasLegend:q.series.length>1,legend:{position:'top',textStyle:{typeface:FONT,fontSize:16,fill:'#536171'}},xAxis:{textStyle:{typeface:FONT,fontSize:q.type==='bar'?14:14,rotation:0,fill:'#536171'}},yAxis:{textStyle:{typeface:FONT,fontSize:14,fill:'#536171'},majorGridlines:{fill:'#EDF0F4',width:.7,style:'solid'}},...(q.type==='bar'||q.type==='column'?{barOptions:{direction:q.type==='bar'?'bar':'column',grouping:'clustered'}}:{lineOptions:{smooth:false}})});
  text(s,q.unit,62,110,160,22,15,'#64748B');
 } else if(p.table){
  nativeTablePages.push(i+1);const rows=p.table,cols=rows[0].length;const t=s.tables.add({rows:rows.length,columns:cols,left:48,top:136,width:864,height:rows.length<8?300:328,values:rows,columnWidths:Array(cols).fill(864/cols)});t.borders.assign({fill:'#DDE3EB',style:'solid',width:.5});
  for(let row=0;row<rows.length;row++)for(let col=0;col<cols;col++){const c=t.getCell(row,col);c.fill=row===0?'#EBF0F6':'#FFFFFF';c.text.style={typeface:FONT,fontSize:17,bold:row===0,color:'#243447',alignment:'center',verticalAlignment:'middle',insets:4};}
 } else if(p.image){
  const b=await fs.readFile(path.join(R,p.image));s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:'image/png',alt:p.title,fit:'contain',position:{left:48,top:136,width:864,height:320}});
 }
 if(p.explanation)text(s,p.explanation,48,477,864,43,18,'#536171');
 s.speakerNotes.text='KuaiLive-M3公开样本，2026年3月4日至31日。\n'+p.explanation;
 const b=await P.export({slide:s,format:'png',scale:1.5});await fs.writeFile(path.join(out,`page-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await b.arrayBuffer()));
}
const candidate=path.join(out,'candidate.pptx');await(await PresentationFile.exportPptx(P)).save(candidate);
const SKILL='/Users/baakarshan/.codex/plugins/cache/openai-primary-runtime/presentations/26.1111.10930/skills/presentations';
const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
try {await fs.rename(path.join(R,'deliverables/答辩汇报.pptx'),path.join(out,'previous-'+Date.now()+'.pptx'));} catch(e){if(e.code!=='ENOENT')throw e;}
try {await fs.rename(path.join(out,'validation.json'),path.join(out,'validation-'+Date.now()+'.json'));} catch(e){if(e.code!=='ENOENT')throw e;}
const result=await finalizePresentation({workspaceDir:R,candidatePath:candidate,finalPath:path.join(R,'deliverables/答辩汇报.pptx'),pythonExecutable:'/Users/baakarshan/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','9144000,5143500','--validate-heading-fit',...nativeTablePages.flatMap(n=>['--require-native-table-slide',String(n)])],fontPolicy:{basis:'design',families:[FONT]},requiredNativeChartOwnerSlides:nativeChartPages,requiredNativeTableOwnerSlides:nativeTablePages,materializeLiteralChartWorkbooks:true,verifyArtifactToolImport:true,receiptPath:path.join(out,'validation.json')});
console.log(result);
