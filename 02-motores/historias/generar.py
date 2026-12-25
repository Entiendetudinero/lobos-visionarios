# Genera piezas/calendario-historias.json (3 historias al día) y piezas/destacadas.json
import json, os, datetime as dt
D = os.path.dirname(os.path.abspath(__file__))
cal = json.load(open(os.path.join(D, '../../04-calendario/calendario.json')))
posts = {(p['fecha'], p['hora']): p for p in cal['items']}
CURSO = "Domina la IA PRO · *Edición Lobo*"
TIPS = [
 ("PROMPT DEL DÍA", "Tu oferta en *una frase*", "«Ayúdame a escribir en una frase qué vendo, a quién y qué consigue. Mi negocio: [..]»"),
 ("TIP DEL LOBO", "Habla de *resultados*", "No digas «curso de cocina». Di «cenas listas en 15 minutos»."),
 ("PROMPT DEL DÍA", "30 ideas en *2 minutos*", "«Dame 30 ideas de publicaciones para [mi negocio], 10 consejos, 10 historias y 10 ventas.»"),
 ("TIP DEL LOBO", "Responde en la *primera hora*", "Los comentarios de la primera hora le dicen a Instagram que tu post vale la pena."),
 ("PROMPT DEL DÍA", "Tu bio en *3 líneas*", "«Escribe 3 bios de 150 caracteres: a quién ayudo, qué consiguen y qué hacer ahora.»"),
 ("TIP DEL LOBO", "Un *solo* enlace", "Si das 5 enlaces, no hacen clic en ninguno. Uno, y que lleve a un solo sitio."),
 ("PROMPT DEL DÍA", "Respuestas de *WhatsApp*", "«Escribe 5 respuestas amables para cuando me preguntan el precio, sin sonar a vendedor.»"),
 ("TIP DEL LOBO", "Hecho > *perfecto*", "La versión 1 vende más que la que nunca publicas."),
 ("PROMPT DEL DÍA", "Precio en *COP y EUR*", "«Mi producto cuesta [X] €. Dime un precio redondo y atractivo en pesos colombianos.»"),
 ("TIP DEL LOBO", "La palabra *porque*", "Da siempre una razón: con «porque» la gente dice sí más veces."),
 ("PROMPT DEL DÍA", "Guion de reel en *30 s*", "«Escribe un guion de reel de 30 s: gancho de 3 s, 3 pasos y llamada a la acción.»"),
 ("TIP DEL LOBO", "Publica a la *misma hora*", "Tu público se acostumbra. Nosotros: 13:40 y 19:40, todos los días."),
 ("PROMPT DEL DÍA", "Ideas de *producto*", "«Sé mucho de [tema]. Dame 5 productos digitales sencillos que alguien pagaría.»"),
 ("TIP DEL LOBO", "Sin salir a *cámara*", "Voz con IA, música libre y subtítulos. Así hacemos todos nuestros reels."),
 ("PROMPT DEL DÍA", "Organiza tu *semana*", "«Organiza esto de lunes a viernes, máximo 3 tareas al día: [pendientes].»"),
 ("TIP DEL LOBO", "Guarda > *like*", "Un post que se guarda llega a más gente. Por eso hacemos carruseles útiles."),
 ("PROMPT DEL DÍA", "Post de venta en *4 partes*", "«Escribe un post: gancho, problema, solución y llamada a la acción, para [producto].»"),
 ("TIP DEL LOBO", "Avisa si es *afiliado*", "Tu confianza vale más que una comisión."),
 ("PROMPT DEL DÍA", "Tu meta en *números*", "«Quiero ganar [X] € al mes vendiendo [Y]. ¿Cuántas ventas al día necesito?»"),
]
DM = "Escríbeme *CURSO* por DM"
TERCERA = {
 '2026-12-18': dict(tag="ALGO SE VIENE 👀", h2="Llevo semanas montando *esto*", p=["Lo que uso yo para publicar 2 veces al día sin tocar el móvil.", "El *lunes 21* te lo enseño."]),
 '2026-12-19': dict(tag="PREGUNTA A LA MANADA", h2="¿Qué te frena para *vender online*?", items=["No sé qué vender","No tengo tiempo","Me da vergüenza salir a cámara"], p=["Respóndeme por DM con el número 👇"]),
 '2026-12-20': dict(tag="MAÑANA 🐺", h2="Abro las *puertas*", p=["7 misiones de 15 minutos, desde el celular.", "Para pasar de cero a publicar en automático."], pill="Activa las notificaciones 🔔"),
 '2026-12-21': dict(tag="YA ESTÁ AQUÍ", h1=CURSO, p=["7 misiones · 15 min al día · desde el celular", "*14,99 €*"], pill=DM),
 '2026-12-22': dict(tag="QUÉ HAY DENTRO", h2="Tus *7 misiones*", items=["Tu oferta en una frase","Un perfil que vende","Tu fábrica de contenido","Reels sin salir a cámara","Publica en automático","Mensajes que venden","Tu primera venta"]),
 '2026-12-23': dict(tag="¿ES PARA TI?", h2="Sí, si…", items=["Quieres vender por internet|y no sabes por dónde empezar","Solo tienes el *celular*|y 15 minutos al día","No quieres salir a cámara|todavía"], pill=DM),
 '2026-12-24': dict(tag="NOCHEBUENA 🎄", h2="Feliz Nochebuena, *familia*", p=["Desde Valencia, con el corazón en Colombia.", "Gracias por estar aquí 🐺"]),
 '2026-12-25': dict(tag="TU REGALO", h2="Regálate *15 minutos* al día", p=["Lo que no empiezas hoy, sigue igual en enero.", CURSO + " · 14,99 €"], pill=DM),
 '2026-12-26': dict(tag="MISIÓN 3, GRATIS", h2="Tu fábrica de *contenido*", box="«Dame 30 ideas para [mi negocio] y escribe el guion de las 7 mejores, con gancho de 3 segundos.»", p=["Así empieza la misión 3 del curso."]),
 '2026-12-27': dict(tag="DETRÁS DEL ROBOT", h2="Así sale *cada post*", items=["Calendario del mes|Qué sale y a qué hora","Yo apruebo|Nada sale sin mi visto bueno","El robot publica|Instagram y Facebook"], p=["Lo enseño paso a paso en la misión 5."]),
 '2026-12-28': dict(tag="14,99 €", h2="Menos que una *cena fuera*", p=["Y te llevas un sistema que trabaja para ti todo el año."], pill=DM),
 '2026-12-29': dict(tag="PREGUNTAS", h2="Lo que más me *preguntan*", items=["¿Necesito ordenador?|No, todo desde el celular","¿Tengo que salir a cámara?|No","¿Cuánto tiempo al día?|15 minutos"], pill=DM),
 '2026-12-30': dict(tag="PREGUNTA A LA MANADA", h2="¿Cuál es tu *meta 2027*?", p=["Escríbemela por DM. Te leo una por una 🐺"]),
 '2026-12-31': dict(tag="ÚLTIMO DÍA DE 2026", h2="Gracias, *manada*", p=["2027 lo hacemos juntos 🥂"]),
 '2027-01-01': dict(tag="DÍA 1 DE 2027", h2="Empieza por la *misión 0*", p=["Un diagnóstico de 5 preguntas te dice por dónde empezar.", CURSO + " · 14,99 €"], pill=DM),
 '2027-01-02': dict(tag="DETRÁS DEL ROBOT", h2="2 posts al día, *3 redes*", p=["Sin despertador y sin olvidos.", "Te enseño a montarlo en la misión 5."]),
 '2027-01-03': dict(tag="PREGUNTA A LA MANADA", h2="¿Qué herramienta quieres que te *enseñe*?", items=["Voz con IA para reels","Publicar en automático","Responder mensajes con IA"], p=["Respóndeme por DM con el número 👇"]),
 '2027-01-04': dict(tag="7 DÍAS", h2="De cero a publicar en *automático*", p=["15 minutos al día, desde el celular."], pill=DM),
 '2027-01-05': dict(tag="REYES 👑", h2="Este año, regálate *empezar*", p=[CURSO + " · 14,99 €"], pill=DM),
}
H = []
d = dt.date(2026, 12, 18)
for i in range(19):
    f = d.isoformat()
    p1 = posts.get((f, '13:40'))
    nuevo = p1['titulo'] if p1 and p1['estado'] == 'aprobado' else None
    if nuevo:
        H.append(dict(id=f"{f}_1340_nuevo", fecha=f, hora='13:40', tag="NUEVO EN EL PERFIL", h2=nuevo, p=["Toca mi foto de perfil y míralo 👆"], esquina="🐺", pie="Guárdalo para después"))
    t = TIPS[i]
    H.append(dict(id=f"{f}_1940_tip", fecha=f, hora='19:40', tag=t[0], h2=t[1], box=t[2], esquina="🐺", pie="Haz captura 📸"))
    H.append(dict(id=f"{f}_1941_manada", fecha=f, hora='19:40', esquina="🐺", pie="La manada digital", **TERCERA[f]))
    d += dt.timedelta(days=1)
