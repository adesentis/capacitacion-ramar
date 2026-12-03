# Genera modulo-2-higiene.html y modulo-3-linea.html a partir de la plantilla del Módulo 1
import base64, json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / 'src' / 'modulo-1.html').read_text(encoding='utf-8')
ROSTER = {"IPS-18": "María del Carmen García López", "IPS-28": "Alicia Ornelas Zamora", "IPS-31": "Sergio Eduardo Morales Medina"}
LOGO = 'data:image/png;base64,' + base64.b64encode((ROOT.parent / 'curso' / 'logo.png').read_bytes()).decode()


def mapa(actual):
    mods = [
        ('Trato al comensal', 'Por qué importa el trato, cómo recibir, servir, resolver y despedir, y qué hacer con una queja.'),
        ('Higiene y control de plagas', 'Manos, utensilios, alimentos seguros, basura y qué hacer si aparece una plaga.'),
        ('Línea, porciones y presentación', 'Montaje a tiempo, roles en la línea, báscula, temperatura y el menú prometido.'),
    ]
    out = ['<ol class="map">']
    for i, (t, d) in enumerate(mods, 1):
        tag = '<span class="tag">Hoy</span>' if i == actual else '<span class="tag off">Disponible</span>'
        cls = ' class="now"' if i == actual else ''
        out.append(f'    <li{cls}><div class="n">{i}</div><div><b>{t} {tag}</b><small>{d}</small></div></li>')
    out.append('  </ol>')
    return '\n'.join(out)


def leccion(n, titulo, objetivo, cuerpo, resumen):
    return f'''<section class="step">
  <p class="k">Lección {n}</p>
  <h2>{titulo}</h2>
  <div class="obj"><b>Objetivo</b>{objetivo}</div>
{cuerpo}
  <div class="sum"><b>Para recordar.</b> {resumen}</div>
</section>
'''


