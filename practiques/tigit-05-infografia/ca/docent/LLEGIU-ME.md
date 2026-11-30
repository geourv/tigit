---
title: "Continuïtat i infografia territorial: LLEGIU-ME del professorat"
lang: ca
ref: tigit-practica-05-infografia-docent
content_status: draft
recipient: docent
subject: "Tècniques d'informació geogràfica i turística"
subject_code: "21224102"
---

La continuació connecta el treball de fonts, indicadors, gràfics i mapes amb una infografia DIN-A1 del territori assignat a cada equip. El resultat ha de conservar una cadena comprovable entre font, transformació, càlcul, representació i interpretació. No es planteja un projecte analític nou ni una substitució dels criteris de la guia docent.

Tarragonès–Vila-seca és el cas reservat a la demostració. Els llibres i projectes resolts permeten preparar l'explicació, però no són els paquets dels altres territoris. El professorat de teoria ajuda a justificar la pregunta, els indicadors i la lectura visual; el laboratori comprova aquestes decisions als fitxers i a les aplicacions.

El projecte es desenvolupa en equips de **3–4 persones**. La infografia es presenta i es lliura amb els fitxers font i un informe breu separat: contribucions de cada membre, decisions justificades, coordinació, canvis, dificultats i traça de fonts i transformacions. Aquest informe no introdueix pesos individuals ni una rúbrica diferent de la vigent.

