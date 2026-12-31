import fs from 'node:fs/promises'
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
const {items,nets}=JSON.parse(await fs.readFile('tmp/list.json','utf8'))
const w=Workbook.create(), s=w.worksheets.add("采购清单"), t=w.worksheets.add("逐线核对")
const ink='#173653',blue='#096E83', font='Microsoft YaHei', amber='#FFF2D3'
const cell=(s,a,v)=>s.getRange(a).values=[[v]]
function setup(s,end,n,widths,title,head,labels){
 s.showGridLines=false
 s.tabColor=(head===7?ink:blue)
 const r=s.getRange('A1:'+end+n)
 r.format.font={name:font,size:10,color:ink}
 r.format.verticalAlignment='center'
 r.format.rowHeightPx=34
 widths.forEach((v,i)=>s.getRangeByIndexes(0,i,n,1).format.columnWidthPx=v)
 s.getRange('A1').format.rowHeightPx=8
 cell(s,'A2',title)
 const titleRow=s.getRange('A2:'+end+'2')
 titleRow.format.font={name:font,size:15,bold:true,color:ink}
 titleRow.format.rowHeightPx=39
 titleRow.format.borders={bottom:{style:'medium',color:blue}}
 const header=s.getRange('A'+head+':'+end+head)
 header.values=[labels];header.format.fill=ink
 header.format.font={name:font,size:10,bold:true,color:'#FFFFFF'}
 header.format.horizontalAlignment='center'
 header.format.borders={insideVertical:{style:'thin',color:'#FFFFFF'}}
 header.format.rowHeightPx=33
 for(let row=head+1;row<=n;row+=2)s.getRange('A'+row+':'+end+row).format.fill='#EFF5F8'
 s.freezePanes.freezeRows(head)
}
const n=7+items.length, m=5+nets.length
setup(s,'K',n,[61,115,256,51,54,85,85,93,96,86,391],"智能手环硬件采购清单（人民币）",7,
['编号','用途','采购关键词及规格','单位','数量','单价低估','单价高估','小计低估','小计高估','进度','选型与到货检查'])
s.getRange('A8:K'+n).values=items.map(v=>[...v.slice(0,7),null,null,'待核对',v[7]])
s.getRange('A8:K'+n).format.rowHeightPx=51
s.getRange('K8:K'+n).format.wrapText=true
s.getRange('C8:C'+n).format.wrapText=true
s.getRange('D8:D'+n).format.horizontalAlignment='center'
s.getRange('E8:G'+n).format.fill=amber
s.getRange('J8:J'+n).format.fill=amber
s.getRange('J8:J'+n).dataValidation={rule:{type:'list',values:['待核对','已下单','已到货','自备','暂缓']}}
s.getRange('J8:J'+n).conditionalFormats.addCustom('J8="已到货"',{fill:'#D9F2E8',font:{color:'#006C55'}})
s.getRange('E8:E'+n).setNumberFormat('0')
s.getRange('F8:I'+n).setNumberFormat('#,##0.00')
s.getRange('A8:A'+n).format.font={name:font,bold:true,size:10,color:blue}
s.getRange('H8:I'+n).formulas=items.map((v,i)=>['F','G'].map(c=>'=IF(COUNT(E'+(i+8)+':G'+(i+8)+')=3,E'+(i+8)+'*'+c+(i+8)+',"缺数据")'))
s.getRange('H8:I'+n).conditionalFormats.addCustom('OR($F8>$G8,$E8<0,$F8<0,COUNT($E8:$G8)<3)',{fill:'#FDDDD2',font:{color:'#A43F1A'}})
const last=items.findIndex(x=>x[0][0]==='D')+7
for(const [r,label,lo,hi] of [[3,'A 至 C   台架必备（元）',8,last],[4,'D   按需采购（元）',last+1,n]]){
cell(s,'A'+r,label);s.getRange('H'+r+':I'+r).formulas=[['H','I'].map(k=>'=IF(COUNT('+k+lo+':'+k+hi+')=ROWS('+k+lo+':'+k+hi+'),SUM('+k+lo+':'+k+hi+'),"缺数据")')]}
s.getRange('H3:I4').setNumberFormat('#,##0.00')
s.getRange('H3:I4').format.font={name:font,bold:true,size:11,color:blue}
cell(s,'E3','估算下限和上限（元）')
cell(s,'E4','两组费用分别统计')
cell(s,'A5','黄色列可改。数量按实际要买的件数填，已有或套装包含的填 0。进度只作记录，不影响金额。')
cell(s,'A6','金额是单套原型的备款估算，未询价。另计通信、云服务、运费和定制 PCB 费用。技术资料链接见配套接线手册。')
s.getRange('A5:K6').format.font={name:font,size:10,color:'#435D71'}
s.getRange('A5:K6').format.rowHeightPx=26
s.dataValidations.add({range:'E8:E'+n,rule:{type:'whole',operator:'between',formula1:0,formula2:9999}})
for(const id of ['B01','C01','D01']){const i=items.findIndex(v=>v[0]===id)+8;s.getRange('A'+i+':K'+i).format.borders={top:{style:'medium',color:'#7AA4B3'}}}
setup(t,'F',m,[60,209,163,221,151,480],'台架接线核对表',5,['标号','模块','模块端','目标端','排针或参数','接线检查'])
cell(t,'A3','适用 ESP32-S3-DevKitC-1 v1.1。IO 后为 GPIO 号，J1 后为排针序号。斜杠分隔的端子按顺序一一对应。')
cell(t,'A4','先测串口电平再接线。AUX5 是辅助电源正极。电源共地，各路 5 V 正极分开。')
t.getRange('A6:F'+m).values=nets.map(r=>r.map(x=>x.startsWith('0x')?'地址 '+x:x))
t.getRange('A6:F'+m).format.rowHeightPx=49
t.getRange('B6:F'+m).format.wrapText=true
t.getRange('D6:D'+m).format.font={name:font,size:10,bold:true,color:blue}
t.getRange('A4:F4').format.font={name:font,size:10,bold:true,color:'#A54B1B'}
function near(a,b){if(Math.abs(a-b)>0.001||typeof a!=='number')throw Error(a+' vs '+b)}
w.recalculate()
const totals=s.getRange("H3:I4").values
console.log("Original",totals)
near(totals[0][0],202.1);near(totals[0][1],444);near(totals[1][0],155.2);near(totals[1][1],391)
cell(s,'E8',0);w.recalculate();near(s.getRange("H3").values[0][0],170.1)
cell(s,'E8',1);w.recalculate()
console.log((await w.inspect({kind:"table",range:"采购清单!H3:I4",include:"values,formulas",tableMaxRows:2,tableMaxCols:2})).ndjson)
console.log((await w.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME[?]|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",options:{useRegex:true,maxResults:3},summary:"错误扫描"})).ndjson)
for(const [sheetName,range,f] of [['采购清单','A1:K18','a'],['采购清单','A19:K40','b'],['逐线核对','A1:F28','c']]){
 const b=await w.render({sheetName,range,scale:0.94,format:'png'})
 await fs.writeFile('tmp/'+f+'.png',new Uint8Array(await b.arrayBuffer()))
}
const o=await SpreadsheetFile.exportXlsx(w)
await o.save("outputs/01a2cb65-c81b-7520-885c-929cbacdb8c7/手环硬件采购清单.xlsx")
