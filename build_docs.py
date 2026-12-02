from pathlib import Path
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'ENTREGABLES-FINALES'
EVID = OUT / 'Evidencias'
ASSETS = ROOT / 'docs' / 'assets'

NAVY='11243A'; TEAL='00A896'; PALE='EAF6F5'; MID='52657A'; LIGHT='F3F6F8'; RED='B9424A'

def set_cell_shading(cell, color):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),color); tcPr.append(shd)

def set_cell_border(cell, color='D7E0E7', sz='6'):
    tc=cell._tc; tcPr=tc.get_or_add_tcPr(); borders=tcPr.first_child_found_in('w:tcBorders')
    if borders is None: borders=OxmlElement('w:tcBorders'); tcPr.append(borders)
    for edge in ('top','left','bottom','right','insideH','insideV'):
        tag='w:'+edge; el=borders.find(qn(tag))
        if el is None: el=OxmlElement(tag); borders.append(el)
        el.set(qn('w:val'),'single'); el.set(qn('w:sz'),sz); el.set(qn('w:color'),color)

def set_font(run, size=12, color=NAVY, bold=False, name='Tahoma', italic=False):
    run.font.name=name; run._element.rPr.rFonts.set(qn('w:eastAsia'),name)
    run.font.size=Pt(size); run.font.color.rgb=RGBColor.from_string(color); run.bold=bold; run.italic=italic

def setup_doc(title):
    d=Document(); sec=d.sections[0]
    sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.65); sec.left_margin=Inches(.8); sec.right_margin=Inches(.8)
    for sty in ('Normal','Body Text'):
        s=d.styles[sty]; s.font.name='Tahoma'; s._element.rPr.rFonts.set(qn('w:eastAsia'),'Tahoma'); s.font.size=Pt(12); s.font.color.rgb=RGBColor.from_string(NAVY)
        s.paragraph_format.space_after=Pt(6); s.paragraph_format.line_spacing=1.08
    for sty,size in [('Title',26),('Heading 1',17),('Heading 2',14),('Heading 3',12)]:
        s=d.styles[sty]; s.font.name='Tahoma'; s._element.rPr.rFonts.set(qn('w:eastAsia'),'Tahoma'); s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor.from_string(NAVY); s.paragraph_format.keep_with_next=True
    foot=sec.footer.paragraphs[0]; foot.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    r=foot.add_run('Estación virtual IoT   |   '); set_font(r,9,MID)
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); foot._p.append(fld)
    d.core_properties.title=title; d.core_properties.author='Gonzalo Davila Ochochoque y Pedro Junior Suarez Lavado'
    return d

def add_title(d, text, level=1):
    p=d.add_paragraph(style=f'Heading {level}'); p.paragraph_format.space_before=Pt(12 if level==1 else 8); p.paragraph_format.space_after=Pt(5); p.add_run(text); return p

def para(d,text='',boldlead=None,italic=False):
    p=d.add_paragraph()
    if boldlead and text.startswith(boldlead):
        r=p.add_run(boldlead); set_font(r,12,NAVY,True); r=p.add_run(text[len(boldlead):]); set_font(r,12,NAVY,False,italic=italic)
    else:
        r=p.add_run(text); set_font(r,12,NAVY,False,italic=italic)
    return p

def bullet(d,text,level=0):
    p=d.add_paragraph(style='List Bullet' if level==0 else 'List Bullet 2'); r=p.add_run(text); set_font(r,12); return p

def codebox(d,code,explain):
    t=d.add_table(rows=1,cols=1); t.alignment=WD_TABLE_ALIGNMENT.CENTER; c=t.cell(0,0); set_cell_shading(c,'122238'); set_cell_border(c,'122238','8')
    c.margin_top=Inches(.10); c.margin_bottom=Inches(.10); c.margin_left=Inches(.14); c.margin_right=Inches(.14)
    p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(0)
    r=p.add_run(code); set_font(r,9,'E7F3F4',False,'Consolas')
    p=d.add_paragraph(); p.paragraph_format.space_before=Pt(3); r=p.add_run('Explicación. '); set_font(r,11,TEAL,True); r=p.add_run(explain); set_font(r,11,NAVY)

