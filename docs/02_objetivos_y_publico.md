 # 2. Escenario, público objetivo, objetivo de comunicación y plan de desarrollo

## 2.1 Escenario hipotético

Para darle sentido a la campaña, imaginé que por el **Día Nacional de la Biodiversidad**, la CONABIO y un museo universitario de historia natural lanzan **"SE BUSCA: los mamíferos que no ves"**. La idea es acercar a estudiantes a las colecciones científicas y a la ciencia ciudadana sin que se sienta como clase aburrida. En este escenario, el panel se comparte en redes y también se pensó para verse en el celular o en una pantalla táctil a la entrada de la exposición.

## 2.2 Público objetivo

**Persona principal — "Daniela", 21 años, estudiante universitaria (fuera del área biológica).**

- Tiene curiosidad, hace casi todo desde el teléfono y ve contenido de naturaleza en redes.
- Le suenan el jaguar o el ajolote, pero no ubica que la mayoría de los mamíferos en México son roedores y murciélagos.
- Si algo no la atrapa rápido, se sale; tiene unos 3–5 minutos de atención y prefiere tocar y curiosear antes que leer tablas largas.
- No tiene por qué saber qué es la "NOM-059", qué significa "endémico" o cómo funciona un "ejemplar de colección".

**Público secundario:** profes de bachillerato y gente que visita el museo en general.

**Cómo bajé eso al diseño**

| Qué pasa con este público | Qué decidí hacer en el panel |
|----------------------------|-----------------------------|
| Poco tiempo, mucho celular | Una sola vista continua con *scroll*, secciones cortas y CSS responsivo |
| No es especialista | Títulos en pregunta o frase directa, un "dato clave" corto por bloque y explicación natural en contexto (por ejemplo, aclarar que endémica significa que solo existe en México) |
| Le entra más lo visual y lúdico | Fondo oscuro tipo revista/museo, *Fraunces* para dar carácter y mecánicas de juego: linterna, apuesta inicial, cartas coleccionables con rareza y carteles de "SE BUSCA" |
| Aprende picándole y probando | Elementos interactivos y chips en "Tu expedición" para ver qué vas filtrando |
| Le llama más lo que le queda cerca | «¿De dónde eres?» enfoca la historia en su estado y muestra qué especies llevan tiempo sin registrarse ahí |
| Se engancha con un reto | El gancho de las 75 especies sin registro desde antes de 1990 y la idea de poder aportar un registro real |

## 2.3 Objetivo de comunicación

> **Que en unos 3 minutos de exploración, la persona capte que México tiene una diversidad enorme de mamíferos, que gran parte pasa desapercibida (chicos y nocturnos), que hay especies únicas de aquí en riesgo, que lo que sabemos depende de que se sigan registrando y que se quede con al menos una forma concreta de participar.**

Cosas puntuales que me gustaría ver si alguien lo prueba:

1. **Saber**: que ubique que roedores y murciélagos concentran buena parte de las especies.
2. **Ubicar**: que pueda mencionar al menos un estado del sur con mucha diversidad.
3. **Sentir**: que dimensione lo delicado de las especies endémicas en riesgo ("si se pierden aquí, se pierden en todo el mundo").
4. **Hacer**: que dé clic en alguno de los enlaces del final (Naturalista o EncicloVida).

## 2.4 Cómo armé la historia (*storytelling*)

Seguí una estructura clásica de **contexto → conflicto → resolución** planteada como misterio, con una lógica tipo *martini glass*: primero te va llevando por un orden pensado para contar la historia, y después puedes mover los filtros libremente y ver cómo se reacomodan los datos y textos.

| Parte del recorrido | Sección | Qué se ve / qué haces | Qué aporta a la historia |
|---------------------|---------|-----------------------|--------------------------|
| Gancho | Encabezado | Linterna sobre siluetas · minijuego de adivinar · «¿De dónde eres?» | Despierta curiosidad, te hace "apostar" y personaliza el punto de partida |
| Contexto 1 | 01 La pandilla invisible | Tarjetas/mosaicos por grupo con emoji, conteo y barra | Rompe el mito: roedores y murciélagos son cerca del 68 % |
| Contexto 2 | 02 Tu territorio | Cartograma hexagonal con 5 métricas | Conecta los datos con el estado que elijas |
| Conflicto | 03 La cuenta regresiva | *Waffle* (1 cuadro = 1 especie) por NOM-059 y marca de endémica | Hace visible cuántas especies están en riesgo o son únicas del país |
| Giro | 04 El cielo de las especies | Constelación (último registro vs. número de registros) con la **zona fantasma** | Destapa el problema: 75 especies sin registros recientes desde antes de 1990 |
| Pista | 05 ¿Quién los está buscando? | Barras por año y tipo de registro | Muestra el cambio en el tiempo: hoy gran parte de los registros (~91 %) vienen de ciencia ciudadana y cámaras, no solo de colectas clásicas |
| Cierre / llamado | 06 SE BUSCA | Carteles de especies sin registros recientes + enlace a Naturalista | Invita a participar: un registro nuevo puede ser clave después de décadas |
| Detalle | Carta coleccionable | Rareza, datos tipo carta, ubicación y fechas de registro | Pasa de números generales a ver una especie en particular |

Algunos criterios que intenté respetar al armarlo:
- Que cada sección tenga una idea central clara, sin saturar.
- Títulos que inviten a leer y un "dato clave" que se actualice según los filtros activos para que la historia siga teniendo sentido al filtrar.
- Ir de lo general a lo específico, subir un poco la tensión en la parte de los registros antiguos y cerrar con algo accionable.

## 2.5 Plan de desarrollo

Así dividí el trabajo para ir avanzando por partes sin perderme:

| Etapa | Qué hice | Qué salió de ahí |
|-------|----------|-----------------|
| 1. Exploración inicial | Revisar qué pedía el examen, abrir el SQLite, ver qué columnas tenía y qué fallos o huecos traía | Primer diagnóstico / perfil de datos |
| 2. Enfoque y guion | Definir el escenario, el público, el objetivo de comunicación y el orden de capítulos | Este documento |
| 3. Preparación de datos | Pasar de SQLite a parquet limpio; estandarizar estados, años, NOM-059 y endemismo | `etl/build_dataset.py`, `perfil_calidad.json` |
| 4. Estilo visual | Ajustar paleta (cuidando daltonismo), tipografías y base de gráficas en Plotly | `src/theme.py`, `assets/style.css` |
| 5. Código de la app | Armar carga de datos, gráficas, diseño de pantalla y *callbacks* con filtros cruzados | Carpeta `src/` |
| 6. Pruebas y revisión | Probar clics, filtros, arrastres, reinicio y vista móvil/escritorio; checar que los números cuadren con los datos base | Capturas y ajustes finales |
| 7. Publicación | Subir a GitHub y configurar despliegue en Render o Hugging Face Spaces | Enlace público funcionando |
| 8. Cierre | Escribir la memoria de lo que funcionó/costó trabajo y el guion para presentarlo | `04_memoria_proyecto.md`, `05_guion_presentacion.md` |
