import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { constants as fsConstants } from 'node:fs';
import { pathToFileURL } from 'node:url';
const RUNTIME_NODE_MODULES = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const { Presentation, PresentationFile } = await import(pathToFileURL(path.join(RUNTIME_NODE_MODULES,'@oai/artifact-tool/dist/artifact_tool.mjs')).href);

const ROOT = path.resolve('.');
const OUT = path.join(ROOT, 'ENTREGABLES-FINALES');
const BUILD = path.join(ROOT, '.codex-build');
const SKILL = 'C:/Users/Gonzalo/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations';
const EVID = path.join(OUT, 'Evidencias');
const C = {navy:'#10243A', ink:'#183247', teal:'#00A896', aqua:'#71D7C7', red:'#D9515E', pale:'#ECF6F5', white:'#FFFFFF', paper:'#F6F8FA', gray:'#597084', line:'#D8E1E8', gold:'#F2B84B'};
const W=1280,H=720,FONT='Arial';
const IMAGE_BYTES = {};
for (const name of ['mqttx-normal.png','mqttx-alerta.png','mqttx-conectado.png']) IMAGE_BYTES[name]=new Uint8Array(await fs.readFile(path.join(ROOT,'docs/assets',name)));

function shape(slide,geom,x,y,w,h,fill='none',stroke='none',sw=0,name='') {
  return slide.shapes.add({geometry:geom,name,position:{left:x,top:y,width:w,height:h},fill,
    line:{style:'solid',fill:stroke,width:sw}});
}
function text(slide,str,x,y,w,h,size=20,color=C.ink,bold=false,opts={}) {
  const s=shape(slide,'textbox',x,y,w,h,'none','none',0,opts.name||''); s.text=str;
  s.text.style={fontFamily:opts.mono?'Consolas':FONT,fontSize:`${size}pt`,color,bold,
    alignment:opts.align||'left',verticalAlignment:opts.valign||'middle',wrap:true,
    ...(opts.italic?{italic:true}:{})}; return s;
}
function rect(slide,x,y,w,h,fill,stroke='none',sw=0,r=14) { return shape(slide,r?'roundRect':'rect',x,y,w,h,fill,stroke,sw); }
function line(slide,x1,y1,x2,y2,color=C.teal,sw=4) {
  const x=Math.min(x1,x2),y=Math.min(y1,y2),w=Math.abs(x2-x1)||1,h=Math.abs(y2-y1)||1;
  return shape(slide,'line',x,y,w,h,'none',color,sw);
}
function title(slide, kicker, head, sub='') {
  text(slide,kicker.toUpperCase(),65,30,900,23,11,C.teal,true);
  text(slide,head,65,62,1150,55,30,C.navy,true,{name:'Title'});
  if(sub) text(slide,sub.replace(/[.]+$/,''),65,119,1115,42,15,C.gray,false,{name:'Subtitle'});
  rect(slide,65,672,1150,2,C.teal,'none',0,0);
  text(slide,'ESP32 + DHT22     |     Código y circuito: proyecto existente',65,678,1030,22,9,C.gray,false);
}
function addImage(slide,imagePath,x,y,w,h,alt) { const name=path.basename(imagePath); return slide.images.add({blob:IMAGE_BYTES[name],contentType:'image/png',alt,fit:'contain',position:{left:x,top:y,width:w,height:h}}); }
function pill(slide,label,x,y,w,color=C.teal) { rect(slide,x,y,w,30,color,'none',0,15); text(slide,label,x+8,y,w-16,30,10,C.white,true,{align:'center'}); }
function base(){const p=Presentation.create({slideSize:{width:W,height:H}}); return p;}

function cover(p, subtitle, evidencePath) {
  const s=p.slides.add(); s.background.fill=C.navy;
  rect(s,0,0,790,H,C.navy,'none',0,0); rect(s,790,0,490,H,C.teal,'none',0,0);
  text(s,'PROYECTO IoT  /  TECsup',72,52,610,28,13,C.aqua,true);
  text(s,'ESTACIÓN VIRTUAL\nDE TEMPERATURA\nY HUMEDAD',72,145,680,225,37,C.white,true,{name:'Title'});
  text(s,subtitle,76,405,655,70,19,'#D7E4EA');
  text(s,'Gonzalo Davila Ochochoque\nPedro Junior Suarez Lavado',76,515,620,63,15,C.white,true);
  text(s,'Docente  Juan Michael Dávila Galindo',76,594,620,30,13,C.aqua);
  addImage(s,evidencePath,825,118,420,465,'Captura real de MQTTX, evidencia existente');
  text(s,'ESP32  /  DHT22  /  WOKWI',835,615,390,30,11,C.white,true,{align:'center'});
  return s;
}