def build(spec):
    n = spec['num']
    head_end = SRC.index('<main>')
    main_end = SRC.index('</main>')
    head = SRC[:head_end]
    tail = SRC[main_end:]
    head = head.replace('<title>Programa de Formación Ramar · Módulo 1</title>', f'<title>Programa de Formación Ramar · Módulo {n}</title>')
    head = head.replace('<span>Formación Ramar · Módulo 1</span>', f'<span>Formación Ramar · Módulo {n}</span>')

    secs = []
    secs.append(f'''<section class="step" id="s0">
  <div class="cover">
    <img src="LOGO" alt="Ramar · Bienestar para su fuerza laboral">
    <p class="k">Programa de Formación Ramar</p>
    <h1>{spec['portada']}</h1>
    <p>Módulo {n} · {spec['nombre']}</p>
  </div>
  <div class="who" id="whoBox"></div>
  <button class="btn ghost wide" id="resume" type="button" style="display:none"></button>
  <div class="letter">
    {spec['carta']}
    <div class="sig">Alfredo Desentis<span>Dirección General · Comedor Industrial Ramar</span></div>
  </div>
</section>
''')
    secs.append(f'''<section class="step">
  <p class="k">El programa</p>
  <h2>Tres módulos para un mejor servicio</h2>
  {mapa(n)}
  <h3>Cómo funciona este módulo</h3>
  <ul class="chk">
    <li>{len(spec['lecciones'])} lecciones cortas, cada una con su objetivo y un resumen.</li>
    <li>Un ejercicio de memoria para que no se olvide.</li>
    <li>Un repaso de diez preguntas. Se aprueba con ocho.</li>
    <li>Al final recibes tu constancia y registras tu capacitación con tu firma.</li>
  </ul>
</section>
''')
    for i, l in enumerate(spec['lecciones'], 1):
        secs.append(leccion(i, *l))
    slots = '\n'.join(f'  <div class="slot" data-i="{i}"><b>{lugar}</b><span></span></div>' for i, (lugar, _) in enumerate(spec['palacio']))
    secs.append(f'''<section class="step" id="s-rc">
  <p class="k">Ejercicio de memoria</p>
  <h2>{spec['rc_titulo']}</h2>
  <p>{spec['rc_instr']}</p>
{slots}
  <div class="chips" id="chips"></div>
  <p class="small" id="rch" style="margin-top:10px"></p>
</section>
''')
    commits = '\n'.join(f'    <div class="commit"><input type="checkbox" id="c{i}"><span>{c}</span></div>' for i, c in enumerate(spec['compromisos'], 1))
    secs.append(f'''<section class="step" id="s-quiz">
  <p class="k">Repaso</p>
  <h2 id="qt">Pregunta 1</h2>
  <p id="qq" style="font-weight:600;color:var(--ink)"></p>
  <div id="qo"></div>
  <div class="fb" id="qf"></div>
</section>

<section class="step" id="s-res">
  <p class="k">Resultado</p>
  <h2 id="rt"></h2>
  <div class="score" id="rs"></div>
  <p id="rm" class="small"></p>
  <button class="btn ghost wide" id="again" type="button">Repasar y volver a contestar</button>
  <div id="passBox">
    <label for="nm">Tu nombre completo</label>
    <input type="text" id="nm" autocomplete="name" placeholder="Nombre y apellidos">
    <label>Mis compromisos</label>
{commits}
    <p class="small" id="wah">Escribe tu nombre y marca los tres compromisos para recibir tu constancia.</p>
  </div>
</section>

<section class="step" id="s-cert">
  <div class="cert">
    <img src="LOGO" alt="Ramar">
    <div class="t">Constancia de capacitación</div>
    <p style="margin-top:10px">Se hace constar que</p>
    <div class="nm" id="cn"></div>
    <p>acreditó el <b>Módulo {n} · {spec['nombre']}</b> del Programa de Formación Ramar.</p>
    <div class="meta"><div><b id="cs"></b>Calificación</div><div><b id="cd"></b>Fecha</div><div><b id="cf"></b>Folio</div></div>
    <p class="small" style="margin-top:14px">Comedor Industrial Ramar · Bienestar para su fuerza laboral</p>
  </div>
  <div class="noprint">
    <p><b>Último paso:</b> registra tu capacitación con tu firma. Se abre una hoja para firmar; ahí solo firmas con el dedo y tocas "Enviar".</p>
    <a class="btn reg wide" id="reg" href="#" target="_blank" rel="noopener">Registrar mi capacitación con mi firma</a>
    <button class="btn ghost wide" id="print" type="button" style="flex:none">Guardar o imprimir mi constancia</button>
    <label>Para que no se te olvide</label>
    <p class="small" style="margin:0">{spec['repaso']}</p>
    <div class="spaced"><div><b>1</b>mañana</div><div><b>3</b>días</div><div><b>7</b>días</div><div><b>21</b>días</div></div>
  </div>
</section>
''')
    main = '<main>\n' + '\n'.join(secs)

    # script
    t = tail
    t = t.replace("var MODULO='Módulo 1 · Trato al comensal';", f"var MODULO='Módulo {n} · {spec['nombre']}';")
    q = 'var Q=' + json.dumps(spec['quiz'], ensure_ascii=False) + ';'
    t = re.sub(r'var Q=\[.*?\n\];', lambda m: q, t, flags=re.S)
    t = t.replace("var M=['Recibir','Servir','Resolver','Despedir'];", 'var M=' + json.dumps([m for _, m in spec['palacio']], ensure_ascii=False) + ';')
    t = t.replace('rcPos===4', 'rcPos===M.length')
    t = t.replace('ramar-m1-', f'ramar-m{n}-')
    t = t.replace("var folio='M1-'", f"var folio='M{n}-'")
    t = t.replace("compromisos:'Saludo y despido; trato igual a todos; quejas sin discutir · folio '", "compromisos:" + json.dumps(spec['compromisos_corto'] + ' · folio ', ensure_ascii=False))
    t = t.replace('¡Muy bien! Recorriste el comedor completo.', spec['rc_ok'])
    t = t.replace('Si te equivocas, no pasa nada: vuelve a recorrer el comedor en tu mente.', spec['rc_hint'])
    assert 'Módulo 1' not in t and 'ramar-m1' not in t, 'quedó algo del módulo 1'
    html = head + main + t
    html = html.replace('src="LOGO"', 'src="' + LOGO + '"').replace('ROSTER_JSON', json.dumps(ROSTER, ensure_ascii=False))
    (ROOT / spec['archivo']).write_text(html, encoding='utf-8')
    print('ok', spec['archivo'], len(html))