json.dump(H, open(os.path.join(D, 'piezas/calendario-historias.json'), 'w'), ensure_ascii=False, indent=1)
DEST = [
 dict(id="d-empieza-1", destacada="Empieza aquí", tag="EMPIEZA AQUÍ", h1="¡Hola, *familia*!", p=["Soy Anderson: colombiano en Valencia desde 2022.", "Aquí aprendes a vender por internet con el *celular* y la *IA*."]),
 dict(id="d-empieza-2", destacada="Empieza aquí", tag="QUÉ VAS A ENCONTRAR", h2="Cada día, *2 publicaciones*", items=["13:40|Un tip o una historia","19:40|Una herramienta o un plan","Historias|Prompts que puedes copiar"]),
 dict(id="d-empieza-3", destacada="Empieza aquí", tag="TU PRIMER PASO", h2="Comenta *IA* en cualquier reel", p=["y te mando mi guía gratis para vender con tu celular 📩"]),
 dict(id="d-curso-1", destacada="Curso", tag="EL CURSO", h1=CURSO, p=["7 misiones de 15 minutos, desde el celular.", "*14,99 €*"], pill=DM),
 dict(id="d-curso-2", destacada="Curso", tag="QUÉ HAY DENTRO", h2="Tus *7 misiones*", items=["Tu oferta en una frase","Un perfil que vende","Tu fábrica de contenido","Reels sin salir a cámara","Publica en automático","Mensajes que venden","Tu primera venta"]),
 dict(id="d-curso-3", destacada="Curso", tag="PREGUNTAS", h2="Lo que más me *preguntan*", items=["¿Necesito ordenador?|No, todo desde el celular","¿Tengo que salir a cámara?|No","¿Cuánto tiempo al día?|15 minutos"]),
 dict(id="d-curso-4", destacada="Curso", tag="CÓMO ENTRAR", h2="Escríbeme *CURSO* por DM", p=["o entra en *lobosvisionarios.es/ig* (enlace en la bio)."]),
 dict(id="d-herr-1", destacada="Herramientas IA", tag="HERRAMIENTAS IA", h2="Las que *uso yo*, gratis", items=["ChatGPT|Textos e ideas","Gemini + Nano Banana|Imágenes y fotos de producto","Canva|Diseños desde el móvil","Meta Business Suite|Programar publicaciones"]),
]
for x in DEST: x.setdefault('esquina', '🐺'); x.setdefault('pie', x['destacada'])
json.dump(DEST, open(os.path.join(D, 'piezas/destacadas.json'), 'w'), ensure_ascii=False, indent=1)
print(len(H), 'historias +', len(DEST), 'para destacadas')