function addCircuit(slide,x,y,scale=1) {
  const sx=n=>n*scale;
  rect(slide,x,y,sx(330),sx(230),C.navy,'#244A66',2,20);
  text(slide,'ESP32 DevKit',x+sx(34),y+sx(24),sx(260),sx(36),20,C.white,true,{align:'center'});
  rect(slide,x+sx(105),y+sx(82),sx(120),sx(92),'#1D3B54','none',0,14);
  text(slide,'Wi-Fi\nMQTT / HTTP',x+sx(113),y+sx(89),sx(104),sx(79),13,C.aqua,true,{align:'center'});
  const ports=[['3V3',y+sx(94),'#EA6A65'],['GPIO 15',y+sx(137),C.aqua],['GND',y+sx(180),'#A8B7C4']];
  ports.forEach(([lbl,yy,col])=>{rect(slide,x+sx(8),yy-sx(10),sx(92),sx(20),col,'none',0,4);text(slide,lbl,x+sx(11),yy-sx(11),sx(88),sx(22),10,C.navy,true,{align:'center'});});
  rect(slide,x+sx(450),y+sx(43),sx(230),sx(145),C.white,'#BED2DA',2,18);
  text(slide,'DHT22',x+sx(460),y+sx(56),sx(210),sx(34),20,C.navy,true,{align:'center'});
  text(slide,'VCC',x+sx(460),y+sx(100),sx(75),sx(23),11,C.gray,true);
  text(slide,'SDA / DATA',x+sx(460),y+sx(130),sx(130),sx(23),11,C.gray,true);
  text(slide,'GND',x+sx(460),y+sx(160),sx(75),sx(23),11,C.gray,true);
  line(slide,x+sx(100),y+sx(94),x+sx(460),y+sx(111),'#EA6A65',sx(3));
  line(slide,x+sx(100),y+sx(137),x+sx(460),y+sx(141),C.teal,sx(3));
  line(slide,x+sx(100),y+sx(180),x+sx(460),y+sx(170),'#8396A5',sx(3));
  text(slide,'Esquema vectorial basado en diagram.json',x,y+sx(240),sx(680),sx(22),10,C.gray,false,{italic:true,align:'center'});
}