def ul(items):
    return '  <ul class="chk">\n' + '\n'.join(f'    <li>{x}</li>' for x in items) + '\n  </ul>'


def nota(t):
    return f'  <div class="note">{t}</div>'


def p(t):
    return f'  <p>{t}</p>'


def quotes(qs):
    return '\n'.join(f'  <div class="q">"{x}"</div>' for x in qs)


def why(items):
    return '  <ul class="why">\n' + '\n'.join(f'    <li><b>{a}</b><span>{b}</span></li>' for a, b in items) + '\n  </ul>'


def facts(items):
    return '  <div class="facts">\n' + '\n'.join(f'    <div class="fact"><b>{a}</b><small>{b}</small></div>' for a, b in items) + '\n  </div>'


def pasos(items):
    return '  <div class="steps4">\n' + '\n'.join(f'    <div><b>{a}</b><span>{b}</span></div>' for a, b in items) + '\n  </div>'


def palacio_html(intro, items, extra=''):
    lis = '\n'.join(f'    <li><span class="pl">Lugar {i} · {lugar}</span><b>{tema}</b><span>{img}</span></li>' for i, (lugar, tema, img) in enumerate(items, 1))
    return f'{p(intro)}\n  <ol class="palace">\n{lis}\n  </ol>\n{extra}'


def Q(q, o, a, f):
    return {'q': q, 'o': o, 'a': a, 'f': f}