def table(d,headers,rows,widths=None):
    t=d.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=True
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; set_cell_shading(c,NAVY); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(0); r=p.add_run(h); set_font(r,10,'FFFFFF',True)
    for rid,row in enumerate(rows):
        cells=t.add_row().cells
        for i,val in enumerate(row):
            c=cells[i]; set_cell_shading(c,'F4F7F9' if rid%2==0 else 'FFFFFF'); set_cell_border(c)
            p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(1); r=p.add_run(str(val)); set_font(r,10,NAVY)
    return t

def picture(d,path,width,caption):
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True
    p.add_run().add_picture(str(path),width=Inches(width))
    cap=d.add_paragraph(); cap.alignment=WD_ALIGN_PARAGRAPH.CENTER; cap.paragraph_format.space_after=Pt(7); cap.paragraph_format.keep_with_next=False
    r=cap.add_run(caption); set_font(r,9,MID,False,italic=True)

def hyperlink(paragraph,text,url):
    part=paragraph.part; rid=part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
    h=OxmlElement('w:hyperlink'); h.set(qn('r:id'),rid); rr=OxmlElement('w:r'); pr=OxmlElement('w:rPr')
    col=OxmlElement('w:color'); col.set(qn('w:val'),TEAL); pr.append(col); u=OxmlElement('w:u'); u.set(qn('w:val'),'single'); pr.append(u)
    fonts=OxmlElement('w:rFonts'); fonts.set(qn('w:ascii'),'Tahoma'); fonts.set(qn('w:hAnsi'),'Tahoma'); pr.append(fonts)
    sz=OxmlElement('w:sz'); sz.set(qn('w:val'),'20'); pr.append(sz); rr.append(pr); tx=OxmlElement('w:t'); tx.text=text; rr.append(tx); h.append(rr); paragraph._p.append(h)

def cover(d,title,subtitle):
    p=d.add_paragraph(); p.paragraph_format.space_before=Pt(38); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run('PROYECTO IoT  |  ESP32 + DHT22'); set_font(r,12,TEAL,True)
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(20); p.paragraph_format.space_after=Pt(12)
    r=p.add_run(title); set_font(r,27,NAVY,True)
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run(subtitle); set_font(r,13,MID)
    t=d.add_table(rows=1,cols=1); c=t.cell(0,0); set_cell_shading(c,PALE); set_cell_border(c,PALE,'10')
    c.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER
    for line in ['INTEGRANTES','Gonzalo Davila Ochochoque','Pedro Junior Suarez Lavado','DOCENTE','Juan Michael Dávila Galindo']:
        p=c.add_paragraph() if c.paragraphs[0].text else c.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        r=p.add_run(line); set_font(r,12,TEAL if line in ('INTEGRANTES','DOCENTE') else NAVY,line in ('INTEGRANTES','DOCENTE'))
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(18); r=p.add_run('2026'); set_font(r,11,MID)
    d.add_page_break()