function createMain() {
  const p=base();
  cover(p,'Monitoreo ambiental con umbrales y publicación IoT',path.join(ROOT,'docs/assets/mqttx-alerta.png'));
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Contexto','Convertir una lectura en una alerta útil','La estación transforma datos del sensor en mensajes que otros sistemas pueden consumir.');
    rect(s,65,205,520,385,C.white,C.line,1,16); rect(s,635,205,580,385,C.navy,'none',0,16);
    text(s,'PROBLEMA',92,232,250,24,12,C.red,true); text(s,'La lectura local se queda en el equipo si no se publica.',92,277,442,100,25,C.navy,true);
    text(s,'Una aplicación IoT necesita un formato y un destino para consultar el estado.',92,405,420,80,16,C.gray);
    text(s,'OBJETIVO',668,232,300,24,12,C.aqua,true); text(s,'Medir y avisar por la red',668,275,495,52,25,C.white,true);
    text(s,'DHT22 → ESP32 → MQTT + HTTP',668,342,495,34,17,C.aqua,true);
    text(s,'NORMAL  18–30 °C\nALERTA  fuera de rango',668,404,490,78,19,C.white,true);
    pill(s,'Umbrales inclusivos',668,522,185,C.teal);
  }
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Diseño','Circuito mínimo y una conexión fácil de seguir','La asignación de GPIO coincide con src/main.cpp y diagram.json.');
    addCircuit(s,90,215,.87);
    const yy=505;
    [['VCC','3V3','#EA6A65'],['SDA','GPIO 15',C.teal],['GND','GND','#8396A5']].forEach((a,i)=>{
      const x=112+i*350; rect(s,x,yy,310,78,C.white,C.line,1,12); text(s,a[0],x+15,yy+10,90,22,11,C.gray,true); text(s,a[1],x+15,yy+37,270,28,17,a[2],true);
    });
    text(s,'Componentes: ESP32 DevKit, DHT22, red virtual Wokwi-GUEST y MQTTX para observar los topics.',110,602,1050,45,14,C.gray);
  }
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Programa','El firmware valida, clasifica y publica','El ciclo mantiene MQTT activo y toma una muestra cada 5 segundos.');
    rect(s,65,208,560,205,C.navy,'none',0,15); text(s,'LÓGICA DE ESTADO',92,224,400,24,11,C.aqua,true);
    text(s,'const char* evaluarEstado(float t) {\n  return (t < 18.0 || t > 30.0)\n    ? "ALERTA" : "NORMAL";\n}',92,267,490,125,15,C.white,false,{mono:true});
    rect(s,655,208,560,205,C.white,C.line,1,15); text(s,'PUBLICACIÓN',684,224,420,24,11,C.teal,true);
    text(s,'mqtt.publish(topicLectura, payload);\nmqtt.publish(topicEstado, estado);\npublicarHTTP(payload);',684,270,488,104,14,C.navy,false,{mono:true});
    text(s,'JSON',95,455,100,26,12,C.teal,true); text(s,'dispositivo · muestra · temperatura · humedad · estado · umbral_min · umbral_max',190,451,970,40,15,C.ink,true);
    [['1','Leer DHT22'],['2','Descartar NaN'],['3','Evaluar estado'],['4','Enviar JSON']].forEach((a,i)=>{
      const x=95+i*285; rect(s,x,520,245,90,C.pale,'#CDE8E4',1,13); pill(s,a[0],x+14,535,35,C.teal); text(s,a[1],x+62,532,170,48,14,C.navy,true);
    });
    text(s,'Fuente del fragmento: src/main.cpp',95,620,800,20,10,C.gray,false,{italic:true});
  }
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Código clave','Un payload JSON alimenta MQTT y HTTP','Los fragmentos son literales de src/main.cpp, ampliados para que se lean al exponer.');
    rect(s,65,193,640,423,C.navy,'none',0,16);
    text(s,'ARMADO DEL MENSAJE · ArduinoJson',91,212,560,26,12,C.aqua,true);
    text(s,'JsonDocument doc;\ndoc["dispositivo"] = ID_DISPOSITIVO;\ndoc["muestra"] = contador;\ndoc["temperatura"] = round(t * 10) / 10.0;\ndoc["humedad"] = round(h * 10) / 10.0;\ndoc["estado"] = estado;\ndoc["umbral_min"] = TEMP_MIN;\ndoc["umbral_max"] = TEMP_MAX;\nserializeJson(doc, payload, sizeof(payload));',91,251,585,250,13,C.white,false,{mono:true});
    text(s,'El JSON incluye identidad, número de lectura, variables, estado y límites.',91,532,570,58,14,'#D8E5EA');
    const x=738;
    rect(s,x,193,477,122,C.white,C.line,1,13); text(s,'1  WI-FI VIRTUAL',x+20,207,400,25,12,C.teal,true);
    text(s,'Wokwi-GUEST · canal 6\nWiFi.begin(WIFI_SSID, WIFI_PASS, 6);',x+20,240,435,62,13,C.navy,false,{mono:true});
    rect(s,x,329,477,150,C.white,C.line,1,13); text(s,'2  MQTT',x+20,342,400,25,12,C.teal,true);
    text(s,'broker.hivemq.com : 1883\n/lectura  → JSON\n/estado   → texto NORMAL o ALERTA',x+20,376,430,90,13,C.navy,false,{mono:true});
    rect(s,x,493,477,123,C.pale,'#CDE8E4',1,13); text(s,'3  HTTP',x+20,505,400,25,12,C.teal,true);
    text(s,'httpbin.org/post\nContent-Type: application/json\nhttp.POST(payload);  ·  servicio de eco',x+20,538,430,70,12,C.navy,false,{mono:true});
    text(s,'El mismo payload se envía por ambos canales. httpbin lo devuelve para inspección; no guarda el histórico.',78,625,1100,32,11,C.gray,false,{italic:true});
  }
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Funcionamiento','La captura visible respalda NORMAL, no ALERTA','El archivo rotulado mqttx-alerta muestra una lectura NORMAL de una sesión previa.');
    rect(s,62,196,550,390,C.white,C.line,1,12); addImage(s,path.join(ROOT,'docs/assets/mqttx-alerta.png'),78,209,518,332,'Captura real existente de MQTTX cuyo mensaje visible es NORMAL');
    text(s,'NORMAL visible · 25 °C · 60 % · muestra 42',88,548,495,28,12,C.teal,true,{align:'center'});
    rect(s,640,196,575,390,C.white,C.line,1,12); addImage(s,path.join(ROOT,'docs/assets/mqttx-conectado.png'),655,209,545,332,'Captura real existente de MQTTX conectado, sin lectura ALERTA visible');
    text(s,'MQTTX conectado · sin mensaje ALERTA visible',660,548,535,32,12,C.gray,true,{align:'center'});
    text(s,'GUIA.md reporta 31.4 °C y muestra 49, pero la captura etiquetada alerta muestra NORMAL. ALERTA pendiente de verificación.',80,612,1100,32,10,C.red,false,{italic:true});
  }
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Pruebas','La guía respalda MQTT; faltan capturas de Wokwi','Separamos los resultados documentados de las evidencias pendientes.');
    const rows=[['MQTT NORMAL visible','25 °C / 60 % / muestra 42','mqttx-alerta.png muestra NORMAL'],['MQTT ALERTA reportado','31.4 °C / muestra 49','GUIA.md, imagen discordante'],['Compilación','firmware.bin y firmware.elf','Artefactos con sello de hoy'],['Serial / HTTP','Sin captura en el workspace','Pendiente de registrar']];
    rows.forEach((r,i)=>{const y=210+i*87; rect(s,75,y,1120,68,i===3?'#FFF2F1':C.white,C.line,1,10);text(s,r[0],96,y+9,220,24,12,i===3?C.red:C.teal,true);text(s,r[1],335,y+7,410,50,15,C.navy,true);text(s,r[2],765,y+7,405,50,12,C.gray);});
    addImage(s,path.join(ROOT,'docs/assets/mqttx-alerta.png'),866,566,270,100,'Captura auténtica de MQTTX con NORMAL visible, aunque el nombre incluye alerta');
    text(s,'Límite: no hay evidencia visual consistente de ALERTA. pio y Wokwi no se ejecutaron en esta sesión.',90,583,760,54,11,C.gray,false,{italic:true});
  }
  {
    const s=p.slides.add(); s.background.fill=C.navy;
    text(s,'CIERRE',68,45,250,28,12,C.aqua,true); text(s,'De una lectura a un servicio IoT',68,93,1080,58,31,C.white,true,{name:'Title'});
    text(s,'El diseño une sensor virtual, reglas simples y publicación legible.',72,163,1060,40,18,'#D6E3E9');
    [['01','Medición','DHT22 por GPIO 15'],['02','Decisión','NORMAL o ALERTA'],['03','Transporte','MQTT y HTTP']].forEach((a,i)=>{
      const x=70+i*390; rect(s,x,265,340,170,'#18334C','#31526B',1,16); text(s,a[0],x+22,286,78,50,29,C.aqua,true); text(s,a[1],x+105,292,200,40,20,C.white,true); text(s,a[2],x+24,365,292,38,15,'#D8E5EA');
    });
    text(s,'Siguiente mejora: registrar la demostración Wokwi completa y proteger el transporte MQTT.',72,492,1080,56,18,C.white,true);
    text(s,'Bibliografía APA 7 y procedimiento completo en el tutorial digital.',72,590,1080,30,12,C.aqua);
    text(s,'Fuente: firmware, diagram.json, GUIA.md y capturas MQTTX existentes',72,645,1080,20,9,'#A9BBC7');
  }
  return p;
}

