const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const code = fs.readFileSync(path.join(__dirname,'../panel_api.js'),'utf8');
const listeners = {};
const ctx = {clearRect(){},beginPath(){},moveTo(){},lineTo(){},stroke(){},fillText(){},arc(){},fill(){}};
const elements = {};
function element(id) { return elements[id] ||= {id, value:'2', files:[{name:'fixture.csv'}], disabled:false, textContent:'', style:{}, children:[], classList:{add(){},remove(){}}, addEventListener(n,fn){listeners[id+':'+n]=fn}, replaceChildren(){this.children=[]}, append(x){this.children.push(x)}, getContext(){return ctx}, removeAttribute(key){delete this[key]},width:800,height:260}; }
const doc = {readyState:'complete',getElementById:element,createElement:()=>element('new'+Math.random())};
let pending=[];
const sandbox={document:doc,module:{exports:{}},console,AbortController,Blob,URL,setTimeout,clearTimeout,Date,Number,Set,Math,Error,FormData:class extends Map {append(key,value){this.set(key,value)}},XMLHttpRequest:class {
  constructor(){this.upload={}}
  open(method,url){assert.equal(method,'POST');this.url=url}
  send(form){this.form=form;pending.push(this)}
  abort(){this.onabort()}
  reject(){this.onerror()}
  resolve(response){this.status=response.status;this.responseText=JSON.stringify(response.body);this.onload()}
}};