La [guia docent URV 2026/27 de TIGIT, 21224102](https://guiadocent.urv.cat/docnet/guia_docent/index.php?centre=21&ensenyament=2122&assignatura=21224102&fitxa_apartat=61&any_academic=2026_27) situa l'oferta d'allotjament i els seus indicadors dins del projecte territorial. La síntesi ha de conservar aquesta entrada quan la pregunta tracti turisme: el cas de població i habitatge ensenya el procediment, però l'habitatge no principal no substitueix places o establiments. La distribució interna de punts d'aquesta activitat no modifica els pesos globals ni els requisits de superació de la guia.

# Conduir una primera comparació

La primera explicació pot seguir el pes de l'habitatge no principal des de la font fins a la composició. Amb la plantilla inicial, s'obre `tigit-01-preparacio-dades.xlsx` o la continuació pròpia i s'importen només les taules necessàries als `source_*` buits. Amb el llibre territorial, s'obren `Metadades` i `Fonts` i es reprèn la preparació, sense repetir descàrregues. Una fita pròpia vàlida es continua; no se substitueix per una solució del professorat.

1. Mostrar tres taules d'origen i els seus originals: municipis de la comarca a `source_codes`, habitatge municipal a `source_housing` i habitatge comarcal publicat. Al territorial, aquest darrer és `c_t30com202100`; a la plantilla es conserva la taula comarcal en un full nou identificat.
2. Completar `prepared_codes` i `prepared_housing`, mostrant la diferència entre codi textual, component numèric i absència amb estat. La primera aturada comprova tipus, claus i correspondència amb l'original, no només l'aparença de les cel·les.
3. Incorporar els components a `municipal` per clau i completar o crear `indicators_housing`. Calcular no principals / total × 100 i contrastar Vila-seca: `8.692 / 17.417 × 100 ≈ 49,9 %`. El contrast comarcal es manté separat.
4. Crear `charts_data` amb referències als resultats, construir unes barres a Calc i conservar-ne l'objecte editable. Després, seleccionar a `map_export` la clau, els components i l'indicador, i comprovar la unió i la coropleta a QGIS.
5. Exportar el gràfic i la composició cartogràfica en SVG o PDF vectorial, segons el filtre i la comprovació del resultat. Importar-los a Inkscape i preparar l'A1 sense deformar-los; després es revisen la lectura i el PDF.

És una demostració de continuïtat, no una nova llista d'obligatoris ni una exigència d'incloure gràfic i mapa redundants a la infografia. Els altres itineraris s'escullen per la pregunta i pels apartats ja comunicats al curs.

# Preparar les entrades de cada equip

La preparació comença amb els parells comarca–municipi comunicats al curs. Els paquets s'identifiquen pel territori i no necessiten incorporar dades personals ni identificadors d'equip nous. Les entrades repetides del mateix territori poden rebre el mateix ZIP; aquesta reutilització del material no fusiona els grups.

El projecte treballa amb estadística municipal i pertinença comarcal oficial. Picamoixons utilitza les dades del municipi de Valls, dins de l'Alt Camp; no s'hi inventa una observació municipal pròpia. Sitges correspon al Garraf. Tarragona, Salou i Vinyols i els Arcs tenen tres paquets separats: els dos primers, del Tarragonès, i el tercer, del Baix Camp.

| Recurs del paquet inicial | Comprovació abans de distribuir-lo |
| --- | --- |
| Plantilla buida o llibre propi de continuïtat | Territori, període, fonts, diccionari i estat de preparació explícits. Un resolt docent no es presenta com a plantilla de l'alumnat. |
| Codis i dades estadístiques | Llista completa de municipis de la comarca; unitat de fila, categories, períodes, tipus de clau, absències i condicions de reutilització. |
| Base espacial | Municipis i context del territori assignat, amb CRS, edició, llicència, codis i tots els auxiliars necessaris. |
| Lectura d'alumnat | Enunciat autònom, flux de continuïtat, fitxers que cal conservar i controls abans de compondre. |
| Inventari de fonts i materials | Productor, consulta o URL, selecció, data d'accés, període, fitxer i llicència; distinció entre original, preparació i resultat. |

Table: Selecció inicial per a l'alumnat, separada de la solució docent.

El ZIP inicial existent conté la plantilla XLSX i l'estructura de carpetes, no totes aquestes dades per a tots els equips. Quan l'alumnat ja té una fita pròpia vàlida, convé continuar-la en lloc de tornar a començar. Si falta un pas necessari, cal identificar la preparació del mateix territori que permet reprendre'l, sense inserir silenciosament dades del cas docent.

Els materials de professorat es conserven separats: lectura docent, originals de la demostració, llibres i projectes resolts, exportacions i controls. Les memòries cau, els registres tècnics, els perfils d'aplicació i els intents de prova no formen part dels paquets ordinaris d'alumnat.

Cada paquet inclou dades d'Idescat ja descarregades i capes Shapefile amb tots els auxiliars presents a l'original. Per a la descàrrega ICGC seleccionada, són `.shp`, `.shx`, `.dbf`, `.prj`, `.cpg`, `.sbn` i `.sbx`. Una URL no substitueix aquests fitxers fora de línia. El llibre editable conserva fonts i metadades, amb enllaços clicables a la pàgina oficial i a la descàrrega efectiva i amb la ruta local de cada recurs.

La selecció conserva els originals realment utilitzats: CSV i, quan aporten definicions o notes, JSON o JSON-stat i metadades oficials. Els JSON d'Idescat ja presents a `originals/idescat` són consultables, no una activitat de programació ni una nova descàrrega obligatòria. L'entrada llegible és `Fonts`; els logs, rebuts i JSON de control dels jobs no són fonts d'aula.

La citació ha de recollir l'origen declarat, la taula, l'àmbit, l'any, la unitat, la revisió i la URL i consulta reals registrades. En lloc de naixement, l'origen és «Idescat, a partir del Cens de població i habitatges de l'INE», amb dades seleccionades de 2021. L'actualització de 2026 no canvia aquest període, i la nota específica de 2011 de les metadades no s'ha de presentar com una limitació de 2021. A RFDB, cal mantenir 2021 i revisió estadística 2024, encara que l'actualització sigui de 2026.

Les dades comarcals publicades, les dades del municipi de referència i les taules amb tots els municipis de la comarca es mantenen en fulls i fitxers diferenciats. Cal registrar el nivell geogràfic, el període i la unitat de cada variable. No s'ha d'inserir un total comarcal dins de la taula municipal ni forçar-ne la coincidència amb sumes afectades per arrodoniments o delimitacions diferents.

El llibre d'entrada conserva els valors rebuts com a text, fonts i metadades; no és un llibre resolt només perquè es pugui obrir. Els fulls `Fonts`, `Metadades`, `Periodes` i `Cobertura` permeten localitzar originals, pàgines, descàrregues, anys, unitats i absències. Cal distingir aquesta preparació del llibre que l'alumnat ha transformat, recalculat i reobert amb l'aplicació escollida.

El muntatge ha de preservar `data/processed` i `data/raw/territory` dins de la mateixa arrel: els hipervincles del llibre són relatius a aquesta disposició. No es distribueix només l'XLSX en una carpeta diferent ni es reescriu el llibre d'entrada per compensar originals absents. Els paquets s'identifiquen pel territori; l'informe de contribucions no incorpora dades personals als seus manifests.

## Fer el pont entre les entrades i el llibre treballat

La demostració ha de començar amb una pregunta i una selecció petita, no recorrent els 67 fulls. No cal repetir descàrregues ja conservades. Cal distingir `m_`, municipi de referència; `mc_`, tots els municipis de la comarca; i `c_`, comarca publicada. `Indicadors` és un catàleg, no un càlcul resolt. La lectura d'alumnat concreta les categories i els fulls mínims.

El mateix mètode es pot aplicar a una font nova, sense que incorporar-la sigui un requisit. Si se'n selecciona una, cal formular què aporta a la pregunta, identificar definició i cobertura, conservar original i procedència, preparar la selecció i contrastar-ne el resultat. No s'exigeix afegir una taula ni treballar totes les 49 disponibles. El professorat comprova la justificació i la traça, no la complexitat del format o la quantitat de fitxers.

| Itinerari | Origen que cal mostrar | Preparació i control |
| --- | --- | --- |
| Habitatge | `mc_t30mun202100` i la còpia `source_housing`; `c_t30com202100` per al contrast comarcal | `prepared_housing` → `municipal` → `indicators_housing`; codi textual, total, principals i no principals numèrics |
| Oferta turística | Places: `mc_t6031mun202100`, `mc_t6036mun202100`, `mc_t6039mun202100`, `mc_t16721mun202100` i `mc_t16722mun202100` | Crear `prepared_tourism`; `Total` a les tres primeres i `Places` a les dues darreres, sense sumar-hi establiments |
| Naixement i nacionalitat | `mc_censph_293_296_mun_2021` i `mc_censph_5992_5987_mun_2021` | Crear `prepared_origin`; estranger i total de cada font, amb sexe total quan existeixi aquella dimensió |
| Economia | `mc_censph_270_20184_mun_2021`, `mc_censph_408_21491_mun_2021` i `mc_rfdbc_21181_25017_mun_2021` | Crear `prepared_economy`; activa/16+, serveis/ocupats de sectors i renda amb unitat explícita; conservar cobertura i arrodoniments |

Table: Selecció docent de taules, no una nova llista d'obligatoris.

Cal assajar una conversió visible d'habitatge amb les capçaleres del CSV seleccionat. A `prepared_housing`, `B` llegeix el codi de `source_housing.A`, `C` el nom de `source_housing.B`, `D` el total de `source_housing.G`, `E` els principals de `source_housing.C` i `F` els no principals de `source_housing.D`. Aquesta correspondència no es pot traslladar a una descàrrega amb una altra estructura sense revisar-ne els camps.

Amb funcions en anglès i arguments `;`, `F2` pot contenir `=IF(source_housing.D2="";NA();NUMBERVALUE(source_housing.D2;".";","))`. La convenció decimal es declara i s'adapta a cada font; els símbols d'absència es tracten amb estat abans de convertir. La primera fila de dades d'aquest CSV és Altafulla; el control de Vila-seca es busca amb `431711`. La pregunta és per què aplicar un format numèric no basta per obtenir `ISNUMBER=TRUE`.

A `indicators_housing`, totals a `D`, principals a `E` i no principals a `F` permeten calcular `G2` amb `=IF(AND(ISNUMBER(F2);ISNUMBER(D2);D2>0);F2/D2*100;NA())`. `charts_data` pot conservar codi a `A`, nom a `B` i percentatge a `C`: al Tarragonès, `B1:C23` és el rang de gràfic i `A1:C23` el bloc complet d'ordenació. `map_export` explicita el nom d'intercanvi `mun_code` per a la clau municipal. Cal adaptar els rangs al nombre de municipis, no transcriure els resultats d'una comarca a una altra.

Al filtre automàtic s'han de fixar conjuntament any, codi i categories. L'aturada següent comprova que cada component seleccionat és únic i que no s'han sumat totals i subtotals. Els components preparats passen a `municipal` per clau; els `indicators_*` conserven fórmules i denominadors, i `charts_data` i `map_export` en seleccionen resultats per a les representacions. Cal crear només els fulls necessaris i conservar la referència fins a la taula original, no copiar la mateixa posició de fila entre fonts.

La comparació de control és `8.692 / 17.417 × 100 ≈ 49,9 %` a Vila-seca i `66.105 / 169.179 × 100 ≈ 39,1 %` al Tarragonès publicat: uns `10,8 punts percentuals`. Cal fer explicar per què la comarca inclou el municipi, per què el valor reconstruït utilitza una relació de sumes i per què una cobertura econòmica parcial no permet presentar aquella suma com a total comarcal. Un gràfic o una mètrica només passa a la composició quan es pot reconstruir aquesta traça.

# Comprovar dades, indicadors i transferència

El cas de població i habitatge manté els sis indicadors ja treballats: pes de població jove, pes de població gran, índex d'envelliment, densitat, pes d'habitatge no principal i residents per habitatge principal. No s'han de canviar les definicions per adaptar-les a un títol de turisme. Les mètriques comarcals es calculen amb els components agregats i no amb mitjanes simples de percentatges.

Cal fer visibles les limitacions que continuen vigents. La demostració combina població i habitatge de 2021 amb una superfície publicada posteriorment i una edició cartogràfica diferent; la compatibilitat territorial s'ha de justificar abans d'acceptar densitats o comparacions. L'habitatge no principal no acredita oferta d'allotjament turístic.

L'oferta turística es treballa amb les taules d'Idescat de 2021: establiments i places hoteleres, càmpings, turisme rural, apartaments turístics i habitatges d'ús turístic. Aquestes taules agregades permeten conservar el mateix període que l'habitatge sense redistribuir camps personals del registre. Cal mantenir les definicions i les notes: les places inscrites no es poden interpretar com a ocupació o pernoctacions, i una xifra d'establiments pot coexistir amb places desconegudes.

Si s'utilitza addicionalment un registre amb una fila per establiment, s'ha d'agregar segons la unitat municipal abans d'una unió 1:1. No s'han d'eliminar duplicats legítims per obtenir una primera coincidència. Les taules d'establiments i les de places tampoc no s'han de sumar entre si com si fossin parts d'una mateixa magnitud.

La selecció també inclou lloc de naixement, nacionalitat i economia. Les dues primeres fonts són estocs de població, no fluxos migratoris. L'activitat econòmica treballa amb població de 16 anys o més, els sectors descriuen ocupació de residents i la renda conserva les seves unitats i revisió. No cal limitar la pregunta als sis indicadors inicials ni incorporar totes les variables a la composició.

La cobertura econòmica s'ha d'ensenyar com una propietat de la font. Al Tarragonès, Renau i Vespella de Gaià no apareixen a l'índex municipal de la sèrie d'activitat seleccionada; per als sectors i la renda també hi falten la Nou de Gaià i Salomó. Cal conservar les 22 geometries i marcar les absències, no inventar valors o distribuir-hi el total comarcal. `coverage_status` descriu aquella cobertura i `value_status`, l'estat de l'observació.

| Aturada | Evidència que cal examinar | Pregunta per a l'equip |
| --- | --- | --- |
| Territori i originals | Municipi de referència, comarca, codis, consulta i fitxers originals | Les dades són del territori assignat o només s'ha canviat el títol del cas docent? |
| Taula municipal | Files, claus úniques, coincidències, absències i totals | Com es detectaria un duplicat que una cerca retorna com si fos correcte? |
| Llibre recalculat | Fórmula, components, denominador, unitat i període | Es pot explicar d'on surt una mètrica de la infografia? |
| Transferència a QGIS | CSV/CSVT, camps d'unió i valors contrastats | La mateixa clau conserva el mateix valor al llibre i al mapa? |
| Còpia del projecte | Fonts locals, rutes relatives, capes, estils i composicions | Què faltaria si es lliurés només el QGZ? |

Table: Controls de continuïtat previs a la maquetació.

La unió es comprova amb recomptes i valors, no només amb una captura del diàleg. Cal conservar els municipis sense correspondència i distingir dades no disponibles de zeros observats. Quan canvien les dades o el territori, també s'han de revisar la classificació, les mides dels símbols, les etiquetes i l'extensió cartogràfica.

## Demostració de la unió: inicial i resolt

El punt de partida de classe és `tigit-04-dades-espacials.qgz`, amb la base i la taula separades i sense unió. La fita `checkpoints/unio.qgz` permet reprendre la configuració. El resolt és `tigit-05-integracio-sig.qgz`, amb la capa `municipal_joined` materialitzada; el paquet docent i el material inicial d'alumnat es distribueixen separadament.

Cal distingir també les taules: `municipal-indicators-tarragones-2021.csv` té `municipality`, `year` i `indicator_status`; la nova `mapa/municipal-tarragones.csv` té `municipality_name` i anys per font, com `housing_year`. Totes dues utilitzen `mun_code`. La preparació nova no acredita una unió ja executada ni ha de substituir silenciosament la taula del projecte anterior.

La clau de la geometria és `CODIMUNI`, de tipus textual i sis caràcters; la taula d'indicadors utilitza `mun_code`, declarat textual al CSVT. `CODICOMAR` és textual de dos caràcters. Vila-seca és `431711`, dins de la comarca `36`. Una clau com `081017`, corresponent a l'Hospitalet de Llobregat, permet explicar per què no es poden perdre els zeros inicials quan s'importen dades.

El control previ exigeix 22 files i 22 claus úniques als dos costats. Al full de càlcul, un recompte per clau precedeix la cerca exacta; una funció que retorna la primera coincidència no demostra cardinalitat 1:1. A QGIS es configura la unió esquerra amb `CODIMUNI` i `mun_code`, mantenint els no aparellats per poder diagnosticar-los.

La conducció del diàleg parteix del CSV amb el CSVT del mateix nom base a l'Explorador de QGIS; si s'utilitza text delimitat, cal seleccionar `Cap geometria` i comprovar els tipus. La base completa es filtra amb `"CODICOMAR" = '36'`. Sobre la capa municipal, `Propietats → Unions → +` permet escollir el CSV, el camp d'unió `mun_code` i el camp de destinació `CODIMUNI`. Cal seleccionar els components, el percentatge i el nom disponible —`municipality` o `municipality_name` segons la taula—, i declarar un prefix com `indic_` abans de `D'acord → Aplica`.

L'aturada es fa a la taula d'atributs, no al diàleg: recompte de 22 municipis, coincidències, absències i consulta `"CODIMUNI" = '431711'` amb `Selecciona per expressió`. Un nom unit nul indica manca de correspondència; un indicador nul amb nom unit present obliga a revisar dades i estat. El registre conserva el filtre, els dos camps, el prefix i els recomptes, sense amagar els municipis no aparellats.

El resultat de referència conserva 22 municipis, sense claus sense correspondència ni nuls introduïts als camps d'habitatge. Vila-seca conserva 17.417 habitatges totals i 8.692 no principals, equivalents al 49,9052649710053 %. Al conjunt municipal del Tarragonès, les sumes de control són 169.179 habitatges i 66.105 no principals; el percentatge de control es calcula com a relació de sumes, no com a mitjana dels percentatges municipals.

Aquests valors serveixen per contrastar la demostració retinguda, no per completar altres territoris. Una absència real o una revisió de font no s'ha de corregir a mà per reproduir-los. La revisió comprova també totes les files per codi, les claus de la dreta sense correspondència, els tipus, els denominadors i els recursos locals després de reobrir una còpia del projecte.

# Preparar els gràfics i el mapa de la demostració

La demostració reprèn el llibre docent i les taules d'entrada de Tarragonès–Vila-seca identificats en aquesta guia. La primera prova pot construir el gràfic des de `charts_data`; alternativament, els CSV petits següents permeten assajar representacions sense carregar totes les taules d'origen. Cal identificar-los com a preparacions facilitades, no com a càlculs fets per l'alumnat. Els noms de full s'assignen durant la importació i no acrediten l'existència d'un llibre amb gràfics resolts.

| Entrada | Full i rang amb capçalera | Operació i control |
| --- | --- | --- |
| `taules/habitatge.csv` | `habitatge!A1:B23` | Barres horitzontals ordenades dels 22 municipis. Percentatge no principal, any 2021; eix amb origen zero i escala `0–100`. |
| `taules/places-vila-seca.csv` | `places_vila_seca!A1:B6` | Barres de cinc tipus de places registrades, 2021. No sumar establiments i places ni amagar el zero de turisme rural. |
| `taules/origen.csv` | `origen!A1:C23` | Barres agrupades de percentatge nascut a l'estranger i percentatge de nacionalitat estrangera, 2021. No apilar ni interpretar com a flux migratori. |
| `mapa/municipal-tarragones.csv` i CSVT | 22 files municipals; `mun_code` | Transferir components i `housing_non_main_pct`, amb clau textual. El rang complet de consulta és `A1:AO23`; no és un rang de gràfic. |
| `taules/turisme-tots-municipis.csv` | 22 municipis, establiments i places de cinc tipus | Comparar Vila-seca amb qualsevol municipi de la comarca sense restringir la font a un sol cas. Les dades comarcals publicades romanen separades. |

Table: Entrades de dades de la demostració, separades dels productes gràfics.

Els originals, les etiquetes de categories i les URLs exactes es conserven amb les dades. Les fonts són Idescat: cens d'habitatges, taula 30; lloc de naixement, 293; nacionalitat, 5992; i allotjament turístic, taules 6031, 6036, 6039, 16721 i 16722 per a places. Les taules d'establiments són 6030, 6035, 6038, 16721 i 16722. Cada variable conserva el nivell, la unitat i l'any, encara que s'hagin descarregat els originals en una mateixa preparació.

| Control de Vila-seca, 2021 | Valor que cal contrastar |
| --- | --- |
| Població i grups d'edat | `22.781` persones; `4.155` de 0–14, `15.326` de 15–64 i `3.300` de 65 anys o més |
| Habitatge | `17.417` totals, `8.725` principals i `8.692` no principals; aproximadament `49,9 %` no principal |
| Lloc de naixement i nacionalitat | `4.260` persones nascudes a l'estranger i `3.625` de nacionalitat estrangera; cadascuna sobre el seu total publicat de `22.781` |
| Places registrades | Establiments hotelers `8.511`; càmpings `1.008`; rural `0`; apartaments `248`; habitatges d'ús turístic `6.611` |
| Ocupació segons la sèrie | `8.732` a activitat econòmica i `8.733` a sectors; la segona sèrie conserva l'arrodoniment estadístic |
| RFDB, revisió 2024 | `342.134` milers d'euros, `14.965` euros per habitant i índex `80,3`, Catalunya=100 |

Table: Valors de dades per comprovar la preparació; no acrediten una exportació gràfica.

Per preparar la demostració cal disposar d'una còpia docent amb alguns gràfics ja construïts i editables, a més de les taules d'entrada: les barres d'habitatge i les de places permeten revisar rangs, unitats i exportació. El llibre territorial original es conserva intacte i els gràfics es creen en una continuació de treball. Rebre els CSV no equival a rebre aquests objectes acabats.

La preparació cartogràfica necessita també un projecte relatiu amb la unió comprovada, la capa persistent amb atributs, la taula i una composició de coropletes amb llegenda i escala. Un resolt antic només es pot reutilitzar identificant-ne cas, període i fonts; una captura o una composició de base incompleta no substitueixen aquests materials.

La diferència d'una persona entre les dues sèries d'ocupació no s'ha de corregir perquè coincideixin. Tampoc s'ha de reconstruir la renda per habitant amb un denominador censal diferent del que utilitza aquella estadística. Les fórmules derivades han d'explicitar font, components, període i població de referència.

Les `8.511` places d'establiments hotelers són el camp `Total`, que inclou hostals i pensions; `Hotels. Total` en conté `8.473`. Aquest exemple permet comprovar per què la lectura de la capçalera precedeix una suma i per què no es poden sumar totals i components.

## Conducció a Calc o Excel

1. Utilitzar el rang propi ja preparat o importar un dels CSV de demostració en UTF-8, separador coma, amb les sèries com a nombres i les categories com a text. Cal mostrar la diferència entre un valor numèric i un nombre conservat com a text d'origen.
2. Contrastar les files i els valors de control. Els percentatges ja són `0–100`: cal evitar una segona multiplicació per cent.
3. Seleccionar el rang, executar `Insereix → Diagrama` i mostrar les opcions de capçaleres i sèries en columnes. Cal justificar barres simples o agrupades segons la relació de les variables, i comprovar l'ordre visible.
4. Ajustar eixos, unitats, any, etiquetes i llegenda. Desar el llibre amb l'objecte editable, sortir de l'edició interna i seleccionar el marc exterior del gràfic, no una barra o el rang de cel·les.
5. A Calc, situar la figura en un full dedicat o definir una àrea d'impressió acotada. Mostrar `Format → Àrees d'impressió → Defineix`, revisar l'estil de pàgina i la previsualització i executar `Fitxer → Exporta com a → Exporta com a PDF`. Si la selecció no aïlla la figura, utilitzar el full dedicat.
6. A Excel, mostrar `Disseny de gràfic → Mou el gràfic → Full nou` i exportar o desar com a PDF. A les opcions es publica el full actiu o la selecció, no el llibre complet; els noms poden variar segons la plataforma.
7. Desar a `outputs/figures`, obrir el PDF i contrastar figures, unitats, valors, etiquetes i mida. Importar-lo després a Inkscape per comprovar formes i textos.

La ruta comuna de la demostració és Calc o Excel → PDF de la figura → importació a Inkscape → màster SVG, conservant el gràfic editable al llibre. L'exportació SVG directa continua sent vàlida si la versió l'ofereix i el resultat es comprova. No cal exigir tots dos formats per duplicat ni passar per una captura o un document de text intermedi.

L'aturada de comprovació es fa després de la importació i abans de l'exportació. La pregunta no és si «el gràfic queda bé», sinó si cada barra representa la dada, la unitat i el període previstos. La prova final consisteix a modificar una dada en una còpia de treball, observar la dependència del gràfic i retornar a les dades correctes; no a redibuixar una barra a Inkscape.

## Conducció a QGIS

Cal mostrar la taula com a atributs sense geometria, amb `mun_code` textual, i comprovar la relació amb `CODIMUNI`. La base original completa es filtra per `CODICOMAR = '36'`; el filtre territorial no substitueix el control de claus. Les absències econòmiques no han d'eliminar municipis de la capa.

La guia d'alumnat distingeix la unió virtual de la capa persistent. Cal mostrar també `Join attributes by field value` (`native:joinattributestable`), amb claus úniques als dos costats, camps seleccionats i geometries sense correspondència conservades. El resultat es desa sense sobreescriure originals. Per a Shapefile, `Reestructura els camps` (`native:refactorfields`) permet fixar noms curts, tipus i precisió abans d'exportar.

El diccionari relaciona cada nom DBF amb el camp complet, full, fórmula, any, unitat i clau; per exemple, `hab_np_pct` amb `housing_non_main_pct`. La reobertura del `.shp` en un projecte buit comprova que els atributs són persistents, sense dependre de la unió del QGZ anterior. Es conserven tots els auxiliars produïts, sense exigir `.sbn` o `.sbx` si QGIS no els escriu. Aquesta base semipreparada no substitueix l'explicació i la comprovació del procediment per part de l'alumnat.

La primera simbolització es mostra a `Propietats → Simbologia`: desplegable `Graduat`, camp percentual efectiu —com `indic_housing_non_main_pct` amb aquell prefix—, rampa seqüencial, mètode i nombre de classes, `Classifica`, revisió d'intervals i recomptes i `Aplica`. Cinc classes són una prova condicionada a la distribució. Si els nuls queden invisibles, cal passar a `Basat en regles`, conservar els intervals i afegir `"indic_housing_non_main_pct" IS NULL` com a «Sense dades», comprovant que la resta de classes no canviï. L'alternativa controlada manté constants indicador, nombre de classes, paleta, extensió i mida mentre varia només el mètode.

1. Obrir el projecte temàtic i revisar els atributs i la classificació de `housing_non_main_pct`. Contrastar Vila-seca i altres municipis amb el llibre i el CSV.
2. Crear una composició d'impressió, afegir el mapa i definir-ne mida, extensió i escala a les propietats de l'element. Cal reservar espai suficient per a llegenda, barra d'escala i fonts.
3. Vincular la barra d'escala al mapa correcte i comprovar classes, absències, unitat, període estadístic i edició cartogràfica. Desar el QGZ amb les dades locals.
4. Des de la composició de coropletes, executar `Exporta com a PDF` i desar a `outputs/maps`. Revisar fonts, text o contorns i efectes; no rasteritzar tota la pàgina sense necessitat. Una captura del llenç no és aquesta exportació.
5. Obrir el PDF, contrastar-lo amb la composició i importar la pàgina pertinent a Inkscape. Llegenda, escala, classes, nuls, fonts i localitzador han de mantenir-se. L'SVG també és una transferència vàlida si es comprova; el projecte QGIS continua sent el màster cartogràfic.

La comprovació s'ha de tancar abans de maquetar. Si canvien classes, valors o geometries, la correcció es fa a QGIS i es repeteix l'exportació; no s'ajusta manualment l'SVG per dissimular una divergència.

# Conduir la selecció i la composició

Cada equip formula una pregunta, un resultat principal i una limitació. La demostració mostra com assignar una funció a les peces i com descartar-ne les redundants. Se seleccionen dues o tres peces visuals en total, inclosos els mapes; les mètriques de capçalera no amplien aquest recompte. Un localitzador integrat al mapa tampoc no és una peça independent.

La infografia en equip es prepara en DIN-A1 amb una de les dues plantilles buides: `infografia-a1-vertical.svg`, de `594 × 841 mm`, o `infografia-a1-horitzontal.svg`, de `841 × 594 mm`. La primera ordena les peces de dalt a baix; la segona situa el mapa al costat del gràfic i de la lectura. Cal comprovar la jerarquia i la mida dels textos amb contingut real, sense deformar les peces.

La plantilla original `infografia-a3.svg`, de `297 × 420 mm`, queda com a alternativa d'inici per al treball individual de segona convocatòria. No substitueix les A1 del treball en equip ni es reetiqueta com un altre format.

La demostració d'Inkscape ha de permetre reconèixer la pàgina, les unitats, les guies i les capes; importar una peça vectorial agrupada; conservar-ne la proporció; i comprovar els recursos abans de desar i reobrir. Una captura GUI pot explicar una decisió d'interfície, però no substitueix el màster SVG o el mapa i el gràfic originals.

1. A `Fitxer → Propietats del document` (`Maj+Ctrl+D`), comprovar `594 × 841 mm` en vertical o `841 × 594 mm` en horitzontal. Mostrar que ajustar la pàgina al dibuix no és escollir A1.
2. Revisar la retícula: marges de `30 mm` i separacions de `12 mm`, amb sis columnes de `79 mm` en vertical o dotze d'aproximadament `54,08 mm` en horitzontal. Les guies es precisen amb doble clic. A la vertical, un panell de tres columnes té `261 mm` d'amplada.
3. Separar capes de fons, mapes, gràfics, textos i auxiliars. El fons opac ha de ser un objecte real de l'SVG, no només el color del llenç. Cal bloquejar-lo.
4. Importar amb `Ctrl+I`, escollint objectes editables per a SVG quan aparegui l'opció, o pàgina i opcions de text per a PDF. Seleccionar amb `F1`, agrupar amb `Ctrl+G` si cal i anomenar el grup.
5. Tancar el cadenat de proporció i introduir només una dimensió, en mil·límetres. Cal moure mapa, llegenda i barra d'escala com una peça coherent.
6. Seleccionar blocs amb `Maj+clic` i obrir `Objecte → Alinea i distribueix` (`Maj+Ctrl+A`). Mostrar la diferència entre alinear respecte de la pàgina i respecte de la selecció. Per repartir mètriques, cal seleccionar valor, unitat i etiqueta de cadascuna com a grup.
7. Crear textos amb `T`, aplicar una jerarquia A1 i revisar-la a mida real. Es pot partir de `60–72 pt` al títol, `22–26 pt` al cos, `18–22 pt` a etiquetes i `16–18 pt` a fonts, ajustant espai i text segons la lectura.
8. Importar una imatge amb l'opció d'incrustació i explicar que continua sent ràster. Cal preservar l'original i comprovar la resolució a la mida d'ús.
9. Desar l'SVG i executar `Fitxer → Desa una còpia → PDF`, amb la pàgina com a àrea de sortida. Cal conservar les fonts quan sigui possible i revisar l'exportació en un altre visor: una pàgina A1, contingut complet i recursos correctes.

Una barra d'escala es pot redimensionar proporcionalment amb el mapa. Una escala numèrica no es pot conservar sense recalcular-la: un mapa `1:250.000` reduït al 50 % és `1:500.000`. Aquesta comprovació és especialment important quan una peça passa de la composició QGIS a una columna del pòster.

El professorat comprova el contingut abans de polir l'estil. Les correccions de valors, classes o geometries es fan a l'aplicació d'origen i es tornen a exportar. Inkscape organitza la comunicació, no es converteix en un segon llibre analític.

La demostració ha de distingir capa funcional, grup i objecte. Cal bloquejar el paper, seleccionar amb `F1` el grup importat i entrar-hi amb doble clic o seleccionar un component amb `Ctrl+clic`. Es comprova una etiqueta amb l'eina de text i es distingeixen text real, contorns i imatges.

Si cal desagrupar, es fa amb `Maj+Ctrl+G` només al nivell necessari i sobre una còpia de treball. Abans de reagrupar amb `Ctrl+G`, es contrasten retalls, màscares, llegenda, unitats i proporcions amb el PDF d'origen. Una adaptació de composició no autoritza a redibuixar valors: el gràfic es recalcula al llibre i el mapa es corregeix a QGIS.

## Preparació, temps i errors habituals

Com a estimació de planificació, es poden reservar `60–120 minuts` de preparació docent, `130–180 minuts` d'aula i `2–4 hores` de treball autònom. Se suposa que les fonts, els indicadors i el projecte temàtic ja estan disponibles i comprovats. La preparació cobreix obrir originals, contrastar valors, assajar importacions i revisar tipografies; l'aula, una exportació de gràfic, una de mapa i una composició inicial; el treball autònom, el territori propi, la prova de lectura i les correccions. No s'hi inclouen descàrregues problemàtiques, reconstrucció de dades o aprenentatge complet dels programes. Són estimacions, no temps mesurats amb alumnat ni terminis de Moodle.

| Error | Senyal i correcció |
| --- | --- |
| Percentatge multiplicat dues vegades | Una dada d'aproximadament `49,9 %` apareix com milers per cent. Cal revisar escala numèrica i format, no canviar l'indicador. |
| Totals i subtotals sumats | La categoria Catalunya se suma amb «mateixa comarca» i «altra comarca», o la població activa amb ocupada i desocupada. Cal llegir la jerarquia de categories de la font. |
| Absència convertida en zero | Un municipi sense publicació apareix amb una barra de zero. Cal conservar estat i cobertura i mostrar el cas sense dada. |
| Mapa o diagrama deformat | Una barra, un cercle o el contorn municipal canvia de proporció. Cal tornar a l'exportació original i escalar tot el grup amb el cadenat tancat. |
| SVG que només conté una captura | No es poden seleccionar els components i la imatge es pixela. Cal identificar el format real i exportar des del gràfic o la composició, no reanomenar el fitxer. |
| Imatge perduda en compartir | L'SVG depèn d'una ruta externa. Cal incrustar el recurs o lliurar-ne la dependència local relativa i comprovar-la. |
| PDF de mida equivocada | S'ha exportat el dibuix o la selecció. Cal escollir la pàgina i comprovar `594 × 841 mm` a les propietats del PDF. |

Table: Errors que justifiquen una aturada de comprovació.

La pregunta de tancament és si una altra persona pot seguir la font, el càlcul, el gràfic o mapa i la conclusió sense explicació oral. La mida, les capes i els menús són mitjans per fer possible aquesta lectura, no una finalitat independent.

# Preparar Moodle

La primera fita és una proposta inicial d'idees, només de control: pregunta, territori, fonts i indicadors previstos, esquema de la infografia i dubtes. No s'hi demana una infografia acabada, no té nota ni pes propis i no substitueix l'únic PDF prefinal complet de revisió.

La proximitat d'aquesta fita s'ha de considerar en preparar les sessions, però la data exacta i l'operativa s'estableixen a Moodle, no com un termini relatiu permanent dins del manual.

1. Identificar la Tasca de continuïtat o síntesi que correspongui al projecte i conservar els criteris i pesos vigents.
2. Copiar a Descripció l'enunciat autònom següent i concretar els apartats seleccionats, el format DIN-A1 i els fitxers que s'han de trametre.
3. Adjuntar la lectura d'alumnat i els materials inicials verificats per als territoris assignats, o indicar quina fita pròpia s'ha de reprendre.
4. Mantenir els resolts del cas docent en un espai de professorat; qualsevol exemple compartit ha d'identificar explícitament Tarragonès–Vila-seca.
5. Revisar els equips de 3–4 persones, dates, formats i límits a Moodle. Distingir la tramesa inicial de control, la revisió prefinal completa i el lliurament final amb l'informe d'equip, sense puntuar dues vegades la mateixa aportació.
6. Comprovar la vista d'estudiant: els adjunts s'han de poder descarregar i obrir amb les seves dependències, i l'enunciat no ha de pressuposar instruccions orals absents.

## Enunciat per copiar a la descripció

### Pregunta i punt de partida

Quin contrast territorial es pot explicar amb les dades del municipi i la comarca assignats, i quina evidència el sosté? El treball es fa en equips de 3–4 persones. Cada equip reprèn el llibre i el projecte QGIS propis, les fonts originals, els indicadors i les figures verificats. Tarragonès–Vila-seca és l'exemple de classe i no substitueix el territori assignat.

### Proposta inicial d'idees

La primera tramesa és només de control i no té nota ni pes propis. Conté la pregunta, el municipi i la comarca, les fonts i els indicadors previstos, un esquema de la infografia i els dubtes que cal resoldre; no ha de ser una infografia acabada. La data i el detall de tramesa consten a Moodle. Aquesta proposta no substitueix l'únic PDF prefinal complet destinat a la prova de lectura.

### Treball i controls

El professorat enumera els apartats seleccionats per al lliurament. El recorregut de continuïtat manté:

- **B1 · Dades i indicadors:** comprovar territori, fonts, períodes, claus, absències i totals; conservar la taula municipal i el diccionari.
- **B2 · Gràfics i mapes:** contrastar els indicadors al llibre i a QGIS i exportar les peces des d'aquells originals, amb unitats, llegendes i procedència.
- **B3 · Composició:** construir un màster SVG editable en DIN-A1, amb pregunta, mètriques, dues o tres peces visuals complementàries en total, interpretació, limitació i fonts.
- **B4 · Revisió:** generar un únic PDF prefinal complet, provar-ne la lectura amb una altra persona i registrar els canvis; verificar l'exportació final fora d'Inkscape. L'informe i la defensa oral expliquen què mostra cada peça, univers i any, decisió visual i limitació.

Si s'acota un pas necessari, cal indicar quina preparació identificada del mateix territori permetrà continuar. Els equips registren les contribucions i tots els membres han de poder explicar una font, una decisió i un control.

Es pot aplicar el mateix procediment a una font nova, però no és obligatori incorporar-ne una. Si s'incorpora, cal explicar què aporta, conservar-ne l'original i les metadades pertinents, registrar procedència, any, unitat i llicència i documentar selecció, transformacions i controls. No s'exigeix processar totes les taules disponibles ni programar per llegir els JSON.

La revisió crítica recupera una comparació controlada sobre les mateixes dades: es modifica només una decisió, com l'origen d'un eix o el mètode de classificació, i s'explica com canvia la lectura. L'informe, la prova de lectura i la defensa relacionen el resultat amb univers, any, denominador, decisió visual i limitació. No es demanen dues infografies finals ni una rúbrica nova; detectar una distorsió no demostra per si sol intenció fraudulenta.

### Ampliacions

Una aportació petita ben contrastada pot resoldre el bloc d'ampliacions; acumular fitxers no garanteix punts. Es proposen:

- **A1 · Lloc de naixement i nacionalitat:** comparar els dos percentatges al municipi i a tots els municipis de la comarca, amb els totals i l'any propis. Cal interpretar un contrast i explicar per què no són fluxos migratoris.
- **A2 · Intensitat de l'oferta turística:** comparar places absolutes d'una tipologia i places per `1.000 residents` del mateix període, conservant components i absències. Cal distingir magnitud, intensitat i ocupació efectiva; una densitat territorial exigeix superfície compatible.
- **A3 · Arquitectura alternativa:** provar una altra distribució de blocs amb les mateixes dades, peces i mida de pàgina, justificar què millora o empitjora i identificar l'esquema final sense multiplicar els màsters ni els PDF prefinals.

### Productes i documentació

Cal conservar el llibre canònic, el projecte QGIS, les dades i auxiliars redistribuïbles, les figures i els mapes utilitzats, el màster SVG, el PDF de revisió i el PDF final. El README relaciona cada mètrica i gràfic amb fitxer, full i rang, i cada mapa amb projecte, capa, camp i composició; també recull fonts, llicències, períodes, decisions, limitacions i contribucions de l'equip.

Cal presentar i lliurar la infografia amb un informe breu d'equip separat. L'informe identifica qui ha fet què, les decisions i la seva justificació, la coordinació, els canvis i les dificultats rellevants, i les fonts i transformacions que permeten reconstruir el procés. No introdueix pesos per persona ni substitueix els fitxers font editables.

El paquet final s'extreu en una carpeta nova i s'hi reobren llibre, projecte, SVG i PDF. La mida de la pàgina, els textos, les fonts, els colors, les proporcions i les dependències han de continuar sent correctes. No es tramet una col·lecció de captures en lloc dels fitxers editables.

### Criteris vigents

La distribució interna és **70 % treball bàsic, 20 % ampliacions i 10 % documentació**, amb màxims de `7`, `2` i `1` punts. El bàsic exigeix correcció, controls i traça dels apartats seleccionats. Una ampliació convertida en bàsica només es puntua al bàsic. La documentació valora claredat, organització, explicació, atribució i evidències llegibles, sense tornar a puntuar la mateixa correcció tècnica.

La documentació pot sumar sense ampliacions: bàsic i documentació complets poden arribar a `8/10`. Les ampliacions no substitueixen obligatoris. Aquesta distribució no altera els pesos globals ni els requisits de la guia docent i de la Tasca vigent.

# Revisió docent abans de distribuir

Cal obrir els materials d'alumnat des d'una còpia situada fora de la carpeta habitual de treball. S'hi comproven les fonts locals, les rutes relatives i la separació entre inicial i resolt. Les dades que no es puguin redistribuir s'han d'identificar, amb una via d'obtenció documentada; no s'afegeixen al paquet només perquè siguin accessibles al professorat.

La revisió del PDF es fa a la mida DIN-A1 i en un visor diferent d'Inkscape. La prova de lectura ha de recuperar la pregunta, el resultat, l'evidència i la limitació sense una explicació oral prèvia. Aquesta comprovació completa la revisió dels fitxers, però no elimina els límits conceptuals o temporals de les dades.

# Connectar la defensa amb el conjunt de l'assignatura

La presentació dels resultats ha de fer servir el vocabulari ja treballat per justificar decisions del projecte. C1 i la pràctica 01 aporten font, procedència, cobertura i absència; C2 i 02, indicador, numerador, denominador, percentatge i agregació; C3 i 03, variable, escala de mesura, marca i variable visual. C4–C5 i 04 relacionen geometria, atributs, CRS, claus, cardinalitat 1:1 i nuls; C6–C8 desenvolupen escala, extensió, llegenda, ordre cromàtic, normalització i classificació. C9 i 05 n'organitzen la síntesi amb jerarquia, retícula, contrast, agrupació i límits interpretatius.

La matriu «Conceptes del recorregut i evidència al projecte» de C9 serveix per preparar la discussió, no com a glossari per memoritzar. Les quatre preguntes comunes són què mostra cada peça; sobre quin univers, territori i any; quina decisió gràfica o cartogràfica en modifica la lectura; i quina limitació impedeix ampliar-ne la conclusió.

Cal demanar que s'assenyalin evidències concretes: una fórmula i el seu denominador, una clau textual i els recomptes de la unió, una classe amb els seus límits o una marca contrastada amb la taula. Restar percentatges dona punts percentuals; una mitjana simple no substitueix la relació de sumes de la comarca; lloc de naixement i nacionalitat són estocs, no fluxos; i una associació no demostra una causa.

La discussió crítica identifica eixos de barres truncats, 3D decoratiu, àrees de pictogrames mal escalades, zeros o nuls omesos, selecció de casos i denominadors inadequats. En cartografia, es comproven també recomptes absoluts presentats com a intensitats, colors, intervals, llegendes, escala i extensió que poden exagerar contrastos o amagar context. Detectar una distorsió no autoritza a atribuir una intenció fraudulenta.

El contrast modifica una sola decisió sobre les mateixes dades, com l'origen d'un eix o el mètode de classificació. Es pot recuperar l'auditoria de 03 o l'alternativa de 04/C8 i integrar-ne l'explicació a l'informe d'equip, la prova de lectura i la defensa oral. No es demanen dues infografies finals, una entrega addicional o una rúbrica nova.