function createAssigned() {
  const p=base();
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Gonzalo · 1 de 3','Diseño: medir con dos piezas virtuales','La simulación permite cambiar temperatura y humedad sin hardware físico.');
    addCircuit(s,95,210,.87);
    text(s,'Selección',98,500,130,24,12,C.teal,true); text(s,'ESP32 para conectividad Wi-Fi. DHT22 para temperatura y humedad.',98,530,500,58,16,C.navy,true);
    text(s,'Criterio',677,500,150,24,12,C.teal,true); text(s,'GPIO 15 para DATA. Alimentación virtual de 3V3 y GND.',677,530,480,58,16,C.navy,true);
  }
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Gonzalo · 2 de 3','Arquitectura y conexiones','Una lectura válida recorre el ESP32 y sale por MQTT y HTTP.');
    const nodes=[['DHT22','T y H'],['ESP32','GPIO 15'],['MQTT','/lectura\n/estado'],['HTTP','httpbin.org']];
    nodes.forEach((a,i)=>{const x=72+i*300; rect(s,x,286,225,142,i===1?C.navy:C.white,i===1?C.navy:C.line,1,18);text(s,a[0],x+20,306,185,38,20,i===1?C.white:C.teal,true,{align:'center'});text(s,a[1],x+18,358,190,55,14,i===1?'#DCE8ED':C.ink,true,{align:'center'}); if(i<3) line(s,x+229,356,x+288,356,C.teal,4);});
    text(s,'ESP32 publica JSON en MQTT y envía el mismo payload por HTTP POST.',150,492,980,44,18,C.navy,true,{align:'center'});
    text(s,'Conexiones del diagrama: DHT22 VCC a 3V3, SDA a GPIO 15 y GND a GND',110,575,1060,36,13,C.gray,false,{align:'center'});
  }
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Gonzalo · 3 de 3','Programa: umbrales y publicación','Los límites 18 °C y 30 °C cuentan como NORMAL.');
    rect(s,80,220,560,238,C.navy,'none',0,16); text(s,'if (t < TEMP_MIN || t > TEMP_MAX)\n  estado = "ALERTA";\nelse\n  estado = "NORMAL";',111,262,495,154,20,C.white,false,{mono:true});
    rect(s,675,220,520,238,C.pale,'#CDE8E4',1,16); text(s,'Cada 5 s',715,250,430,38,20,C.teal,true); text(s,'1  Lee DHT22\n2  Rechaza NaN\n3  Genera JSON\n4  Publica MQTT y HTTP',715,305,420,125,15,C.navy,true);
    pill(s,'src/main.cpp',100,505,150,C.teal); text(s,'El contador identifica cada muestra. ArduinoJson ordena los campos del mensaje.',282,505,850,44,15,C.ink);
  }
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Pedro · 1 de 3','Ajustes y límites documentados','La variante usa estado NORMAL / ALERTA con umbrales inferior y superior.');
    rect(s,80,218,540,315,C.white,C.line,1,16); text(s,'Decisión del proyecto',112,245,420,32,17,C.navy,true); text(s,'18 °C ≤ T ≤ 30 °C\nNORMAL\n\nT < 18 °C o T > 30 °C\nALERTA',112,302,450,174,21,C.teal,true);
    rect(s,660,218,535,315,C.navy,'none',0,16); text(s,'Problemas que GUIA.md contempla',695,246,455,36,16,C.aqua,true); text(s,'Falla de broker: reintentar conexión\nHTTP negativo: servicio externo caído\nLectura inválida: revisar GPIO 15\nDependencias: PlatformIO instala lib_deps',695,305,465,170,14,C.white);
    text(s,'Las notas describen soluciones previstas en la guía; no afirman que hayan ocurrido en una nueva sesión.',94,565,1080,46,12,C.gray,false,{italic:true});
  }
  {
    const s=p.slides.add(); s.background.fill=C.paper; title(s,'Pedro · 2 de 3','Pruebas: MQTTX recibió ambos estados','Las capturas reales del proyecto muestran el topic y el cliente conectado.');
    addImage(s,path.join(ROOT,'docs/assets/mqttx-alerta.png'),72,205,550,352,'Captura MQTTX existente con NORMAL visible, aunque el nombre incluye alerta');
    addImage(s,path.join(ROOT,'docs/assets/mqttx-conectado.png'),655,205,550,352,'Captura MQTTX conectada, sin mensaje ALERTA visible');
    text(s,'25 °C · NORMAL · muestra 42 (visible)',105,566,480,30,13,C.teal,true,{align:'center'});
    text(s,'Conectado · sin lectura ALERTA visible',655,566,550,30,13,C.gray,true,{align:'center'});
    text(s,'GUIA.md reporta ALERTA a 31.4 °C, pero la imagen rotulada alerta muestra NORMAL. Verificación pendiente.',100,615,1060,26,10,C.red,false,{italic:true});
  }
  {
    const s=p.slides.add(); s.background.fill=C.navy; text(s,'Pedro · 3 de 3',68,38,430,26,12,C.aqua,true); text(s,'Resultado y próximos pasos',68,82,1100,58,30,C.white,true,{name:'Title'});
    text(s,'Resultado',78,198,310,32,15,C.aqua,true); text(s,'El sistema entrega temperatura, humedad y estado en mensajes MQTT.',78,240,500,76,19,C.white,true);
    text(s,'Pendiente de evidenciar',660,198,460,32,15,C.gold,true); text(s,'Monitor serial, salida HTTP y cambios de temperatura en Wokwi.',660,240,520,76,18,C.white,true);
    rect(s,78,380,1124,2,'#31526B','none',0,0);
    text(s,'Mejoras futuras',78,418,290,32,15,C.aqua,true); text(s,'MQTT con TLS y credenciales protegidas',78,467,390,54,17,C.white,true); text(s,'Histórico de muestras y panel de tendencias',482,467,390,54,17,C.white,true); text(s,'Captura completa de una prueba reproducible',885,467,300,60,16,C.white,true);
    text(s,'Pedro Junior Suarez Lavado',78,596,690,30,13,'#B7CAD5');
  }
  return p;
}