vm.runInNewContext(code,sandbox);
const {validate,makeCSV}=sandbox.module.exports;
const version='sha256:'+'0'.repeat(64);
const base={fuente:'api_modelo',k_solicitado:2,k_aplicado:2,recibidos:3,validos:2,modelo_version:version,modelo_origen:'fixture/seleccion.joblib',fechas:['2020-01-01','2020-01-02','2020-01-03'],resultados:[{suministro_id:'B,001',puntuacion:.74049,posicion:1,curva:[4,null,3]},{suministro_id:'A"2',puntuacion:.74041,posicion:2,curva:[4,null,3]}],excluidos:[{suministro_id:'C',codigo:'SIN_LECTURAS',registro:3}],avisos:[]};
const response = payload => ({ok:true,status:200,body:payload});
const event={preventDefault(){}};
async function tick(){await new Promise(r=>setImmediate(r))}
(async()=>{
  validate(base,2);
  const csv=makeCSV(base); assert(csv.includes('"B,001",1,0.74049')); assert(csv.includes('"A""2",2,0.74041')); assert(csv.includes('\r\n')); assert(csv.indexOf('B,001')<csv.indexOf('A""2'));
  assert.throws(()=>validate({...base,fechas:['2020-01-03','2020-01-01']},2));
  const submit=listeners['apiForm:submit'];
  let run=submit(event); const historical=pending.shift();
  assert.equal(historical.url,'/priorizaciones'); assert.deepEqual([...historical.form.keys()],['archivo','k']);
  historical.resolve(response(base)); await run;
  assert.equal(element('apiExport').disabled,false); assert.equal(element('apiRows').children.length,2); assert.equal(element('apiRequested').textContent,2);
  element('apiK').value='5'; run=submit(event); assert.equal(element('apiExport').disabled,true);
  pending.shift().resolve(response({...base,k_solicitado:5,avisos:[{codigo:'CUPO_REDUCIDO',k_solicitado:5,k_aplicado:2}]})); await run;
  assert.equal(element('apiNotices').children.length,1); assert.equal(element('apiApplied').textContent,2);
  element('apiK').value='1'; run=submit(event); pending.shift().resolve(response({...base,k_solicitado:1,k_aplicado:0,recibidos:1,validos:0,resultados:[],excluidos:[{suministro_id:'C',codigo:'SIN_LECTURAS',registro:2}],avisos:[{codigo:'CUPO_REDUCIDO',k_solicitado:1,k_aplicado:0}]})); await run;
  assert.equal(element('apiExport').disabled,true); assert.match(element('apiStatus').textContent,/Ningún/);
  run=submit(event); pending.shift().resolve({ok:false,status:422,body:({errores:[{codigo:'FECHA_INVALIDA',mensaje:'Fecha inválida',registro:1,columna:'2020/2/30'}]})}); await run; assert.match(element('apiStatus').textContent,/FECHA_INVALIDA/); assert.equal(element('apiRows').children.length,0);
  assert.doesNotMatch(element('apiStatus').textContent,/calendario del modelo SGCC/);
  const dates=Array.from({length:500},(_,i)=>({codigo:'FECHA_AUSENTE',columna:'fecha-'+i}));
  dates.push({codigo:'FECHA_EXTRA',columna:'2013/02/01'});
  run=submit(event); pending.shift().resolve({status:422,body:{errores:dates}}); await run;
  const message=element('apiStatus').textContent;
  assert.match(message,/Fechas que faltan: 500/); assert.match(message,/Fechas adicionales: 1/);
  assert.match(message,/fecha-2/); assert.doesNotMatch(message,/fecha-3/);
  element('apiK').value='2'; const old=submit(event), oldPending=pending.shift(); const newer=submit(event), newPending=pending.shift(); newPending.resolve(response(base)); await newer; oldPending.resolve(response({...base,modelo_origen:'antiguo'})); await old; assert.equal(element('apiOrigin').textContent,'fixture/seleccion.joblib');
  run=submit(event); pending.shift().reject(new TypeError('network')); await run; assert.match(element('apiStatus').textContent,/API inaccesible/); assert.equal(element('apiExport').disabled,true);
  run=submit(event); pending.shift().resolve({ok:false,status:500}); await run; assert.match(element('apiStatus').textContent,/Error del servidor/);
  run=submit(event);
  const xhr=pending.shift();
  assert.equal(xhr.timeout,600000);
  assert.equal(element('transfer').hidden,false);
  assert.equal(element('uploadMeter').value,undefined);
  xhr.upload.onprogress({lengthComputable:true,loaded:35,total:100});
  assert.match(element('apiStatus').textContent,/35 %/);
  xhr.upload.onload();
  assert.equal(element('uploadMeter').value,undefined);
  assert.match(element('apiStatus').textContent,/Analizando/);
  xhr.ontimeout(); await run;
  assert.match(element('apiStatus').textContent,/10 minutos.*informe/);
  assert.equal(element('transfer').hidden,true);
  run=submit(event); const abandoned=pending.shift(); listeners['cancelUpload:click'](); await run;
  assert.match(element('apiStatus').textContent,/cancelada/);
  const fresh=submit(event); const active=pending.shift();
  abandoned.upload.onload(); abandoned.upload.onprogress({lengthComputable:true,loaded:8,total:10});
  assert.equal(element('apiStatus').textContent,'Enviando el archivo…');
  active.ontimeout();await fresh;assert.match(element('apiStatus').textContent,/durante el envío/);
  element('routeMode').value='experimental';
  const meta={inicio:'2020-01-01',fin:'2022-10-30',corte:'2022-10-31',unidad:'kWh/día',zona:'UTC',fuente_datos:'Prueba, "v1"'};
  for(const [key,value] of Object.entries(meta)) element(({inicio:'inicioVentana',fin:'finVentana'})[key]||key).value=value;
  run=submit(event); const pilot=pending.shift();
  assert.equal(pilot.url,'/experimental/v1/priorizaciones');
  assert.deepEqual(Object.fromEntries(pilot.form),{archivo:element('apiFile').files[0],k:'2',...meta});
  const result={...base,...meta,contrato:'diario-1034-v1-experimental'};
  pilot.resolve(response(result)); await run;
  assert.equal(element('apiExport').disabled,false);
  const lines=makeCSV(result).trimEnd().split('\r\n');
  assert.equal(lines[0],'CONS_NO,posicion,puntuacion,modelo_version,modelo_origen,contrato,fuente_datos,zona,unidad,corte');
  assert.equal(lines.length,3);
  for(const row of lines.slice(1)) assert(row.endsWith(',"diario-1034-v1-experimental","Prueba, ""v1""","UTC","kWh/día","2022-10-31"'));
  element('routeMode').value='short90';
  const shortDates=Array.from({length:90},(_,i)=>new Date(Date.UTC(2015,9,3+i)).toISOString().slice(0,10));
  const shortMeta={inicio:shortDates[0],fin:shortDates[89],corte:shortDates[89],unidad:'kWh/día',zona:'UTC',fuente_datos:'SGCC demo'};
  for(const [key,value] of Object.entries(shortMeta)) element(({inicio:'inicioVentana',fin:'finVentana'})[key]||key).value=value;
  run=submit(event); const shortRequest=pending.shift();
  assert.equal(shortRequest.url,'/experimental/v2/90d/priorizaciones');
  assert.deepEqual(Object.fromEntries(shortRequest.form),{archivo:element('apiFile').files[0],k:'2',...shortMeta});
  const shortResult={...base,fechas:shortDates,resultados:base.resultados.map(r=>({...r,curva:Array(90).fill(1)})),experimental:true,validacion_externa:false,contrato:'sgcc-diario-90-v2-experimental',inicio:shortMeta.inicio,fin:shortMeta.fin,corte:shortMeta.corte,unidad_declarada:shortMeta.unidad,zona_declarada:shortMeta.zona,fuente_datos_declarada:shortMeta.fuente_datos};
  shortRequest.resolve(response(shortResult)); await run;
  assert.equal(element('apiExport').disabled,false);
  assert.match(element('windowResult').textContent,/90 días/);
  assert.match(makeCSV(validate(shortResult,2,true,true)),/SGCC demo/);
  element('routeMode').value='external90';
  const foreignDates=Array.from({length:90},(_,i)=>new Date(Date.UTC(2012,10,1+i)).toISOString().slice(0,10));
  const foreignMeta={inicio:foreignDates[0],fin:foreignDates[89],corte:foreignDates[89],unidad:'kWh/día',zona:'UTC',fuente_datos:'Londres exploratorio'};
  for(const [key,value] of Object.entries(foreignMeta)) element(({inicio:'inicioVentana',fin:'finVentana'})[key]||key).value=value;
  run=submit(event); const foreignRequest=pending.shift();
  assert.equal(foreignRequest.url,'/experimental/v3/90d-externo/priorizaciones');
  assert.deepEqual(Object.fromEntries(foreignRequest.form),{archivo:element('apiFile').files[0],k:'2',...foreignMeta});
  const foreignResult={...shortResult,fechas:foreignDates,contrato:'diario-90-externo-v3-exploratorio',inicio:foreignMeta.inicio,fin:foreignMeta.fin,corte:foreignMeta.corte,fuente_datos_declarada:foreignMeta.fuente_datos};
  foreignRequest.resolve(response(foreignResult)); await run;
  assert.equal(element('apiExport').disabled,false);
  assert.match(element('windowResult').textContent,/no utilizar para decidir inspecciones/i);
  assert.match(makeCSV(validate(foreignResult,2,true,true,true)),/Londres exploratorio/);
  console.log('OK: éxito, cupo reducido, cero válidos, 422, red, 500, timeout, respuesta tardía, exportación y calendario');
})().catch(e=>{console.error(e); process.exitCode=1});