def create_tutorial():
    d=setup_doc('Tutorial digital: estación virtual de temperatura y humedad')
    cover(d,'Tutorial digital','Implementación, conexión, programación y pruebas en Wokwi')
    add_title(d,'1. Propósito del proyecto')
    para(d,'La estación virtual mide temperatura y humedad con un DHT22 conectado a un ESP32. Cada lectura válida recibe un estado: NORMAL cuando la temperatura queda entre 18 °C y 30 °C, inclusive, y ALERTA cuando queda fuera del intervalo. El ESP32 publica el JSON y el estado por MQTT y, además, envía el JSON por HTTP a httpbin.org.')
    add_title(d,'Objetivos',2)
    for x in ['Conectar un sensor DHT22 al GPIO 15 del ESP32 dentro del simulador Wokwi.','Leer y validar valores cada cinco segundos sin bloquear la atención del cliente MQTT.','Clasificar la temperatura según dos umbrales y transmitir los datos por MQTT y HTTP.','Verificar mensajes MQTT existentes y explicar cómo repetir las pruebas en Wokwi.']: bullet(d,x)
    add_title(d,'Alcance y evidencia disponible',2)
    para(d,'El circuito y el sensor son virtuales. En la carpeta fuente existe un firmware compilado hoy y hay capturas reales de MQTTX, fechadas el 25 de noviembre de 2026. No encontramos capturas del monitor serial ni de la ventana de Wokwi en ejecución en esta sesión; por eso no las presentamos como evidencia. Las imágenes de MQTTX documentan lecturas recibidas previamente y no prueban una nueva ejecución durante la preparación de este tutorial.')

    add_title(d,'2. Componentes virtuales')
    table(d,['Elemento','Uso en el proyecto'],[
        ('ESP32 DevKit v1 (Wokwi)','Ejecuta el firmware, lee el pin GPIO 15 y maneja Wi-Fi/MQTT/HTTP.'),
        ('Sensor DHT22 (Wokwi)','Entrega temperatura y humedad configurables desde el panel del componente.'),
        ('Conexiones virtuales','VCC a 3V3, SDA a GPIO 15 y GND a GND. No hay componentes físicos.'),
        ('Wokwi-GUEST','Red Wi-Fi virtual sin contraseña, usada por el código.'),
        ('HiveMQ Public Broker','Broker MQTT público en broker.hivemq.com, puerto 1883.'),
        ('httpbin.org','Servicio de eco HTTP para observar el cuerpo JSON enviado.'),
        ('MQTTX','Cliente de escritorio que muestra los topics y payloads recibidos.')])

    add_title(d,'3. Esquema del circuito y conexiones')
    para(d,'El siguiente esquema interpreta las conexiones guardadas en diagram.json. Es una ilustración técnica derivada del archivo del circuito, no una captura de pantalla del simulador.')
    picture(d,EVID/'esquema_circuito.png',6.3,'Esquema lógico derivado de diagram.json; no es una captura del simulador')
    table(d,['DHT22','ESP32','Color del cable en diagram.json'],[
        ('VCC','3V3','Rojo'),('SDA / DATA','GPIO 15','Verde'),('GND','GND.1','Negro')])
    para(d,'El proyecto usa el sensor como pieza virtual; el archivo diagram.json conserva sus atributos iniciales: temperatura 25 °C y humedad 60 %.')

    add_title(d,'4. Herramientas y configuración')
    for x in ['Visual Studio Code.','Extensión PlatformIO IDE para compilar el proyecto ESP32.','Extensión Wokwi Simulator para ejecutar diagram.json con el firmware local.','Cliente MQTTX para comprobar la suscripción al broker público.']: bullet(d,x)
    add_title(d,'Abrir el proyecto y compilar',2)
    for x in ['Abre en VS Code la carpeta que contiene platformio.ini.','Espera a que PlatformIO resuelva las dependencias declaradas en lib_deps.','Ejecuta PlatformIO: Build o el comando pio run desde la terminal.','Confirma que la compilación finaliza sin errores y genera .pio/build/esp32dev/firmware.bin y firmware.elf.']: bullet(d,x)
    para(d,'El workspace ya contiene firmware.bin y firmware.elf compilados el 1 de diciembre de 2026. En esta revisión no pudimos ejecutar pio run porque el comando PlatformIO no está disponible en PATH. La presencia del binario es un artefacto previo, no una nueva compilación confirmada por esta preparación.')
    add_title(d,'Iniciar Wokwi',2)
    for x in ['En VS Code ejecuta F1 y elige Wokwi: Start Simulator.','Si Wokwi pregunta por la configuración, selecciona wokwi.toml.','Observa el circuito y abre el monitor serial integrado. La configuración apunta al firmware .pio/build/esp32dev/firmware.bin.','Para conectar a internet, el firmware usa Wokwi-GUEST con contraseña vacía y canal 6.']: bullet(d,x)
    codebox(d,'[wokwi]\nversion = 1\nfirmware = ".pio/build/esp32dev/firmware.bin"\nelf = ".pio/build/esp32dev/firmware.elf"','wokwi.toml conecta el simulador con los binarios producidos por PlatformIO.')

    add_title(d,'5. Procedimiento de implementación desde cero')
    steps=[('1. Crear el proyecto','Inicializa un proyecto PlatformIO con placa esp32dev y framework Arduino. Conserva la estructura src/main.cpp, platformio.ini, diagram.json y wokwi.toml.'),('2. Declarar librerías','Añade DHT sensor library de Adafruit, Adafruit Unified Sensor, PubSubClient y ArduinoJson en lib_deps.'),('3. Dibujar el circuito','En Wokwi agrega un ESP32 DevKit y un DHT22. Conecta VCC a 3V3, SDA a GPIO 15 y GND a GND.'),('4. Configurar el muestreo','Define umbrales 18 y 30 °C y una pausa de 5000 ms entre muestras. El DHT22 requiere al menos dos segundos entre lecturas.'),('5. Configurar comunicaciones','Conecta el Wi-Fi virtual Wokwi-GUEST. Configura el broker HiveMQ y los topics /lectura y /estado; configura httpbin.org/post como destino HTTP.'),('6. Implementar y compilar','En setup inicializa serial a 115200 baudios, DHT y broker. En loop mantiene mqtt.loop(), valida la lectura, clasifica el estado y serializa el JSON.'),('7. Ejecutar y observar','Inicia la simulación desde Wokwi. Verifica los mensajes del monitor serial y revisa MQTTX con una suscripción a esp32/estacion-virtual/davila-suarez/#.'),('8. Variar el sensor','Cambia la temperatura desde el control del DHT22 a 25 °C, 31.4 °C y 10 °C. Verifica NORMAL, ALERTA y ALERTA, respectivamente.')]
    for h,b in steps:
        add_title(d,h,2); para(d,b)

    add_title(d,'6. Fragmentos clave del código')
    codebox(d,'const float TEMP_MIN = 18.0;\nconst float TEMP_MAX = 30.0;\nconst unsigned long INTERVALO_MS = 5000;','El programa conserva dos límites y espera cinco segundos entre muestras.')
    codebox(d,'const char* evaluarEstado(float t) {\n  return (t < TEMP_MIN || t > TEMP_MAX) ? "ALERTA" : "NORMAL";\n}','La función incluye los extremos: 18.0 y 30.0 °C producen NORMAL; valores menores o mayores producen ALERTA.')
    codebox(d,'float h = dht.readHumidity();\nfloat t = dht.readTemperature();\nif (isnan(h) || isnan(t)) {\n  Serial.println("Error al leer el DHT22");\n  return;\n}','El programa descarta la muestra si el sensor no devuelve números válidos.')
    codebox(d,'doc["temperatura"] = round(t * 10) / 10.0;\ndoc["humedad"] = round(h * 10) / 10.0;\ndoc["estado"] = estado;\nserializeJson(doc, payload, sizeof(payload));','ArduinoJson prepara un mensaje con el dispositivo, número de muestra, variables, estado y límites.')
    codebox(d,'mqtt.publish(MQTT_TOPIC, payload);\nmqtt.publish(MQTT_TOPIC_ESTADO, estado);\npublicarHTTP(payload);','El mismo ciclo envía el JSON al topic de lecturas, el texto de estado al topic auxiliar y el JSON por HTTP.')

    add_title(d,'7. Pruebas y resultados documentados')
    para(d,'Las dos capturas siguientes son archivos existentes del proyecto. Muestran lo recibido por MQTTX en una conexión al broker público. No añaden resultados que no aparezcan en las imágenes.')
    picture(d,ASSETS/'mqttx-alerta.png',6.1,'Captura existente cuyo nombre incluye alerta, pero el contenido visible muestra NORMAL: 25 °C, 60 % de humedad, muestra 42. Fecha 25-11-2026.')
    picture(d,ASSETS/'mqttx-conectado.png',6.1,'Captura existente de conexión MQTTX al broker, sin una lectura ALERTA visible.')
    table(d,['Prueba','Evidencia consultada','Resultado que puede afirmarse'],[
        ('MQTT: estado NORMAL','mqttx-alerta.png y GUIA.md','La imagen llamada mqttx-alerta muestra topic, JSON, muestra 42, 25 °C, 60 % y NORMAL.'),
        ('MQTT: estado ALERTA','GUIA.md; imagen incongruente','La guía informa muestra 49 y 31.4 °C, pero ninguna captura disponible lo confirma. mqttx-alerta.png muestra NORMAL y muestra 42.'),
        ('Conexión MQTT','mqttx-conectado.png y GUIA.md','La guía reporta conexión al broker público y la captura muestra la interfaz MQTTX conectada.'),
        ('Compilación actual','firmware.bin / firmware.elf en .pio','Hay artefactos compilados con sello temporal 1-12-2026. No fue posible repetir pio run.'),
        ('Monitor serial, HTTP 200 y pruebas 10 °C / 35 °C','Sin captura disponible en el workspace','Pendiente de capturar en una sesión visible de Wokwi. No se presenta como prueba ejecutada aquí.')])
    add_title(d,'Repetición de pruebas NORMAL / ALERTA',2)
    for x in ['Conecta MQTTX a broker.hivemq.com, puerto 1883, sin TLS.','Suscribe el filtro esp32/estacion-virtual/davila-suarez/# con QoS 0.','En Wokwi fija 25 °C y 60 %: espera NORMAL en los topics de lectura y estado.','Fija 31.4 °C: espera ALERTA. Fija 10 °C: también espera ALERTA.','Regresa a 25 °C y guarda capturas de la pantalla real de Wokwi y del mensaje recibido.']: bullet(d,x)

    add_title(d,'8. Funcionamiento y arquitectura')
    table(d,['Etapa','Acción del firmware'],[
        ('Sensor','El DHT22 entrega temperatura y humedad al ESP32 por GPIO 15.'),
        ('Filtro','El firmware rechaza NaN para no transmitir lecturas inválidas.'),
        ('Decisión','TEMP_MIN ≤ T ≤ TEMP_MAX produce NORMAL; fuera del intervalo produce ALERTA.'),
        ('Empaquetado','ArduinoJson crea un objeto con dispositivo, muestra, temperatura, humedad, estado y umbrales.'),
        ('Publicación','MQTT publica JSON en /lectura y texto en /estado; HTTP POST envía el JSON a httpbin.org.')])
    para(d,'El broker configurado es público y el puerto MQTT 1883 transmite sin TLS. Los topics de ejemplo también son públicos: evita enviar datos sensibles y cambia el identificador del topic si otros grupos los usan.')

    add_title(d,'9. Problemas observados y mejoras futuras')
    for x in ['La sesión de preparación no tenía el comando pio disponible para recompilar ni una ventana Wokwi visible para repetir la simulación.','El HTTP a httpbin.org depende de la disponibilidad de un servicio externo; el código registra el código de respuesta para facilitar el diagnóstico.','Un broker público puede mezclar tráfico de diferentes usuarios.','Como mejoras se pueden añadir TLS con credenciales protegidas, un broker propio, guardado de histórico y un panel de tendencias.','Conviene desacoplar HTTP del ciclo principal con colas o temporizadores si la latencia del endpoint afecta la lectura periódica.']: bullet(d,x)
    add_title(d,'Conclusiones')
    para(d,'La solución existente integra lectura ambiental virtual, evaluación mediante umbrales y transporte IoT por MQTT y HTTP. El archivo diagram.json define un circuito mínimo reproducible y el firmware publica campos legibles por otros clientes. La captura visible de MQTTX respalda una lectura NORMAL. La guía menciona una lectura ALERTA, pero el archivo etiquetado como alerta muestra NORMAL, por lo que ese resultado aún necesita una captura verificable. También deben registrarse en una sesión real las pantallas del circuito, monitor serial, controles de temperatura y respuesta HTTP.')

    add_title(d,'Bibliografía (APA 7)')
    refs=[('Adafruit Industries. (s. f.). DHT sensor library. GitHub.','https://github.com/adafruit/DHT-sensor-library'),('ArduinoJson. (s. f.). ArduinoJson 7 documentation.','https://arduinojson.org/v7/doc/'),('HiveMQ. (s. f.). MQTT essentials. HiveMQ.','https://www.hivemq.com/mqtt/'),('PlatformIO. (s. f.). Project configuration file (platformio.ini). PlatformIO Documentation.','https://docs.platformio.org/en/stable/projectconf/index.html'),('Wokwi. (s. f.). ESP32 WiFi networking. Wokwi Docs.','https://docs.wokwi.com/guides/esp32-wifi'),('Wokwi. (s. f.). Configuring your project (wokwi.toml). Wokwi Docs.','https://docs.wokwi.com/vscode/project-config'),('Espressif Systems. (s. f.). Wi-Fi API. ESP-IDF Programming Guide.','https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_wifi.html')]
    for ref,url in refs:
        p=d.add_paragraph(); p.paragraph_format.left_indent=Inches(.3); p.paragraph_format.first_line_indent=Inches(-.3); p.paragraph_format.space_after=Pt(6)
        r=p.add_run(ref+' '); set_font(r,10,NAVY); hyperlink(p,url,url)
    path=OUT/os.environ.get('TUTORIAL_FILENAME','02_Tutorial_Digital.docx'); d.save(path); return path