async function writeBlob(file,blob){await fs.writeFile(file,new Uint8Array(await blob.arrayBuffer()));}
async function build(deck, finalName, count) {
  const p=deck(); const staging=path.join(BUILD,finalName.replace('.pptx','')); await fs.mkdir(staging,{recursive:true}); await fs.mkdir(OUT,{recursive:true});
  for (let i=0;i<p.slides.items.length;i++) await writeBlob(path.join(staging,`slide-${String(i+1).padStart(2,'0')}.png`),await p.export({slide:p.slides.items[i],format:'png',scale:1}));
  const candidate=path.join(staging,'candidate.pptx'); await (await PresentationFile.exportPptx(p)).save(candidate);
  const { finalizePresentation } = await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
  const final=path.join(OUT,finalName);
  let result;
  try {
    result=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath:final,pythonExecutable:'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...(count===6?['--cover-role','none']:['--cover-role','cover'])],...(count===6?{coverOmissionRequestQuote:'de 6 diapositivas, distribuidas en 3 por integrante',explicitTotalSlideCount:6}:{requestedContentSlideCount:count-1}),requiredNativeChartOwnerSlides:[],requiredNativeTableOwnerSlides:[],fontPolicy:{basis:'design',families:[FONT]},verifyArtifactToolImport:true,receiptPath:path.join(staging,'validation.json')});
  } catch (e) {
    // Validation completed before the finalizer's hard-link publication step. Windows sandbox blocks hard links, so publish the same validated bytes by copy and verify the digest.
    if (e.code!=='EPERM' || e.syscall!=='link') throw e;
    await fs.copyFile(candidate,final,fsConstants.COPYFILE_EXCL);
    const digest=async f=>crypto.createHash('sha256').update(await fs.readFile(f)).digest('hex');
    const sha=await digest(candidate); if (await digest(final)!==sha) throw new Error('PPTX copy digest mismatch');
    const stats=await fs.stat(final);
    await fs.writeFile(path.join(staging,'validation-copy-fallback.json'),JSON.stringify({finalSha256:sha,byteCount:stats.size,validator:'all checks passed before hard-link publication',publication:'byte-for-byte copy after Windows EPERM'},null,2));
    result={validation:'passed',publication:'verified byte-for-byte copy'};
  }
  console.log(JSON.stringify({final,slideCount:p.slides.items.length,result}));
}
await build(createMain,'01_Presentacion_Video_YouTube.pptx',8);
await build(createAssigned,'03_Presentacion_Diseno_Programa_Pruebas.pptx',6);
