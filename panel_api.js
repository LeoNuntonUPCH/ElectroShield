/* Flujo de API independiente de la heurística y la simulación locales. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const state = { sequence: 0, controller: null, data: null };
  const timeoutMs = 10 * 60 * 1000;
  function status(message, kind = 'info') {
    $('apiStatus').className = 'status-banner status-' + kind;
    $('apiStatus').textContent = message;
  }
  function invalidate() {
    state.sequence++;
    $('transfer').hidden = true;
    if (state.controller) state.controller.abort();
    state.controller = null;
    state.data = null;
    $('apiSummary').classList.add('hidden');
    $('apiRows').replaceChildren();
    $('apiNotices').replaceChildren();
    $('apiExclusions').replaceChildren();
    $('monthly').replaceChildren();
    $('apiCurveTitle').textContent = '';
    $('apiCurveInfo').textContent = '';
    const canvas = $('apiCurve');
    canvas.getContext('2d').clearRect(0, 0, canvas.width, canvas.height);
    $('apiExport').disabled = true;
  }
  const windowContract = 'diario-1034-v1-experimental';
  const shortContract = 'sgcc-diario-90-v2-experimental';
  const reasons = {SIN_LECTURAS:'sin lecturas', ALCANCE_NO_VERIFICADO:'falta una lectura en un extremo de la ventana', COBERTURA_INSUFICIENTE:'lecturas insuficientes en al menos una mitad'};
  function validate(d, requested, experimental = false, short = false, external90 = false) {
    if (short) {
      if (d?.experimental !== true || d.validacion_externa !== false || (!external90 && (d.inicio !== '2015-10-03' || d.fin !== '2015-12-31' || d.corte !== d.fin)) || d.fechas?.length !== 90 || d.fechas[0] !== d.inicio || d.fechas.at(-1) !== d.fin) throw Error('La respuesta no coincide con el contrato de 90 días.');
      d = {...d, unidad:d.unidad_declarada, zona:d.zona_declarada, fuente_datos:d.fuente_datos_declarada};
    }
    if (experimental && (d?.contrato !== (external90 ? 'diario-90-externo-v3-exploratorio' : short ? shortContract : windowContract) || d.unidad !== 'kWh/día' || !d.fuente_datos || !d.zona || !d.corte)) throw Error('La respuesta experimental carece de los metadatos del contrato.');

    const integer = n => Number.isSafeInteger(n) && n >= 0;
    const validDate = s => typeof s === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(s) && Number.isFinite(Date.parse(s + 'T00:00:00Z')) && new Date(s + 'T00:00:00Z').toISOString().slice(0, 10) === s;
    if (!d || d.fuente !== 'api_modelo' || !/^sha256:[0-9a-f]{64}$/.test(d.modelo_version) || typeof d.modelo_origen !== 'string' || !d.modelo_origen || !integer(d.k_solicitado) || d.k_solicitado !== requested || !integer(d.k_aplicado) || !integer(d.recibidos) || !integer(d.validos) || !Array.isArray(d.fechas) || !d.fechas.length || !d.fechas.every((s,i) => validDate(s) && (!i || s > d.fechas[i-1])) || !Array.isArray(d.resultados) || !Array.isArray(d.excluidos) || !Array.isArray(d.avisos)) throw Error('Respuesta de API inválida.');
    if (d.recibidos !== d.validos + d.excluidos.length || d.k_aplicado !== Math.min(requested, d.validos) || d.resultados.length !== d.k_aplicado) throw Error('La respuesta contiene recuentos inconsistentes.');
    const ids = new Set();
    d.resultados.forEach((r,i) => {
      if (!r || typeof r.suministro_id !== 'string' || !r.suministro_id || ids.has(r.suministro_id) || r.posicion !== i+1 || !Number.isFinite(r.puntuacion) || !Array.isArray(r.curva) || r.curva.length !== d.fechas.length || !r.curva.every(v => v === null || (typeof v === 'number' && Number.isFinite(v)))) throw Error('La respuesta contiene resultados inválidos.');
      ids.add(r.suministro_id);
    });
    d.excluidos.forEach(e => { if (!e || typeof e.suministro_id !== 'string' || !e.suministro_id || ids.has(e.suministro_id) || !(experimental ? Object.hasOwn(reasons,e.codigo) : e.codigo === 'SIN_LECTURAS') || !Number.isSafeInteger(e.registro) || e.registro < 2) throw Error('La respuesta contiene exclusiones inválidas.'); ids.add(e.suministro_id); });
    const reduced = d.k_aplicado < requested;
    if (d.avisos.length !== (reduced ? 1 : 0) || (reduced && (d.avisos[0]?.codigo !== 'CUPO_REDUCIDO' || d.avisos[0]?.k_solicitado !== requested || d.avisos[0]?.k_aplicado !== d.k_aplicado))) throw Error('La respuesta contiene avisos inconsistentes.');
    return d;
  }
  function monthlyChart(d,r) {
    const box=document.getElementById('monthly');
    if (!box || typeof window==='undefined') return;
    box.replaceChildren();
    const groups=new Map();
    d.fechas.forEach((date,i)=>{
      const key=date.slice(0,7);
      if (!groups.has(key)) groups.set(key,[]);
      if (r.curva[i]!==null) groups.get(key).push(r.curva[i]);
    });
    const title=document.createElement('strong');
    title.textContent='Consumo diario promedio por mes';
    box.append(title);
    addText(box,'Una barra más larga indica mayor consumo diario promedio. Solo se incluyen días con lectura.');
    const label=document.createElement('label'), select=document.createElement('select');
    label.append('Año ',select); box.append(label);
    for(const year of new Set([...groups.keys()].map(key=>key.slice(0,4)))) select.add(new Option(year,year));
    const list=document.createElement('ol'); box.append(list);
    function paint(){
      list.replaceChildren();
      const months=[...groups].filter(([key])=>key.startsWith(select.value)).map(([key,values])=>[key,values.length?values.reduce((a,b)=>a+b,0)/values.length:null]);
      const scale=Math.max(1,...months.map(([,v])=>Math.abs(v||0)));
      for(const [key,value] of months){
        const row=document.createElement('li'), track=document.createElement('span'), bar=document.createElement('span');
        bar.className='bar'; bar.style.width=(100*Math.abs(value||0)/scale)+'%'; track.append(bar);
        const month=new Intl.DateTimeFormat('es',{month:'short',timeZone:'UTC'}).format(new Date(key+'-01T00:00:00Z'));
        row.append(month,track,value===null?'Sin datos':value.toLocaleString('es',{maximumFractionDigits:2})); list.append(row);
      }
    }
    select.onchange=paint; paint();
  }
  function draw(d, r) {
    if(typeof window!=='undefined') monthlyChart(d,r);
    $('apiCurveTitle').textContent = 'Consumo diario de ' + r.suministro_id;
    const canvas = $('apiCurve'), ctx = canvas.getContext('2d'), pad = 36;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const times = d.fechas.map(s => Date.parse(s + 'T00:00:00Z'));
    const values = r.curva.filter(v => v !== null);
    const missing = d.fechas.length - values.length;
    const period = `Del ${d.fechas[0]} al ${d.fechas.at(-1)} hay lecturas en ${values.length} de las ${d.fechas.length} fechas del lote.`;
    const range = values.length >= 2
      ? `Mínimo observado: ${Math.min(...values).toLocaleString('es')}. Máximo observado: ${Math.max(...values).toLocaleString('es')}.`
      : 'Hay información insuficiente para comparar días.';
    const unit = d.unidad ? 'Unidad declarada: '+d.unidad+'.' : 'La fuente no especifica la unidad en esta respuesta.';
    $('curveObservation').textContent = `${r.suministro_id}. ${period} ${missing ? missing+(missing===1?' fecha sin lectura. ':' fechas sin lectura. ') : ''}${range} ${unit}`;
    const min = Math.min(0, ...values), max = Math.max(1, ...values), span = max-min || 1;
    const x = i => pad + (times[i] - times[0]) / (times[times.length-1] - times[0] || 1) * (canvas.width-2*pad);
    const y = v => canvas.height-pad - ((v-min)/span)*(canvas.height-2*pad);
    ctx.strokeStyle='#334155'; ctx.beginPath(); ctx.moveTo(pad,pad); ctx.lineTo(pad,canvas.height-pad); ctx.lineTo(canvas.width-pad,canvas.height-pad); ctx.stroke();
    ctx.fillStyle='#384d43'; ctx.font='12px sans-serif'; ctx.fillText(d.fechas[0],pad,canvas.height-12); ctx.textAlign='right'; ctx.fillText(d.fechas[d.fechas.length-1],canvas.width-pad,canvas.height-12); ctx.textAlign='left';
    ctx.strokeStyle='#246b54'; ctx.fillStyle='#246b54'; ctx.lineWidth=2; ctx.beginPath();
    let previous = -1;
    r.curva.forEach((v,i) => {
      if (v === null) { previous=-1; return; }
      if (previous < 0 || times[i] - times[previous] !== 86400000) ctx.moveTo(x(i),y(v)); else ctx.lineTo(x(i),y(v));
      previous=i;
    });
    ctx.stroke();
    r.curva.forEach((v,i) => { if (v !== null) { ctx.beginPath(); ctx.arc(x(i),y(v),2.5,0,2*Math.PI); ctx.fill(); } });
    $('apiCurveInfo').textContent = 'Fechas ' + d.fechas[0] + ' a ' + d.fechas[d.fechas.length-1] + '. Lee de izquierda a derecha para seguir los días. Cada punto es una lectura: cuanto más alto, mayor fue el consumo. Los huecos indican días sin dato.';
  }
  function addText(container, text) { const p=document.createElement('p'); p.textContent=text; container.append(p); }
  function render(d) {
    $('apiRequested').textContent=d.k_solicitado; $('apiApplied').textContent=d.k_aplicado;
    $('apiValid').textContent=d.validos; $('apiReceived').textContent=d.recibidos;
    $('apiOrigin').textContent=d.modelo_origen; $('apiVersion').textContent=d.modelo_version;
    d.avisos.forEach(a => addText($('apiNotices'), `Aviso ${a.codigo}: cupo reducido de ${a.k_solicitado} a ${a.k_aplicado}.`));
    const info=$('windowResult');
    $('reviewWork').hidden = !d.resultados.length;
    info.hidden=false;
    info.textContent=d.contrato ? `${d.contrato==='diario-90-externo-v3-exploratorio'?'Prueba técnica exploratoria: no utilizar para decidir inspecciones.':d.contrato===shortContract?'Demo técnica SGCC de 90 días · La prueba con datos de entrenamiento no mide rendimiento independiente.':'Ruta experimental · Modelo SGCC.'} Fuente del lote declarada por quien lo carga: ${d.fuente_datos}. Contrato: ${d.contrato}. Ventana: ${d.fechas[0]} a ${d.fechas.at(-1)}. Corte: ${d.corte}. Zona: ${d.zona}. Unidad: ${d.unidad}. El rendimiento en otras poblaciones está pendiente de evaluación.` : 'Ruta histórica · Calendario y modelo SGCC. La API no identifica la fuente del archivo cargado.';
    d.excluidos.forEach(e => addText($('apiExclusions'), `Excluido ${e.suministro_id}, registro ${e.registro}: ${reasons[e.codigo]}.${e.dias_validos_por_mitad ? " Días con lectura por mitad: "+e.dias_validos_por_mitad.join(" y ")+".":""}`));
    d.resultados.forEach(r => {
      const tr=document.createElement('tr');
      [r.posicion,r.suministro_id,r.puntuacion.toFixed(3)].forEach(v => { const td=document.createElement('td'); td.textContent=String(v); td.style.overflowWrap='anywhere'; tr.append(td); });
      const td=document.createElement('td'), button=document.createElement('button'); button.type='button'; button.className='btn btn-outline'; button.textContent='Ver consumo'; button.setAttribute?.('aria-pressed',String(r.posicion===1)); button.addEventListener('click',()=>{ for(const item of $('apiRows').querySelectorAll('button')) item.setAttribute('aria-pressed',String(item===button)); draw(d,r); }); td.append(button); tr.append(td); $('apiRows').append(tr);
    });
    $('apiSummary').classList.remove('hidden');
    $('apiExport').disabled=!d.resultados.length;
    if (d.resultados.length) draw(d,d.resultados[0]);
    else { $('apiCurve').style.display='none'; $('apiCurveInfo').textContent='Ningún suministro elegible.'; }
    if (d.resultados.length) $('apiCurve').style.display='block';
  }
  const quote = value => '"' + String(value).replace(/"/g,'""') + '"';
  function makeCSV(d) {
    const keys=d.contrato ? ['contrato','fuente_datos','zona','unidad','corte'] : [];
    return ['CONS_NO','posicion','puntuacion','modelo_version','modelo_origen',...keys].join(',')+'\r\n' + d.resultados.map(r => [quote(r.suministro_id),r.posicion,String(r.puntuacion),quote(d.modelo_version),quote(d.modelo_origen),...keys.map(key=>quote(d[key]))].join(',')).join('\r\n') + '\r\n';
  }
  function validationMessage(errors, httpStatus, experimental) {
    if (!Array.isArray(errors) || !errors.length) return `La API rechazó la solicitud (HTTP ${httpStatus}).`;
    const missing = errors.filter(e => e.codigo === 'FECHA_AUSENTE');
    const extra = errors.filter(e => e.codigo === 'FECHA_EXTRA');
    const other = errors.filter(e => e.codigo !== 'FECHA_AUSENTE' && e.codigo !== 'FECHA_EXTRA');
    const parts = [];
    if (missing.length || extra.length) {
      parts.push(experimental ? 'Las fechas del CSV no coinciden con la ventana declarada.' : 'Las fechas del CSV no coinciden con el calendario del modelo SGCC.');
      for (const [label, group] of [['Fechas que faltan', missing], ['Fechas adicionales', extra]]) {
        if (group.length) {
          const examples = group.slice(0, 3).map(e => e.columna).join(', ');
          parts.push(`${label}: ${group.length} (p. ej., ${examples}).`);
        }
      }
      parts.push(experimental ? 'Comprueba el primer y el último día y las columnas del CSV.' : 'Consulta el calendario en «¿Qué datos usamos y cómo preparo mi archivo?» y selecciona un CSV con lecturas de ese periodo.');
    }
    if (other.length) {
      parts.push('Revisa el archivo y el cupo.');
      for (const e of other.slice(0, 3)) {
        parts.push([e.mensaje, e.registro != null ? 'registro '+e.registro : '', e.columna != null ? 'columna '+e.columna : '', e.codigo].filter(Boolean).join(' · '));
      }
      if (other.length > 3) parts.push(`Hay ${other.length - 3} errores más.`);
    }
    return parts.join(' ');
  }
  async function submit(event) {
    event.preventDefault(); invalidate();
    const sequence=state.sequence, file=$('apiFile').files[0], raw=$('apiK').value;
    if (!file) { status('Selecciona un archivo CSV.','error'); return; }
    if (!/^[0-9]+$/.test(raw) || !Number.isSafeInteger(Number(raw)) || Number(raw)<1) { status('El cupo K debe ser un entero positivo.','error'); return; }
    const external90 = $('routeMode').value === 'external90';
    const short = external90 || $('routeMode').value === 'short90';
    const experimental = short || $('routeMode').value === 'experimental';
    const metadata = {};
    if (experimental) {
      for (const [key,id] of Object.entries({inicio:'inicioVentana',fin:'finVentana',corte:'corte',unidad:'unidad',zona:'zona',fuente_datos:'fuente_datos'})) {
        metadata[key]=$(id).value.trim();
        if (!metadata[key]) { status('Completa las fechas, la zona y la fuente del lote experimental.','error'); $(id).focus(); return; }
      }
    }
    const xhr = new XMLHttpRequest();
    state.controller = xhr;
    const meter = $('uploadMeter');
    meter.removeAttribute('value');
    $('transfer').hidden = false;
    status('Enviando el archivo…');
    const form=new FormData(); form.append('archivo',file); form.append('k',raw);
    for (const [key,value] of Object.entries(metadata)) form.append(key,value);
    let sent = false;
    try {
      await new Promise((resolve,reject) => {
        xhr.upload.onprogress = event => {
          if (sent || sequence !== state.sequence) return;
          if (event.lengthComputable && event.total > 0) {
            meter.value = Math.floor(100 * event.loaded / event.total);
            status('Enviando el archivo… ' + meter.value + ' %');
          }
        };
        xhr.upload.onload = () => {
          if (sequence !== state.sequence) return;
          sent = true;
          meter.removeAttribute('value');
          status('Archivo enviado. Analizando los datos…');
        };
        xhr.onload = resolve;
        xhr.onerror = () => reject(new Error('API inaccesible. Comprueba la conexión y vuelve a intentarlo.'));
        xhr.onabort = () => reject(new Error('Solicitud cancelada.'));
        xhr.ontimeout = () => reject(new Error(sent
          ? 'Se alcanzó el límite de 10 minutos sin recibir el informe. El servidor podría seguir analizando el lote.'
          : 'Se alcanzó el límite de 10 minutos durante el envío. Comprueba la conexión o prueba con un lote más pequeño.'));
        xhr.open('POST',external90 ? '/experimental/v3/90d-externo/priorizaciones' : short ? '/experimental/v2/90d/priorizaciones' : experimental ? '/experimental/v1/priorizaciones' : '/priorizaciones');
        xhr.timeout = timeoutMs;
        xhr.send(form);
      });
      if (sequence !== state.sequence) return;
      if (xhr.status >= 500) throw Error('Error del servidor. Vuelve a intentarlo.');
      if (xhr.status === 413) throw Error('El servidor rechazó el archivo por su tamaño. Prueba con un lote más pequeño.');
      let payload;
      try { payload = JSON.parse(xhr.responseText); } catch { throw Error('La API devolvió una respuesta inválida.'); }
      if (xhr.status < 200 || xhr.status >= 300) {
        if (experimental && Array.isArray(payload?.detail)) {
          const fields=payload.detail.map(issue=>issue.loc?.at(-1)).filter(Boolean);
          if (fields.length) throw Error('Comprueba estos campos del formulario: '+fields.join(', ')+'.');
        }
        throw Error(validationMessage(payload?.errores, xhr.status, experimental));
      }
      state.data=validate(payload,Number(raw),experimental,short,external90); render(state.data);
      if(typeof window!=='undefined'){
        const first=state.data.resultados[0];
        $('reportIntro').textContent=file.name+' · '+(state.data.validos===1 ? first.suministro_id+' aparece primero porque es el único suministro válido. No hay otros con los que compararlo.' : first ? 'Empieza por el suministro '+first.suministro_id+'.' : 'Ningún suministro cumple los requisitos. Consulta los motivos de exclusión y revisa las lecturas antes de enviar otro archivo.');
        window.history.pushState(null,'','/graficas');
        window.dispatchEvent(new Event('popstate'));
        window.scrollTo(0,0); $('reportTitle').focus();
      }
      status(state.data.resultados.length ? 'Respuesta recibida · Modelo por API.' : 'Ningún suministro elegible.','info');
    } catch (error) {
      if (sequence !== state.sequence) return;
      invalidate();
      status(error.message || 'Error al procesar el lote.','error');
    } finally {
      if (sequence === state.sequence) {
        $('transfer').hidden = true;
        state.controller = null;
      }
    }
  }
  function init() {
    $('routeMode').addEventListener('change',()=>{
      invalidate();
      const external90=$('routeMode').value==='external90';
      const short=external90 || $('routeMode').value==='short90';
      const experimental=short || $('routeMode').value==='experimental';
      $('longHelp').hidden=short;
      $('shortHelp').hidden=!short;
      for (const [id,fixed] of Object.entries({inicioVentana:'2015-10-03',finVentana:'2015-12-31',corte:'2015-12-31'})) {
        const input=$(id);
        if (short && !external90) { input.dataset.previous=input.value; input.value=fixed; }
        else if (input.readOnly) input.value=input.dataset.previous || '';
        input.readOnly=short && !external90;
      }
      $('windowFields').hidden=!experimental;
      $('windowFields').disabled=!experimental;
      document.querySelector('.csv-help').hidden=experimental;
      document.querySelector('.mesa-guide').hidden=experimental;
      status(experimental ? 'Declara la ventana y la procedencia del archivo antes de enviarlo.' : 'Selecciona un archivo del calendario SGCC y un cupo.');
    });
    $('windowFields').addEventListener('input',()=>{invalidate(); status('Metadatos actualizados. Envía el lote con los datos actuales.');});
    $('cancelUpload').addEventListener('click',()=>{
      if (!state.controller) return;
      invalidate();
      status('Solicitud cancelada. Puedes seleccionar otro archivo o volver a enviarlo.');
    });
    $('apiForm').addEventListener('submit',submit);
    ['apiFile','apiK'].forEach(id => $(id).addEventListener('change',()=>{ invalidate(); status('Pulsa «Ver qué suministros revisar primero» para usar el archivo y el número de visitas actuales.'); }));
    $('apiK').addEventListener('input',()=>{ invalidate(); status('El cupo cambió. Envía el lote de nuevo.'); });
    $('apiExport').addEventListener('click',()=>{
      if (!state.data || !state.data.resultados.length) return;
      const url=URL.createObjectURL(new Blob([makeCSV(state.data)],{type:'text/csv;charset=utf-8'}));
      const a=document.createElement('a'); a.href=url; a.download='priorizacion_api.csv'; a.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
    });
  }
  if (typeof module !== 'undefined' && module.exports) module.exports={ validate, makeCSV, draw };
  if (typeof document !== 'undefined') { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',init); else init(); }
})();