def create_script():
    d=setup_doc('Guion de exposición y demostración de la estación IoT')
    cover(d,'Guion para el video de YouTube','Presentación del proyecto y demostración sugerida')
    para(d,'Duración estimada: 6 a 8 minutos. Reparto sugerido: Gonzalo presenta el contexto, arquitectura y lógica; Pedro presenta evidencias, pruebas y mejoras. Las indicaciones entre corchetes son acciones para la grabación.')
    scenes=[
      ('Diapositiva 1. Portada | 20 segundos','Gonzalo: “Hola, somos Gonzalo Davila Ochochoque y Pedro Junior Suarez Lavado. Presentamos nuestra estación virtual de temperatura y humedad con ESP32, DHT22 y Wokwi. Nuestro docente es Juan Michael Dávila Galindo.”','Mostrar la portada y señalar los nombres.'),
      ('Diapositiva 2. Problema y objetivo | 45 segundos','Gonzalo: “Una lectura de temperatura aislada no permite avisar a otro sistema cuando supera límites. Nuestro objetivo es leer temperatura y humedad, decidir un estado y enviar los datos por MQTT y HTTP.”','Resumir las condiciones de operación y nombrar los umbrales 18 y 30 °C.'),
      ('Diapositiva 3. Componentes y circuito | 55 segundos','Gonzalo: “La estación usa dos componentes virtuales. El DHT22 lleva VCC a 3V3, SDA a GPIO 15 y GND a GND. El ESP32 se conecta a Wokwi-GUEST.”','[En la demostración, enfocar diagram.json o la vista Wokwi real si está disponible. Mostrar el sensor y los cables. No narrar la ilustración como captura.]'),
      ('Diapositiva 4. Código | 60 segundos','Gonzalo: “El programa espera cinco segundos entre lecturas, valida que el DHT22 devuelva números y clasifica la temperatura. Luego serializa la muestra en JSON y publica en dos topics MQTT y un endpoint HTTP.”','Señalar la función evaluarEstado y las líneas de publish. Explicar NORMAL inclusivo en los límites.'),
      ('Diapositiva 5. JSON y configuración | 60 segundos','Gonzalo: “ArduinoJson arma un objeto con el identificador, el número de muestra, temperatura, humedad, estado y umbrales. serializeJson lo convierte en el payload. El ESP32 se conecta al Wi-Fi virtual Wokwi-GUEST y publica por MQTT en HiveMQ, puerto 1883. También envía el mismo JSON por HTTP a httpbin.org/post, un servicio de eco que no guarda el histórico.”','Señalar primero las líneas doc[...] y serializeJson en src/main.cpp; después ubicar SSID, broker, puerto, topics y URL HTTP. Aclarar que se muestran fragmentos del fuente, no capturas de una ejecución.'),
      ('Diapositiva 6. Simulación y MQTT | 60 segundos','Pedro: “Al ejecutar Wokwi, el firmware envía las lecturas al broker de HiveMQ. MQTTX puede suscribirse al filtro del proyecto para observar los topics de lectura y estado.”','[Demostración real recomendada: iniciar Wokwi, mostrar el monitor serial con Wi-Fi/MQTT conectado, cambiar el DHT22 a 25 °C, y mostrar la lectura que llega a MQTTX.]'),
      ('Diapositiva 7. Pruebas | 60 segundos','Pedro: “La captura visible de MQTTX muestra NORMAL a 25 grados. La guía registra una prueba ALERTA a 31.4 grados, pero el archivo llamado mqttx-alerta muestra NORMAL. Por eso presentamos la ALERTA como un resultado reportado, aún sin evidencia visual consistente.”','Mostrar la captura real de MQTTX y señalar la diferencia entre el nombre del archivo y el mensaje visible. Si se repite la prueba en vivo, dejar visibles la temperatura del DHT22, el monitor serial y el mensaje MQTT antes de capturar.'),
      ('Diapositiva 8. Conclusiones | 45 segundos','Pedro: “El proyecto conecta sensor, lógica de umbrales y mensajería IoT. Como siguiente paso, registraremos la sesión completa de Wokwi y añadiremos seguridad de transporte y almacenamiento histórico.”','Cerrar indicando el alcance virtual y agradecer al docente.')]
    for title,script,stage in scenes:
        add_title(d,title)
        p=d.add_paragraph(); r=p.add_run('Texto sugerido. '); set_font(r,12,TEAL,True); r=p.add_run(script); set_font(r,12)
        p=d.add_paragraph(); r=p.add_run('En pantalla. '); set_font(r,11,NAVY,True); r=p.add_run(stage); set_font(r,11,MID,False,italic=True)
    add_title(d,'Demostración paso a paso')
    for x in ['Antes de grabar: compilar con pio run e iniciar Wokwi desde VS Code. Comprueba que el firmware apunta a wokwi.toml.','Abre el monitor serial y MQTTX en paralelo. Suscribe esp32/estacion-virtual/davila-suarez/#.','Deja el DHT22 en 25 °C y 60 %. Espera al menos un periodo de muestreo y muestra NORMAL en serial y MQTTX.','Sube a 31.4 °C. Espera el siguiente ciclo y muestra ALERTA en serial y MQTTX.','Si quieres cubrir el límite inferior, cambia a 10 °C y espera ALERTA. Regresa a 25 °C.','Muestra el código HTTP del POST solamente si aparece en la sesión grabada. No uses una captura simulada para completar una salida ausente.','Guarda capturas de pantalla del circuito, lectura del monitor serial, variable del sensor y mensaje recibido.']: bullet(d,x)
    add_title(d,'Nota sobre lo que se puede afirmar')
    para(d,'Las evidencias incluidas ahora son imágenes preexistentes de MQTTX. El archivo mqttx-alerta.png muestra una lectura NORMAL, no ALERTA; el estado ALERTA descrito por la guía no quedó verificado en una captura. Tampoco hay imagen de Wokwi, monitor serial, ajuste del sensor ni salida HTTP en la carpeta de trabajo. Si no se obtiene una ejecución nueva para el video, indiquen que las capturas provienen de una prueba previa y no muestren resultados de serial o HTTP como observados.')
    path=OUT/'04_Guion_Video_YouTube.docx'; d.save(path); return path

