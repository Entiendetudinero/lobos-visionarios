#!/usr/bin/env python3
"""Guion de las 50 historias destacadas (5 destacadas x 10). Escribe piezas.json.
tipo: v = vídeo (con voz y música), i = imagen. *texto* = azul. clips = nombres de los candidatos elegidos (Pixabay)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
P = []
def d(dest, n, tipo, h, p=(), voz=None, tono="cercano", **k):
    P.append(dict(id=f"{dest}-{n:02d}", dest=dest.split('-')[0], n=n, tipo=tipo, h=h, p=[p] if isinstance(p, str) else list(p), voz=voz, tono=tono, **k))

A = "1-quienes-somos"
d(A, 1, 'v', "¡Hola, familia! Somos *Lobos Visionarios*", "La manada que aprende a vender por internet con el celular y la IA.", "¡Hola, familia! Somos Lobos Visionarios. La manada que aprende a vender por internet, con el celular y la inteligencia artificial.", "ilusion", tag="QUIÉNES SOMOS", clips=["aullido", "manada"], grande=True)
d(A, 2, 'v', "Todo empezó *lejos de casa*", "Un colombiano, una maleta y Valencia. Año 2022.", "Todo empezó lejos de casa. Un colombiano, una maleta, y una ciudad nueva: Valencia.", tag="EL ORIGEN", clips=["maleta", "avion"])
d(A, 3, 'i', "De aquí *venimos*", "Por eso hablamos claro.", tag="SIN FILTRO", mosaico=[["camarero", "Camarero"], ["cocina", "Cocinero"], ["reparto", "Repartidor"], ["obra", "Peón de obra"]])
d(A, 4, 'v', "En pleno turno, *el móvil vibraba*", "Eran ventas por internet. Ahí vimos que había otro camino.", "En pleno turno, el móvil vibraba.| Eran ventas por internet. Y ahí vimos que había otro camino.", "intriga", tag="EL CLIC", clips=["cocina", "movilnoche"], aviso=["Venta realizada", "Tu producto digital acaba de venderse", "ahora"], nota="Recreación del aviso")
d(A, 5, 'i', "«No importa de dónde vengamos. Importa *adónde queremos ir*»", "Anderson, fundador de la manada", foto="x", cita=True)
d(A, 6, 'i', "¿Por qué *un lobo*?", "Porque solo, sobrevive. En manada, llega lejos.", foto="lobocara", tag="EL SÍMBOLO")
d(A, 7, 'v', "¿Y por qué *visionarios*?", "Miramos lo que viene y te lo contamos con palabras de la calle.", "¿Y por qué visionarios? Porque miramos lo que viene, y te lo contamos con palabras de la calle.", tag="EL NOMBRE", clips=["horizonte", "estrellas"])
d(A, 8, 'i', "Qué hacemos *cada día*", foto="laptop", tag="NUESTRO TRABAJO", items=["Enseñamos|La IA, explicada para tu mamá y para ti", "Probamos|Cada herramienta, antes de contártela", "Construimos|Webs, apps y robots, a la vista de todos"])
d(A, 9, 'i', "Lo que aquí *no vas a ver*", foto="dudas", tag="NUESTRA PALABRA", icono="✕", items=["Hazte rico en una semana", "Palabras raras para parecer expertos", "Testimonios inventados"])
d(A, 10, 'v', "Ya nos conoces. *¿Y tú?*", "¿Desde dónde nos lees? Respóndenos por DM.", "Ya nos conoces. ¿Y tú? Cuéntanos desde dónde nos lees.", tag="TE TOCA", clips=["amigos", "fogata"], pill="Te leemos 🐺")

B = "2-por-que-la-ia"
d(B, 1, 'v', "¿Por qué nos metimos *en la IA*?", "Por cansancio. Literal.", "¿Por qué nos metimos en la inteligencia artificial? Por cansancio. Literal.", "intriga", tag="POR QUÉ LA IA", clips=["cansado", "sofa"], grande=True)
d(B, 2, 'i', "Antes hacía falta *un equipo entero*", "Quien diseña, quien graba, quien edita, quien programa. Y dinero para pagarles.", foto="equipo", tag="ANTES")
d(B, 3, 'v', "Se acababa el turno. *Y las ganas*", "El sueño siempre quedaba para mañana.", "Se acababa el turno, y también las ganas. El sueño siempre quedaba para mañana.", "calma", tag="EL DOLOR", clips=["estres", "sofa"])
d(B, 4, 'v', "Hasta que *le preguntamos*", None or [], "Hasta que un día le preguntamos:| solo tengo mi celular y poco tiempo. ¿Por dónde empiezo?", "intriga", tag="EL CAMBIO", clips=["movilnoche"], chat=[["yo", "Quiero vender por internet. Solo tengo mi celular y poco tiempo. ¿Por dónde empiezo?"], ["ia", "Por lo que ya sabes hacer. ¿Qué te piden siempre tus amigos?"]], nota="Conversación de ejemplo")
d(B, 5, 'i', "Aquel equipo hoy *cabe en tu mano*", "Escribe, diseña, pone voz y programa. Tú decides qué se hace.", foto="manomovil", tag="AHORA")
d(B, 6, 'v', "Y sí: *nos dio miedo*", "¿Será muy difícil? ¿Será otro humo? ¿Nos va a reemplazar?", "Y sí, nos dio miedo. ¿Será muy difícil? ¿Será otro humo? ¿Nos va a reemplazar?", "intriga", tag="LA VERDAD", clips=["miedo", "dudas"])
d(B, 7, 'i', "La IA no tiene *tu historia*", "Ni tu acento, ni tus ganas. Eso lo pones tú.", foto="abrazo", tag="LO QUE ENTENDIMOS")
d(B, 8, 'i', "", partida=[["estres", "ANTES", "Publicar cuando sobraba tiempo"], ["movilsonrie", "AHORA", "Un robot publica. Nosotros aprobamos"]])
d(B, 9, 'v', "¿Qué ganamos de verdad? *Tiempo*", "Para cenar en familia. Para llamar a mamá.", "¿Y qué ganamos de verdad? Tiempo. Para cenar en familia. Para llamar a mamá.", tag="EL PREMIO", clips=["familia", "llamadamama"])
d(B, 10, 'i', "Nadie nace *sabiendo esto*", "Nosotros tampoco. ¿Qué te frena a ti? Cuéntanoslo por DM.", foto="mujerlaptop", tag="TE TOCA", pill="Te leemos 🐺")

C = "3-herramientas"
d(C, 1, 'v', "Nuestra *caja de herramientas*", "Lo que usamos de verdad, por encima y sin secretos.", "Esta es nuestra caja de herramientas. Lo que usamos de verdad, y sin secretos.", "ilusion", tag="HERRAMIENTAS", clips=["edicion"], nube=["claude-color", "openai", "gemini-color", "canva", "blender", "youtube", "hotmart", "github", "nanobanana-color"], grande=True)
d(C, 2, 'i', "Para *pensar y escribir*", foto="dudas", tag="1 · IDEAS", logos=[["claude-color", "Claude", "Nuestra mano derecha: web, robot y guiones"], ["openai", "ChatGPT", "Ideas y textos rápidos"], ["gemini-color", "Gemini", "Preguntas e imágenes"]])
d(C, 3, 'i', "Para *crear imágenes*", foto="pintar", tag="2 · IMAGEN", logos=[["nanobanana-color", "Nano Banana", "De aquí salió la cara de nuestro lobo"], ["canva", "Canva", "Diseños desde el celular"]], recurso="lobo")
d(C, 4, 'v', "Para que el lobo *cobre vida*", [], "Y para que el lobo cobre vida, usamos herramientas de tres dimensiones.", "ilusion", tag="3 · ANIMACIÓN 3D", clips=["edicion"], lobo3d=True, logos=[["tripo-color", "Tripo", "Convierte una imagen en un modelo 3D"], ["blender", "Blender", "Escenas y movimiento en 3D. Es gratis"]])
d(C, 5, 'v', "Esta voz que oyes *es IA*", "¿Lo habías notado?", "Esta voz que estás oyendo la hizo una inteligencia artificial. ¿Lo habías notado?", "cercano", tag="4 · VOZ", clips=["microfono"], onda=True, logos=[["voz", "Kokoro y Chatterbox", "Voces gratis, en español"]])
d(C, 6, 'i', "Para *montar los vídeos*", foto="edicion", tag="5 · VÍDEO", logos=[["pixabay", "Pixabay", "Clips reales y gratis"], ["ffmpeg", "FFmpeg", "Une imagen, voz y música"]])
d(C, 7, 'v', "Publicar *sin tocar el móvil*", "El robot vive aquí. Nosotros le damos el visto bueno.", "¿Y publicar? Lo hace un robot. Nosotros solo le damos el visto bueno.", "intriga", tag="6 · AUTOMÁTICO", clips=["movilsonrie"], logos=[["github", "GitHub", "Guarda el contenido y lo lanza a su hora"]], fila=["instagram", "facebook", "youtube"])
d(C, 8, 'i', "Para *responderte*", foto="manomovil", tag="7 · MENSAJES", logos=[["mc", "ManyChat", "Comentas una palabra y te llega el enlace"], ["whatsapp", "WhatsApp", "Aquí hablas con una persona"]])
d(C, 9, 'i', "Para *vender*", foto="carta", tag="8 · VENTAS", logos=[["hotmart", "Hotmart", "Cobra y entrega el curso"], ["netlify", "Netlify", "Donde vive nuestra web"]])
d(C, 10, 'v', "¿Cuál quieres que *te enseñemos*?", "Escríbenos el nombre por DM y hacemos un reel.", "¿Cuál quieres que te enseñemos? Escríbenos el nombre, y le hacemos un vídeo.", tag="TE TOCA", clips=["mujerlaptop", "movilsonrie"], pill="Dinos cuál 👇")

E = "4-logros"
d(E, 1, 'v', "Logros *de verdad*", "Los nuestros, y los de gente que cambió su vida con la IA. Siempre con su fuente.", "Logros de verdad. Los nuestros, y los de gente que cambió su vida con la inteligencia artificial.", "ilusion", tag="LOGROS", clips=["celebra", "amanecer"], grande=True)
d(E, 2, 'v', "Diciembre de 2020: *la primera venta*", "Un curso digital, hecho en equipo. Ese sonido no se olvida.", "Diciembre de dos mil veinte. Suena el móvil.| Es la primera venta por internet. Ese sonido no se olvida.", "intriga", tag="NUESTRO LOGRO", clips=["movilnoche", "movilsonrie"], aviso=["Venta realizada", "Tu primer curso digital", "dic 2020"], nota="Recreación del aviso")
d(E, 3, 'i', "*700 ventas*", ["Más de 700, con una comunidad de 240 mil personas en TikTok y muchas horas detrás.", "Aquella etapa terminó. Lo aprendido, no."], foto="horizonte", tag="NUESTRO LOGRO", numero=True, nota="Datos de Anderson, etapa anterior")
d(E, 4, 'v', "Y volvimos *a empezar de cero*", "42 publicaciones en tres semanas, con una IA al lado.", "Y volvimos a empezar de cero. Cuarenta y dos publicaciones en tres semanas, con una inteligencia artificial al lado.", "ilusion", tag="DICIEMBRE DE 2026", clips=["amanecer", "laptop"], nota="Del 6 al 28 de diciembre de 2026")
d(E, 5, 'i', "Una web, una app *y un robot*", "Los construimos contándole a la IA lo que queríamos.", foto="laptop", tag="NUESTRO LOGRO", recurso="app")
d(E, 6, 'v', "«Siento como si *acabara de ir a la universidad*»", ["Xochitl vende tamales en California. El inglés es su segundo idioma.", "Con ChatGPT prepara lo que quiere decir. Hoy habla con cualquiera."], "Xochitl vende tamales en California. Con la inteligencia artificial prepara lo que quiere decir en inglés.| Y dice: siento como si acabara de ir a la universidad.", tag="CASO REAL", clips=["cocinera", "tamales"], nota="Fuente: OpenAI, «Small business stories» · Imágenes ilustrativas")
d(E, 7, 'i', "Un panadero que *adivina la Navidad*", ["Javier empezó con la IA en 2019. Acertó las ventas de los días más fuertes.", "«Todos nos quedamos sorprendidos»."], foto="panadero", tag="CASO REAL", nota="Fuente: COPE, 2 de mayo de 2026 · Imagen ilustrativa")
d(E, 8, 'v', "Perdió la voz. *La IA se la devolvió*", ["Casey tiene ELA. Un implante lee lo que intenta decir y lo dice con su voz de antes.", "La primera vez, lloró de alegría."], "Casey perdió la voz por la ela. Hoy, un implante y una inteligencia artificial hablan por él, con su voz de antes.| La primera vez, lloró de alegría.", "calma", tag="CASO REAL", clips=["ela", "abrazo"], nota="Fuente: UC Davis Health, agosto de 2024 · Ensayo clínico · Imágenes ilustrativas")
d(E, 9, 'i', "Seis meses. *Una app. 80 millones USD*", ["Maor Shlomo creó Base44, que hace apps con IA, y la vendió a Wix.", "Es un caso excepcional. La lección: empezó pequeño y sin inversores."], foto="programador", tag="CASO REAL", nota="Fuente: TechCrunch, 18 de junio de 2025 · Imagen ilustrativa")
d(E, 10, 'i', "Este hueco *es tuyo*", "Cuéntanos tu avance, aunque sea pequeño. Con tu permiso, lo ponemos aquí.", foto="celebra", tag="TU LOGRO", pill="Cuéntanoslo por DM")

F = "5-unete"
d(F, 1, 'v', "Un lobo solo *sobrevive*. En manada, *avanza*", [], "Un lobo solo, sobrevive. En manada, avanza.", "intriga", tag="ÚNETE A LA MANADA", clips=["lobocara", "manada"], grande=True)
d(F, 2, 'i', "Esta manada *es para ti* si…", foto="dudas", tag="¿ES PARA TI?", icono="✓", items=["Tienes un celular y poco tiempo", "Empiezas de cero, o vuelves a empezar", "Quieres que te lo expliquen fácil"])
d(F, 3, 'v', "Paso 1. *Síguenos*", "Cada día, ideas y herramientas para vender con tu celular.", "Paso uno: síguenos. Cada día, ideas y herramientas para vender con tu celular.", tag="ENTRAR ES FÁCIL", clips=["movilsonrie", "manomovil"])
d(F, 4, 'i', "Paso 2. *Llévate la guía gratis*", ["«La mina de oro digital»: 4 negocios que puedes empezar con tu celular.", "*lobosvisionarios.es/gratis*"], foto="mujerlaptop", tag="REGALO", nota="Sin pagar y sin dejar tu correo")
d(F, 5, 'v', "¿Cuál es *tu mina*?", [], "Productos digitales. Tienda sin almacén. Miniaplicaciones con inteligencia artificial.| O un canal de YouTube. ¿Cuál es tu mina?", "intriga", tag="DENTRO DE LA GUÍA", clips=["puerta"], items=["Productos digitales", "Tienda sin almacén", "Miniapps con IA", "Canal de YouTube"])
d(F, 6, 'i', "Paso 3. *Habla*", "Pregunta, opina, cuéntanos tu idea. Aquí nadie se ríe de una pregunta.", foto="amigos", tag="LA MANADA ESCUCHA")
d(F, 7, 'v', "¿Quieres ir *más rápido*?", ["Domina la IA PRO: Edición Lobo", "7 misiones de 15 minutos. *14,99 USD*, pago único."], "¿Quieres ir más rápido? Son siete misiones, de quince minutos, desde tu celular.", "ilusion", tag="EL CURSO", clips=["laptop", "celebra"], pill="Escríbenos CURSO")
d(F, 8, 'i', "Tus *7 misiones*", foto="laptop", tag="EL CURSO POR DENTRO", items=["Tu oferta en una frase", "Un perfil que vende", "Tu fábrica de contenido", "Reels sin salir a cámara", "Publica en automático", "Mensajes que venden", "A por tu primera venta"])
d(F, 9, 'i', "Lo que *más nos preguntan*", foto="manomovil", tag="DUDAS", icono="?", items=["¿Necesito ordenador?|No. Todo desde el celular", "¿Tengo que salir a cámara?|No", "¿Cuánto tiempo al día?|Unos 15 minutos"])
d(F, 10, 'v', "La puerta *está abierta*", "Entra. Te estamos esperando.", "La puerta está abierta. Entra. Te estamos esperando.", tag="ÚNETE A LA MANADA", clips=["fogata", "aullido"], hueco="TOCA AQUÍ")
d(F + "-auto", 10, 'v', "La puerta *está abierta*", "Entra. Te estamos esperando.", "La puerta está abierta. Entra. Te estamos esperando.", tag="ÚNETE A LA MANADA", clips=["fogata", "aullido"], pill="Enlace en el perfil 🐺")
json.dump(P, open(os.path.join(D, 'piezas.json'), 'w'), ensure_ascii=False, indent=1)
import collections; print(len(P), collections.Counter((x['dest'], x['tipo']) for x in P))