# ---------------- MÓDULO 2 ----------------
pal2 = [
    ('El lavabo', 'Manos', 'Un lavabo que no deja pasar a nadie a la cocina hasta que se enjabona las manos y cuenta hasta veinte.'),
    ('La tarja', 'Utensilios', 'Un vaso gigante que se mira en un espejo antes de salir a la barra y regresa si tiene una sola mancha.'),
    ('El refrigerador', 'Frío y tapado', 'Un refrigerador con abrigo y bufanda, y cada recipiente adentro con su tapa puesta como sombrero.'),
    ('El bote de basura', 'Basura fuera', 'Un bote que camina solo hacia la salida en cuanto termina el servicio.'),
    ('Los rincones', 'Plagas', 'Detrás del refrigerador y el microondas, una cucaracha con lupa buscando migajas. Tú llegas primero con la escoba y la bitácora.'),
]
M2 = dict(
    num=2, archivo='modulo-2-higiene.html', nombre='Higiene y control de plagas', portada='Cocina limpia y segura',
    carta='<p>En el módulo anterior vimos que el trato también se come. Este módulo es sobre algo que el comensal no siempre ve, pero que siempre nota: la limpieza. Una cocina limpia protege la salud de quienes comen con nosotros, y también la nuestra.</p>',
    lecciones=[
        ('Por qué la higiene importa tanto', 'Entender qué está en juego cuando hablamos de limpieza y plagas.',
         why([
             ('La comida puede enfermar', 'Una mano sin lavar, un vaso mal lavado o un guisado que se quedó tibio pueden causar una infección en el estómago. Un solo error puede enfermar a muchas personas en un día.'),
             ('Una cucaracha se recuerda más que cien comidas buenas', 'Cuando un comensal ve una plaga, deja de confiar en todo lo que sale de la cocina, aunque la comida esté rica.'),
             ('La empresa cuida a su gente', 'Uno de los motivos por los que una empresa contrata un comedor es evitar que su personal se enferme. Si eso falla, falla lo más importante del servicio.'),
             ('Hay reglas oficiales', 'La Secretaría de Salud tiene una norma, la NOM-251, que dice cómo deben manejarse los alimentos. Lo que aprenderás aquí sigue esa norma.'),
         ]), 'La limpieza protege la salud de los comensales, su confianza en nosotros y nuestro trabajo.'),
        ('Lo que nos dijeron los comensales', 'Conocer cómo calificaron la limpieza en la encuesta.',
         facts([('7.0', 'Limpieza de utensilios'), ('7.2', 'Limpieza del comedor'), ('8.0', 'Meta en enero')]) + '\n' +
         quotes(['Los trastes en ocasiones están sucios, y nos ha tocado ver cucarachas.', 'Hemos visto plagas cerca del refri y el microondas.']) + '\n' +
         p('Son pocos comentarios, pero pesan mucho. Lo bueno es que casi todo lo que piden depende de hábitos que podemos cuidar todos los días.'),
         'Vasos limpios y cero plagas a la vista: eso es lo que más nos piden.'),
        ('Las manos y la presentación personal', 'Saber cuándo y cómo lavarse las manos, y cómo presentarse a trabajar.',
         '  <h3>Cómo lavarse las manos</h3>\n' + ul(['Agua y jabón, tallando palmas, dorso, entre los dedos y uñas.', 'Por lo menos veinte segundos: lo que tardas en contar despacio hasta veinte.', 'Secar con toalla de papel, no con el mandil ni con un trapo.']) +
         '\n  <h3>Cuándo lavarlas</h3>\n' + ul(['Al llegar y antes de empezar a cocinar o servir.', 'Después de ir al baño.', 'Después de tocar carne o pollo crudos, basura, dinero o el celular.', 'Después de toser, estornudar o tocarte la cara o el cabello.']) +
         '\n  <h3>Presentación</h3>\n' + ul(['Uniforme limpio, malla o cofia que cubra todo el cabello y cubrebocas.', 'Uñas cortas, limpias y sin esmalte; sin anillos, pulseras ni reloj.', 'Si tienes diarrea, vómito o fiebre, avisa a Mario antes de entrar a la cocina.']),
         'Manos lavadas veinte segundos, cada vez que cambias de tarea.'),
        ('Vasos, platos y utensilios', 'Lavar bien y revisar todo antes de que llegue a la barra.',
         pasos([('1. Lavar', 'Quitar restos y lavar con agua y jabón.'), ('2. Enjuagar', 'Con agua limpia, hasta que no quede jabón.'), ('3. Desinfectar', 'Con el desinfectante en la dilución indicada.'), ('4. Secar', 'Al aire, en escurridor limpio. No con trapo.')]) + '\n' +
         ul(['Antes de cada servicio, revisa vasos, platos y cubiertos a contraluz.', 'Si uno tiene mancha, grasa o está rayado, se aparta y se vuelve a lavar.', 'Los vasos se guardan boca abajo y los cubiertos sin tocar la parte que va a la boca.']) + '\n' +
         nota('Un comensal toma el vaso antes de probar la comida. <b>Ese vaso es la primera prueba de limpieza</b> que ve.'),
         'Lavar, enjuagar, desinfectar, secar al aire. Y revisar antes de servir.'),
        ('Alimentos seguros', 'Guardar, preparar y servir los alimentos sin riesgo.',
         facts([('7 °C', 'Refrigerado, máximo'), ('60 °C', 'Caliente, mínimo'), ('74 °C', 'Pollo y recalentado')]) + '\n' +
         ul(['Separar crudos y cocidos: tabla y cuchillo distintos, o lavarlos y desinfectarlos entre uno y otro.', 'Todo alimento tapado, en el refrigerador y en la barra.', 'Lo que se guarda lleva etiqueta con lo que es y la fecha.', 'Primero se usa lo que entró primero.', 'El pollo y todo lo que se recalienta debe llegar a 74 °C por dentro.', 'No se sirve comida preparada en días anteriores.']) + '\n' +
         nota('Entre 7 °C y 60 °C los microbios se multiplican rápido. <b>Lo frío, bien frío; lo caliente, bien caliente.</b>'),
         'Separado, tapado, etiquetado, y fuera del rango tibio.'),
        ('Basura y limpieza del comedor', 'Mantener limpio el comedor durante y después del servicio.',
         ul(['Botes de basura con tapa y bolsa. Se sacan al terminar cada servicio.', 'Limpiar mesas durante el servicio, no solo al final.', 'Barrer y trapear al terminar, incluyendo debajo de mesas y equipos.', 'Limpieza profunda todos los viernes: refrigerador, microondas, alacena y rincones.', 'El área alrededor del refrigerador y el microondas se limpia todos los días.']),
         'Basura fuera cada servicio y rincones limpios todos los días.'),
        ('Si aparece una plaga', 'Saber qué atrae a las plagas y qué hacer si se ve una.',
         '  <h3>Qué las atrae</h3>\n' + ul(['Restos de comida y migajas, sobre todo en rincones y detrás de equipos.', 'Agua estancada o fugas.', 'Basura destapada o que se queda de un día para otro.', 'Cajas de cartón guardadas en la cocina.']) +
         '\n  <h3>Si ves una</h3>\n' + pasos([('1. Anota', 'En la bitácora: fecha, hora y lugar.'), ('2. Avisa', 'A Mario el mismo día.'), ('3. Limpia', 'La zona donde apareció.'), ('4. No rocíes', 'Insecticida por tu cuenta cerca de la comida.')]) + '\n' +
         nota('Ramar fumiga cada mes. El día de la fumigación, <b>todos los alimentos y utensilios se guardan o se tapan</b> antes de que entre el fumigador.'),
         'Sin comida, agua ni basura a su alcance, la plaga no se queda. Y si aparece: anotar y avisar.'),
        ('Guárdalo en tu memoria: la cocina como mapa', 'Usar la técnica del mapa para no olvidar los cinco cuidados de higiene.',
         palacio_html('Igual que en el primer módulo, vamos a dejar cada cuidado en un lugar de la cocina que conoces de memoria, con una imagen exagerada.', pal2),
         'Lavabo, tarja, refrigerador, bote de basura, rincones.'),
    ],
    palacio=[(lugar, tema) for lugar, tema, _ in pal2],
    rc_titulo='Recorre la cocina sin ver', rc_instr='Toca los cuidados en el orden en que aparecen en la cocina, del lavabo a los rincones.',
    rc_ok='¡Muy bien! Recorriste la cocina completa.', rc_hint='Si te equivocas, no pasa nada: vuelve a recorrer la cocina en tu mente.',
    repaso='Repasa la cocina en tu mente y vuelve a abrir el curso en estos días:',
    compromisos=['Me lavo las manos al llegar y cada vez que cambio de tarea.', 'Reviso vasos, platos y cubiertos antes de cada servicio.', 'Si veo una plaga, la anoto en la bitácora y aviso a Mario el mismo día.'],
    compromisos_corto='Manos lavadas; utensilios revisados; plagas anotadas y avisadas',
    quiz=[
        Q('¿Cuánto tiempo, por lo menos, debes tallarte las manos con jabón?', ['Cinco segundos', 'Veinte segundos', 'No importa el tiempo si usas mucho jabón'], 1, 'Por lo menos veinte segundos: palmas, dorso, entre los dedos y uñas.'),
        Q('Acabas de tocar pollo crudo y vas a servir la ensalada. ¿Qué haces?', ['Me limpio en el mandil', 'Me lavo las manos con agua y jabón', 'Sigo, porque la ensalada va fría'], 1, 'Después de tocar crudos, siempre se lavan las manos antes de otra tarea.'),
        Q('Al revisar los vasos encuentras uno con una mancha. ¿Qué haces?', ['Lo pongo atrás para que salga al final', 'Lo aparto y lo vuelvo a lavar', 'Lo limpio con el trapo'], 1, 'El vaso es la primera prueba de limpieza que ve el comensal.'),
        Q('¿Cuál es el orden correcto para lavar utensilios?', ['Lavar, enjuagar, desinfectar y secar al aire', 'Enjuagar y secar con trapo', 'Desinfectar y luego lavar'], 0, 'Lavar, enjuagar, desinfectar, secar al aire en escurridor limpio.'),
        Q('¿A qué temperatura, como mínimo, debe mantenerse la comida caliente en la barra?', ['40 °C', '60 °C', 'No importa si se ve humeante'], 1, 'La comida caliente se mantiene a 60 °C o más.'),
        Q('Sobró guisado de ayer. ¿Qué hacemos?', ['Se sirve hoy si se ve bien', 'Se mezcla con el de hoy', 'No se sirve comida preparada en días anteriores'], 2, 'No se sirve comida de días anteriores.'),
        Q('Ves una cucaracha detrás del microondas. ¿Qué haces?', ['La mato y no digo nada para no alarmar', 'La anoto en la bitácora y aviso a Mario el mismo día', 'Rocío insecticida sobre la barra'], 1, 'Anotar, avisar, limpiar la zona y nunca rociar insecticida cerca de la comida.'),
        Q('¿Qué atrae más a las plagas?', ['La luz encendida', 'Restos de comida, agua y basura destapada', 'El ruido de la cocina'], 1, 'Sin comida, agua ni basura a su alcance, la plaga no se queda.'),
        Q('Amaneciste con diarrea y fiebre. ¿Qué haces?', ['Voy a trabajar como siempre', 'Aviso a Mario antes de entrar a la cocina', 'Trabajo con doble cubrebocas'], 1, 'Una persona enferma puede contagiar a través de la comida. Hay que avisar antes.'),
        Q('En el mapa de la cocina, ¿qué cuidado está en el refrigerador?', ['Manos', 'Frío y tapado', 'Plagas'], 1, 'Lavabo: manos. Tarja: utensilios. Refrigerador: frío y tapado. Bote: basura fuera. Rincones: plagas.'),
    ],
)