if __name__=='__main__':
    OUT.mkdir(exist_ok=True); EVID.mkdir(exist_ok=True)
    for name in ('mqttx-conectado.png','mqttx-normal.png','mqttx-alerta.png'):
        (EVID/name).write_bytes((ASSETS/name).read_bytes())
    (EVID/'diagram.json').write_bytes((ROOT/'diagram.json').read_bytes())
    im=Image.new('RGB',(1500,650),'#F6F9FB'); dr=ImageDraw.Draw(im)
    try:
        f=ImageFont.truetype('arial.ttf',32); fs=ImageFont.truetype('arial.ttf',24); fb=ImageFont.truetype('arial.ttf',27)
    except OSError:
        f=fs=fb=ImageFont.load_default()
    dr.rounded_rectangle((90,105,675,555),radius=28,fill='#122238',outline='#00A896',width=6)
    dr.text((185,145),'ESP32 DevKit',font=f,fill='white')
    dr.text((145,250),'3V3',font=fb,fill='#FF6A61'); dr.text((145,360),'GPIO 15',font=fb,fill='#4ACEA6'); dr.text((145,465),'GND',font=fb,fill='#CAD3DC')
    dr.rounded_rectangle((930,190,1405,470),radius=24,fill='white',outline='#9CB2C2',width=5)
    dr.text((1025,225),'DHT22',font=f,fill='#122238')
    dr.text((1015,305),'VCC',font=fb,fill='#52657A'); dr.text((1015,365),'SDA / DATA',font=fb,fill='#52657A'); dr.text((1015,425),'GND',font=fb,fill='#52657A')
    for (y1,y2,col) in [(276,330,'#E34E52'),(385,390,'#00A896'),(500,445,'#283847')]:
        dr.line((390,y1,920,y2),fill=col,width=10)
    dr.text((420,42),'Conexiones según diagram.json',font=f,fill='#122238')
    dr.text((780,575),'Wokwi · sensor virtual · sin hardware físico',font=fs,fill='#52657A')
    im.save(EVID/'esquema_circuito.png')
    create_tutorial(); create_script()
    print('Documentos Word creados en',OUT)
