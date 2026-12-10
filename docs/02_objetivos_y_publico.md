# 2. Escenario, público objetivo, objetivo de comunicación y plan de desarrollo

## 2.1 Escenario hipotético

Con motivo del **Día Nacional de la Biodiversidad**, la CONABIO y un museo universitario de
historia natural lanzan la campaña digital **"SE BUSCA: los mamíferos que no ves"**. La campaña busca
acercar a jóvenes a las colecciones científicas y a la ciencia ciudadana. El panel se comparte
en redes sociales y se proyecta en una pantalla táctil a la entrada de la exposición.

## 2.2 Público objetivo

**Persona principal — "Daniela", 21 años, estudiante universitaria (no de biología).**

- Curiosa, usa el teléfono para todo, sigue cuentas de naturaleza en redes sociales.
- Conoce al jaguar y al ajolote, pero no sabe que la mayoría de los mamíferos de México son
  roedores y murciélagos.
- Tiene 3–5 minutos de atención; no lee tablas, sí explora si algo la sorprende.
- No conoce términos como "NOM-059", "endémico" o "ejemplar de colección".

**Público secundario:** docentes de bachillerato y visitantes del museo (público general adulto).

**Implicaciones de diseño**

| Rasgo del público | Decisión |
|-------------------|----------|
| Poco tiempo, mucho teléfono | Una sola página con desplazamiento vertical, capítulos cortos, CSS responsivo |
| No especialista | Cada capítulo es una **pregunta en lenguaje cotidiano**; un "dato clave" en una frase; glosario implícito (p. ej. "endémica = solo existe en México") |
| Joven, visual, redes sociales | Estética editorial oscura (tipo revista de naturaleza), tipografía con personalidad (*Fraunces*), recursos de juego: linterna, apuesta inicial, cartas coleccionables con rareza, carteles de "SE BUSCA" |
| Aprende explorando | Todo es tocable y la exploración se refleja en "Tu expedición" (chips) |
| Le importa lo cercano | «¿De dónde eres?» convierte el panel en la historia de su estado (fantasmas locales) |
| Se motiva con un reto | Misterio central: 75 especies sin registro desde antes de 1990, y la recompensa de ser quien las vuelva a encontrar |

## 2.3 Objetivo de comunicación

> **Que, después de 3 minutos, la persona sepa que México es un país megadiverso en mamíferos,
> que esa diversidad es sobre todo "invisible" (pequeña y nocturna), que una parte importante
> solo existe aquí y está en riesgo, y que lo que sabemos depende de que alguien salga a
> registrarlo, y que se lleve una forma concreta de participar.**

Objetivos específicos (medibles en una prueba con usuarios):

1. **Saber**: identificar a roedores y murciélagos como los grupos más diversos.
2. **Ubicar**: nombrar al menos un estado del sur con alta diversidad.
3. **Sentir**: reconocer que hay especies endémicas en riesgo ("si desaparecen de aquí,
   desaparecen del planeta").
4. **Hacer**: hacer clic en al menos un enlace del cierre (Naturalista / EncicloVida).

## 2.4 Estructura narrativa (storytelling)

Arco **contexto → conflicto → resolución** construido como un **misterio**, con el patrón
*martini glass*: primero una historia guiada (orden fijo de capítulos y textos) y después
exploración libre (filtros cruzados que reescriben los textos).

| Momento | Sección | Visual / mecánica | Rol narrativo |
|---------|---------|-------------------|---------------|
| Gancho | Encabezado | Linterna que revela siluetas ocultas · juego "¿cuántas especies crees?" · «¿De dónde eres?» | Curiosidad, compromiso (la persona apuesta) y personalización |
| Contexto 1 | 01 La pandilla invisible | Mosaicos de grupos con emoji, nº de especies y barra | Revelación: roedores y murciélagos son el 68 % |
| Contexto 2 | 02 Tu territorio | Cartograma hexagonal con 5 métricas | Identificación con el territorio propio |
| Conflicto | 03 La cuenta regresiva | *Waffle*: 1 cuadro = 1 especie, por categoría NOM-059; relleno = endémica | Magnitud del riesgo, imposible de ignorar al ver cada especie |
| Giro | 04 El cielo de las especies | Constelación: último registro × nº de registros; aparece la **zona fantasma** | El misterio: 75 especies llevan décadas sin verse |
| Pista | 05 ¿Quién los está buscando? | Barras por año y tipo de registro | Los museos dejaron de colectar; hoy el 91 % de los registros son de personas y cámaras |
| Resolución y llamado | 06 SE BUSCA | Carteles de los fantasmas de la selección + botón a Naturalista | "Tu foto puede ser la primera en décadas" |
| Detalle | Carta coleccionable | Rareza, atributos tipo juego, dónde y cuándo se registró | Del número a un "personaje" con nombre |

Buenas prácticas aplicadas: un mensaje por capítulo; títulos en forma de pregunta o frase
llamativa y un texto "dato clave" con la conclusión, **recalculado con la selección** (la
historia no se rompe al filtrar); contexto antes del detalle; tensión creciente; cierre con una
acción concreta y alcanzable.

## 2.5 Plan de desarrollo

| Fase | Actividades | Entregable |
|------|-------------|-----------|
| 1. Descubrimiento | Leer enunciado, descargar y perfilar el SQLite, identificar columnas útiles y problemas de calidad | Perfil de datos |
| 2. Definición | Escenario, público, objetivo de comunicación, guion narrativo, boceto de 5 capítulos | Este documento |
| 3. Datos | ETL reproducible SQLite → parquet; normalización de estados, años, NOM-059, endemismo | `etl/build_dataset.py`, `perfil_calidad.json` |
| 4. Diseño visual | Paleta (validada para daltonismo), tipografías, plantilla Plotly | `src/theme.py`, `assets/style.css` |
| 5. Construcción | Capa de datos, figuras, layout, callbacks de filtrado cruzado | `src/` |
| 6. Pruebas | Pruebas funcionales con navegador automatizado (clic en mapa, ranking, arrastre en línea de tiempo, chips, reinicio); revisión visual; verificación de cifras contra el perfil | Capturas de pantalla |
| 7. Despliegue | Repositorio en GitHub + Render (o HF Spaces) | URL pública |
| 8. Cierre | Memoria retrospectiva y guion de presentación | `04_memoria_proyecto.md`, `05_guion_presentacion.md` |