# ---------------- MÓDULO 3 ----------------
pal3 = [
    ('El reloj', 'Montaje a tiempo', 'Un reloj gigante sobre la barra que da la una en punto, y a esa hora todo ya está servido en la línea.'),
    ('La barra caliente', 'Temperatura', 'Cada olla con un termómetro enorme como chimenea, echando vapor.'),
    ('La báscula', 'Porción', 'Una báscula que habla y dice "ciento veinte" cada vez que le pones carne.'),
    ('El carrito de resurtido', 'Resurtir', 'Un carrito que corre solo a la cocina en cuanto un recipiente baja a la mitad.'),
    ('La charola del comensal', 'Presentación', 'Una charola con marco dorado, como un cuadro de museo: bordes limpios y todo en su lugar.'),
]
M3 = dict(
    num=3, archivo='modulo-3-linea.html', nombre='Línea, porciones y presentación', portada='Una línea a tiempo',
    carta='<p>Ya vimos el trato y la higiene. Este último módulo es sobre la línea: el momento en que todo nuestro trabajo llega a la charola del comensal. Servir a tiempo, con la porción completa, caliente y bien presentado es lo que hace que la comida luzca como debe.</p>',
    lecciones=[
        ('Por qué importa la línea', 'Entender el efecto que tiene la línea en la experiencia del comensal.',
         why([
             ('El tiempo de comida es corto', 'Cada minuto que el comensal pasa en la fila es un minuto menos de descanso. Una línea lenta se siente como mal servicio.'),
             ('La primera impresión es la charola', 'Antes de probar, el comensal ve su plato. Si se ve completo, ordenado y caliente, ya empezó a gustarle.'),
             ('Lo prometido se cumple', 'La empresa aprueba un menú cada semana. Si se sirve algo distinto o porciones más chicas, sienten que no se cumplió.'),
             ('Ya hacemos algo bien', 'El tiempo para servir salió con 8.1 en la encuesta. Este módulo es para mantenerlo y mejorar lo demás.'),
         ]), 'A tiempo, completo, caliente y como se prometió.'),
        ('Lo que nos dijeron los comensales', 'Conocer qué comentaron sobre la línea, las porciones y la comida servida.',
         facts([('8.1', 'Tiempo para servir'), ('7.0', 'Tamaño de las raciones'), ('6.9', 'Calidad de los alimentos')]) + '\n' +
         quotes(['Tarda mucho en empezar a la hora, y se hace la fila.', 'Está una sola persona sirviendo y a veces las otras dos no la apoyan.', 'Verificar que el menú que envían por correo sea el mismo que se sirve.', 'No siempre se ve fresca la ensalada, las tortillas se entregan frías.']),
         'Empezar puntual, servir en equipo y cumplir el menú y la porción.'),
        ('Montaje a tiempo', 'Tener todo listo para servir puntual a las 13:00.',
         p('La línea se monta con tiempo suficiente para revisarla con calma y abrir puntual a las 13:00.') + '\n' +
         ul(['Guisados, sopas, arroz, guarnición y frijoles en la barra caliente.', 'Ensalada y ensalada premium armadas el mismo día y en frío.', 'Aguas del día servidas en sus jarras.', 'Tortillas calientes y listas para entregar.', 'Vasos, platos, cubiertos y servilletas revisados y completos.', 'Menú del día a la vista de los comensales.']) + '\n' +
         nota('Si falta algo durante el montaje, <b>se avisa en ese momento</b>, no cuando ya hay fila.'),
         'Todo montado y revisado antes de la una, para servir puntual a las 13:00.'),
        ('Los roles en la línea', 'Trabajar en equipo para que la fila avance.',
         pasos([('Sirven', 'Dos personas sirven en la barra.'), ('Resurte', 'Una persona resurte desde la cocina.'), ('Se apoyan', 'Si se hace fila, quien esté libre ayuda a servir.'), ('Limpian', 'Cuando baja la gente, se limpian mesas.')]) + '\n' +
         ul(['Se resurte antes de que se acabe: cuando un recipiente baja a la mitad, ya se prepara el siguiente.', 'Nadie se queda solo en la barra en la hora de más gente.', 'Cada quien sabe su lugar antes de abrir la línea.']),
         'Dos sirven, una resurte, y todos se apoyan si hay fila.'),
        ('La porción completa', 'Servir la misma porción a todos, medida y no al cálculo.',
         facts([('120 g', 'Proteína cocida'), ('Báscula', 'Siempre, no al cálculo'), ('Igual', 'Para todos')]) + '\n' +
         ul(['La proteína se pesa en báscula: 120 gramos ya cocida, en guisados y en la ensalada premium.', 'Se usa siempre el mismo cucharón o medida para cada platillo.', 'La porción es igual para todos, sin importar el puesto ni la amistad.', 'Si ves que la comida no va a alcanzar, avisa a Mario antes de reducir porciones.']),
         'Ciento veinte gramos pesados, la misma medida para todos.'),
        ('Temperatura y frescura', 'Que lo caliente llegue caliente y lo frío llegue fresco.',
         ul(['Lo caliente se mantiene a 60 °C o más en la barra; se tapa cuando baja la fila.', 'Las tortillas se calientan en tandas durante el servicio, no todas al principio.', 'La ensalada se arma el mismo día y se mantiene en frío hasta servirla.', 'Las aguas se preparan el mismo día.', 'Si algo ya no se ve fresco, no se sirve: se cambia.']) + '\n' +
         nota('La misma comida sabe mejor caliente. <b>Una tortilla fría hace que todo el plato se sienta frío.</b>'),
         'Caliente a 60 °C o más, tortillas en tandas y ensalada del día.'),
        ('Presentación y menú prometido', 'Servir lo que dice el menú, bien presentado.',
         ul(['Lo que se sirve es lo que dice el menú enviado a la empresa. Si algo cambia, se avisa a Mario antes de las 12:00.', 'Cada platillo en su lugar en la charola, sin mezclar caldos con guisados.', 'Bordes de platos y charolas limpios: se limpian si se escurre algo.', 'Servir con cuidado, no dejar caer la comida desde arriba.', 'Ofrecer todo lo del día: sopas, guisados, guarnición, frijoles, ensalada, agua, postre y tortillas.']),
         'El menú prometido, bien acomodado y con bordes limpios.'),
        ('Guárdalo en tu memoria: la línea como mapa', 'Usar la técnica del mapa para no olvidar los cinco cuidados de la línea.',
         palacio_html('Ahora el mapa es la línea, desde el reloj de la pared hasta la charola que se lleva el comensal.', pal3),
         'Reloj, barra caliente, báscula, carrito, charola.'),
    ],
    palacio=[(lugar, tema) for lugar, tema, _ in pal3],
    rc_titulo='Recorre la línea sin ver', rc_instr='Toca los cuidados en el orden de la línea, del reloj a la charola.',
    rc_ok='¡Muy bien! Recorriste la línea completa.', rc_hint='Si te equivocas, no pasa nada: vuelve a recorrer la línea en tu mente.',
    repaso='Repasa la línea en tu mente y vuelve a abrir el curso en estos días:',
    compromisos=['Tengo la línea montada y revisada para servir puntual a las 13:00.', 'Peso la proteína y sirvo la misma porción a todos.', 'Sirvo lo que dice el menú, caliente y bien presentado.'],
    compromisos_corto='Línea a tiempo; porción pesada e igual; menú cumplido y caliente',
    quiz=[
        Q('¿Cuándo debe estar montada la línea?', ['Cuando ya llegaron los primeros comensales', 'Antes de la una, para servir puntual a las 13:00', 'Cuando se haga fila'], 1, 'Se monta con tiempo para revisar con calma y servir puntual a las 13:00.'),
        Q('¿Cuánto debe pesar la porción de proteína?', ['Lo que quepa en el cucharón', '120 gramos ya cocida', '200 gramos cruda'], 1, '120 gramos cocida, pesada en báscula, en guisados y en la ensalada premium.'),
        Q('En la hora de más gente, ¿cómo se reparten?', ['Una sirve y las demás preparan lo de mañana', 'Dos sirven y una resurte', 'Todas en la cocina'], 1, 'Dos sirven, una resurte, y si hay fila todos apoyan.'),
        Q('¿Cuándo se resurte un platillo?', ['Cuando ya se acabó', 'Cuando el recipiente baja a la mitad', 'Al final del servicio'], 1, 'Se resurte antes de que se acabe, para que nadie espere.'),
        Q('Hoy no llegó el ingrediente de un guisado del menú. ¿Qué haces?', ['Hago otro y no digo nada', 'Aviso a Mario antes de las 12:00', 'Lo quito del menú sin avisar'], 1, 'Lo que se sirve es lo del menú enviado. Si cambia algo, se avisa antes de las 12:00.'),
        Q('¿Cómo se manejan las tortillas?', ['Se calientan todas al principio', 'Se calientan en tandas durante el servicio', 'Se sirven a temperatura ambiente'], 1, 'En tandas, para que siempre lleguen calientes.'),
        Q('¿A qué temperatura, como mínimo, se mantiene la comida caliente en la barra?', ['60 °C', '30 °C', 'No importa'], 0, 'Lo caliente se mantiene a 60 °C o más.'),
        Q('Ves que la comida no va a alcanzar para todos. ¿Qué haces?', ['Sirvo porciones más chicas sin avisar', 'Aviso a Mario antes de reducir porciones', 'Cierro la línea antes'], 1, 'La porción no se reduce por cuenta propia: primero se avisa.'),
        Q('Se escurrió caldo en el borde de la charola. ¿Qué haces?', ['La entrego así, ya se secará', 'Limpio el borde antes de entregarla', 'La tiro'], 1, 'La charola es la primera impresión: bordes limpios.'),
        Q('En el mapa de la línea, ¿qué cuidado está en la báscula?', ['Temperatura', 'Porción', 'Montaje a tiempo'], 1, 'Reloj: montaje. Barra: temperatura. Báscula: porción. Carrito: resurtir. Charola: presentación.'),
    ],
)

if __name__ == '__main__':
    build(M2)
    build(M3)
