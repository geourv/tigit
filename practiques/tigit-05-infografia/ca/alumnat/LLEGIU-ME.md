---
title: "Del projecte territorial a la infografia: LLEGIU-ME de l'alumnat"
lang: ca
ref: tigit-practica-05-infografia-alumnat
content_status: draft
recipient: alumnat
subject: "Tècniques d'informació geogràfica i turística"
subject_code: "21224102"
---

La infografia explica una pregunta sobre el municipi i la comarca assignats mitjançant dades, indicadors, gràfics, mapes i una interpretació breu. El primer pas és obrir el llibre propi i comprovar quina preparació conté. La composició a Inkscape arribarà després: cada resultat visible ha de conservar la font i el càlcul que el sostenen.

El projecte es treballa en equips de **3–4 persones**, amb el parell comarca–municipi comunicat pel professorat. Tarragonès–Vila-seca és la demostració docent, no el territori que han de reproduir tots els equips. Un projecte resolt d'aquell cas permet estudiar el procediment, però no substitueix les dades, les operacions ni les decisions del projecte propi.

La unitat estadística del projecte és el municipi i la comparació es fa dins de la comarca oficial a què pertany. Quan el lloc proposat és una entitat de població, cal distingir-lo del municipi: Picamoixons treballa amb les dades municipals de Valls, dins de l'Alt Camp, sense atribuir aquells valors exclusivament al nucli. Sitges pertany al Garraf. Tarragona i Salou es treballen amb el Tarragonès, mentre que Vinyols i els Arcs correspon al Baix Camp; no formen un àmbit estadístic conjunt.

>>>>> Aquesta continuació permet reunir els resultats del projecte en una infografia territorial editable i comprovable.
>>>>>
>>>>> - Preparar i contrastar les dades del territori assignat sense substituir-les pel cas docent.
>>>>> - Conservar el mateix indicador i la seva procedència al llibre, al gràfic i al mapa.
>>>>> - Seleccionar dues o tres peces visuals que responguin una pregunta comuna.
>>>>> - Compondre la síntesi en SVG i verificar el PDF DIN-A1 a la mida final.

# Proposta inicial d'idees

La primera tramesa és una **proposta inicial, només de control**: pregunta territorial, municipi i comarca, fonts i indicadors previstos, esquema dels blocs de la infografia i dubtes que cal resoldre. No és una infografia acabada i no té una nota ni un pes propis.

Aquesta proposta es distingeix de l'únic PDF prefinal complet, que es prepara més endavant per a la prova de lectura. La data exacta i el detall de cada tramesa es concreten a Moodle; l'esquema inicial no substitueix aquella revisió ni el lliurament final.

# Començar amb el material disponible

Amb la plantilla inicial, cal obrir `tigit-01-preparacio-dades.xlsx` o la continuació pròpia més avançada. Si els fulls `source_*` són buits, s'hi importen només les taules necessàries del territori, conservant els originals i completant `sources`. Amb el llibre territorial, cal obrir el fitxer facilitat per al territori assignat i consultar `Metadades` i `Fonts`: les dades ja incorporades no s'han de tornar a descarregar. En tots dos casos es continua un únic llibre; una fita pròpia vàlida no se substitueix pel cas docent.

## Primera comparació: habitatge municipal

Una primera prova permet seguir una dada fins a una peça de la infografia. La pregunta és quin pes té l'habitatge no principal als municipis de la comarca i com se situa el municipi de referència respecte del conjunt.

1. Consultar tres taules d'origen: codis municipals a `source_codes`, habitatge dels municipis a `source_housing` i habitatge comarcal publicat. Al llibre territorial, aquesta darrera és `c_t30com202100`; amb la plantilla es conserva la taula comarcal en un full nou identificat. Els originals i l'any es localitzen a `Fonts` o a `sources`.
2. Completar `prepared_codes` i `prepared_housing`: codi com a text, components com a nombres i absències amb estat. Incorporar les dades a `municipal` per clau única, no per ordre de fila. El procediment de conversió es desenvolupa a «Preparar els fulls de treball».
3. Completar o crear `indicators_housing` i calcular no principals / total × 100. La comprovació docent és `8.692 / 17.417 × 100 ≈ 49,9 %` a Vila-seca. La comarca es contrasta separadament amb els components publicats, no afegint-la a les files municipals.
4. Crear `charts_data` amb codi, nom i percentatge i construir unes barres a Calc. Preparar `map_export` amb la mateixa clau i els mateixos components per unir-los a la base municipal de QGIS.
5. Exportar el gràfic i la composició del mapa en SVG o PDF vectorial, segons el filtre disponible. Importar les peces a Inkscape, conservar-ne la proporció i preparar la pàgina A1. Els apartats següents concreten cada operació i la revisió del PDF.

Aquesta és una prova del procediment, no una ampliació dels apartats avaluats ni una obligació d'incloure dues representacions redundants al resultat final. La selecció de la infografia manté dues o tres peces complementàries en total.

# Punt de partida i materials del territori propi

Cal conservar una única carpeta de projecte, amb els originals a `data/raw`, el llibre i les taules preparades a `data/processed`, les dades i els projectes QGIS amb dependències locals, i les exportacions a `outputs`. El `README.md` identifica el municipi de referència, el codi, la comarca, el període i les contribucions de l'equip.

El [ZIP inicial de TIGIT](https://geourv.github.io/tigit/assets/downloads/tigit-01-preparacio-dades-student.zip) conté una plantilla de full de càlcul, dos README i l'estructura de carpetes. No conté les dades de totes les comarques ni un projecte resolt per a cada equip. Cal extreure'l completament i adaptar el territori indicat al full `project` abans d'incorporar dades.

| Entrada | Selecció i comprovació |
| --- | --- |
| [Codis de municipis i comarques d'Idescat](https://www.idescat.cat/codis/?id=50&n=9&lang=ca) | Identificar el municipi de referència i la llista completa de municipis de la comarca. Conservar el sistema de codis, la longitud i el tipus textual. |
| [Població per sexe i edat](https://www.idescat.cat/pub/?id=censph&n=10&lang=ca) | Seleccionar el territori i el període treballats. En la demostració s'utilitza 2021, sexe total i edats simples; es conserva el total publicat com a control. |
| [Habitatges per tipus](https://www.idescat.cat/pub/?id=censph&n=30&lang=ca) | Conservar les categories, les notes i el període del projecte; la demostració utilitza 2021. |
| [Superfície municipal](https://www.idescat.cat/pub/?id=inddt&n=396&lang=ca) | Registrar el període real de la superfície i comprovar la compatibilitat territorial abans d'utilitzar-la com a denominador. |
| Base geogràfica de l'ICGC | Disposar dels municipis de la comarca i del context necessari, amb edició, CRS, llicència i codis documentats. Un mapa visualitzat en un servei en línia no és per si sol una base local portable. |
| [Establiments i places d'allotjament turístic d'Idescat](https://www.idescat.cat/pub/?id=turall&lang=ca) | Treballar les taules de 2021 d'establiments hotelers, càmpings, turisme rural, apartaments i habitatges d'ús turístic. Establiments i places són magnituds diferents; cada taula conserva la seva unitat i les seves notes. |
| [Lloc de naixement](https://www.idescat.cat/pub/?id=censph&n=293&lang=ca) i [nacionalitat](https://www.idescat.cat/pub/?id=censph&n=5992&lang=ca) | Conservar les categories i el total de cada font. La demostració selecciona 2021; néixer a l'estranger i tenir nacionalitat estrangera no són la mateixa condició ni mesuren arribades durant l'any. |
| [Activitat econòmica de la població](https://www.idescat.cat/pub/?id=censph&n=270&lang=ca) i [ocupació per sectors](https://www.idescat.cat/pub/?id=censph&n=408&lang=ca) | Utilitzar l'any i la cobertura publicats. La primera font treballa amb població de 16 anys o més; els sectors descriuen ocupació de residents i poden estar arrodonits. |
| [Renda disponible bruta de les llars](https://www.idescat.cat/pub/?id=rfdbc&n=21181&lang=ca) | Diferenciar milers d'euros, euros per habitant i índex Catalunya=100, i conservar la revisió estadística. La selecció de la demostració és 2021, revisió 2024. |

Table: Entrades que cada equip ha de preparar i identificar abans de compondre.

Cada original s'ha de conservar sense correccions manuals. A `sources` cal registrar productor, URL, data d'accés, selecció territorial, període, format, fitxer i condicions de reutilització. Les transformacions es documenten als fulls de preparació i al diccionari, no substituint silenciosament l'original.

El paquet territorial ha de contenir els originals realment utilitzats, no només els enllaços. A més dels CSV, es conserven els JSON o JSON-stat i les metadades oficials que aporten definicions, categories o notes. Els originals d'Idescat ja rebuts no s'han de tornar a descarregar ni cal obrir tots els JSON per començar: la lectura s'inicia al full `Fonts`. Els JSON de control d'execucions i els logs no són fonts estadístiques d'aula.

El full de fonts diferencia la pàgina oficial de la descàrrega efectiva i identifica el fitxer local. Cal conservar organisme i origen declarat, conjunt o taula, àmbit, variable, unitat, període, revisió, URL, consulta real i llicència. Una citació llegible pot identificar «Idescat, a partir del Cens de població i habitatges de l'INE; Població. Per lloc de naixement. Municipis; 2021; persones», completada amb la URL i la consulta registrades a `Fonts`.

L'any de les dades no és la data d'actualització del fitxer. En aquell JSON, `YEAR` selecciona 2021 encara que `updated` sigui de 2026. Les notes s'apliquen al període i al concepte que indiquen: una nota específica de 2011 no es trasllada a 2021. La renda de 2021 amb revisió estadística 2024 tampoc no es converteix en renda de 2026 perquè les metadades s'hagin actualitzat aquell any.

El llibre d'entrada conté taules originals seleccionades i els fulls `Fonts`, `Metadades`, `Periodes` i `Cobertura`. Els valors rebuts es conserven com a text per evitar conversions silencioses. Disposar d'aquest llibre no significa que els indicadors, les fórmules o els gràfics ja estiguin resolts: cal preparar els valors numèrics i contrastar-los als fulls de treball.

Cal conservar també l'estructura de carpetes del llibre rebut: els enllaços locals de `data/processed` apunten a `data/raw/territory`. Copiar només l'XLSX a una carpeta diferent pot deixar els originals fora d'abast. El llibre i les dades es traslladen junts, mantenint les rutes relatives, sense reescriure l'entrada per reparar un paquet incomplet.

Les dades del municipi de referència, les files municipals de la seva comarca i les dades comarcals publicades es mantenen en taules i fulls diferenciats. Una fila comarcal no s'ha d'afegir com si fos un municipi ni repetir-se a cada fila municipal. Un total comarcal publicat pot diferir de la suma dels municipis per arrodoniments, confidencialitat o delimitació; cal documentar la diferència, no modificar les xifres perquè coincideixin.

Les fonts econòmiques no publiquen necessàriament dades de tots els municipis. `coverage_status` diferencia un territori publicat d'un territori fora de l'índex geogràfic de la font; `value_status` conserva l'estat de l'observació. Cal mantenir tots els municipis de la comparativa i mostrar les absències, sense substituir-les per zero o pel valor comarcal.

El Shapefile és un conjunt de fitxers amb el mateix nom base. La descàrrega ICGC utilitzada conserva `.shp`, `.shx`, `.dbf`, `.prj`, `.cpg`, `.sbn` i `.sbx`: cal mantenir-los junts. La base original conté Catalunya; la comarca es filtra per `CODICOMAR` i el municipi de referència per `CODIMUNI`, amb codis textuals contrastats. Un fitxer complet d'origen no és una extracció territorial ja preparada.

>>>> L'habitatge no principal no identifica directament habitatges d'ús turístic. Si la pregunta tracta oferta turística, cal utilitzar una font que la mesuri i conservar-ne la cobertura. Igualment, les places inscrites d'un registre no demostren ocupació, pernoctacions ni disponibilitat efectiva.

## Com incorporar una font nova

El mateix procediment es pot aplicar a una font nova si ajuda a respondre la pregunta. Incorporar-la és opcional: no cal afegir una taula per força ni processar totes les 49 taules disponibles. Si se'n tria una, cal justificar què aporta respecte de les dades ja utilitzades; no cal que tingui un format més complex.

1. Identificar la pregunta que ajudarà a respondre i comprovar productor, definició, territori, període, unitat i cobertura.
2. Conservar l'original i les metadades pertinents, i incorporar-ne la procedència a `Fonts` o a `sources`, amb el fitxer local i les condicions de reutilització.
3. Preparar només la selecció necessària en un full de treball: unitat de fila, camps, claus, categories, tipus numèrics i absències. Si es calcula un indicador, explicitar components i denominador.
4. Contrastar una mostra amb l'original i documentar com es relaciona amb la resta del projecte. Cal justificar la representació escollida i qualsevol límit de comparació.

## Preparar els fulls de treball

Si es rep el llibre territorial, no cal tornar a descarregar els originals que ja inclou ni emplenar els 67 fulls. Cal consultar `Fonts`, `Metadades`, `Periodes` i `Cobertura` i triar les taules de la pregunta. `m_` identifica el municipi de referència, `mc_` tots els municipis de la comarca i `c_` la comarca publicada. Per comparar municipis es treballa amb `mc_`, sense afegir-hi la fila comarcal. `Indicadors` és un catàleg de definicions, no un full amb resultats calculats.

| Pregunta | Origen mínim de 2021 i selecció | Preparació |
| --- | --- | --- |
| Pes de l'habitatge no principal | `mc_t30mun202100`, també a `source_housing`: principals, no principals i `Total habitatges familiars` | Completar `prepared_housing`, sense sumar total i components |
| Places per tipus | `mc_t6031mun202100`, `mc_t6036mun202100` i `mc_t6039mun202100`: `Total`; `mc_t16721mun202100` i `mc_t16722mun202100`: `Places` | Crear `prepared_tourism`, amb codi i una columna per tipus; `Establiments` es manté separat |
| Població i edats | `mc_poblacio_edat_municipis_2021`: `SEX=TOTAL`, `CONCEPT=POP`; total publicat i edats simples sense tornar a sumar `AGE=TOTAL` | Completar `prepared_population`; reagrupar 0–14, 15–64 i 65+, incloent `Y_GE100` |
| Naixement i nacionalitat | `mc_censph_293_296_mun_2021`: `PBIRTH=ESTR/TOTAL`; `mc_censph_5992_5987_mun_2021`: `NATION=ESTR/TOTAL`, `SEX=TOTAL`; totes dues amb `CONCEPT=POP` | Crear `prepared_origin`, amb numerador i total propis de cada font |
| Activitat i sectors | `mc_censph_270_20184_mun_2021`: `CONCEPT=POP_YGE16T`, `R_ECON_ACT=PO_ACTT/TOTAL`; `mc_censph_408_21491_mun_2021`: `CONCEPT=POP_EMP`, `SEC_ACTIV_G=G-U/TOTAL` | Crear `prepared_economy`: activa/16+ i serveis/ocupats de la sèrie sectorial |
| Renda | `mc_rfdbc_21181_25017_mun_2021`: `CONCEPT=GROSS_INCOME`; triar `VALUE_EK`, `PER_CAPITA_EUR` o `PER_CAPITA_INDEX` a `INDICATOR` | Conservar columnes i unitats separades a `prepared_economy`, revisió 2024 |

Table: Taules de consulta per escollir altres lectures. La barra entre categories indica dues seleccions, no un codi que s'hagi d'escriure al filtre.

1. Desar una continuació de treball del mateix territori. Al full original, activar `Dades → Filtre automàtic` sobre el bloc complet amb capçalera i fixar any, codi i categories. Cada component ha de correspondre a una observació única.
2. Completar els fulls `prepared_*` existents o crear només els necessaris amb el botó `+` de les pestanyes. Els codis continuen com a text; els components es converteixen en columnes numèriques noves, amb any, estat i referència a l'origen.
3. Per al CSV d'habitatge seleccionat, `A` és `Codi`, `B` és `Nom`, `C` són principals, `D` no principals i `G` és `Total habitatges familiars`. A `prepared_housing`, `B` llegeix el codi de `source_housing.A`, `C` el nom de `source_housing.B`, `D` el total de `source_housing.G`, `E` els principals de `source_housing.C` i `F` els no principals de `source_housing.D`. Si una altra descàrrega té capçaleres diferents, cal correspondre els camps abans de copiar fórmules.
4. Amb funcions de Calc en anglès i arguments separats per `;`, `prepared_housing.F2` pot contenir `=IF(source_housing.D2="";NA();NUMBERVALUE(source_housing.D2;".";","))`. El punt decimal i la coma de grup són explícits; cal adaptar-los si la font utilitza una altra convenció. Els símbols d'absència es documenten abans de convertir, mai com a zeros.
5. Comprovar `ISTEXT(B2)`, `ISNUMBER(D2)` i `ISNUMBER(F2)` al full preparat, i contrastar diverses files amb l'original. Canviar només el format no transforma text en nombre. La fila 2 d'aquest CSV correspon a Altafulla; Vila-seca es localitza pel codi `431711`. En taules llargues, cada component es busca per codi, any i categoria amb una coincidència única: «estranger» i «total» són dues observacions diferents.
6. Incorporar els components a `municipal` per clau única. Per al càlcul d'habitatge, `indicators_housing` conserva totals a `D`, principals a `E`, no principals a `F` i percentatge a `G`. A `G2`, `=IF(AND(ISNUMBER(F2);ISNUMBER(D2);D2>0);F2/D2*100;NA())` evita calcular amb components absents o denominador no positiu. El resultat es desa sobre `100`, amb format numèric, no amb un format percentual que el torni a multiplicar.
7. Crear `charts_data` amb referències als resultats: per exemple, codi a `A`, nom a `B` i percentatge a `C`. A la demostració de 22 municipis, `B1:C23` alimenta el gràfic i `A1:C23` és el bloc complet que s'ordena amb `Dades → Ordena`. `map_export` selecciona del mateix llibre la clau, anomenada `mun_code` per a la transferència, els components i l'indicador, sense totals comarcals. Les altres comarques adapten el nombre de files.

La comprovació municipal–comarcal es fa per separat. Vila-seca té `8.692 / 17.417 × 100 ≈ 49,9 %` d'habitatge no principal. A `c_t30com202100`, el Tarragonès publica `66.105 / 169.179 × 100 ≈ 39,1 %`: uns `10,8 punts percentuals` menys. La comarca inclou Vila-seca. Cal contrastar aquest resultat amb la relació de sumes dels municipis, no amb una mitjana simple de percentatges, i conservar qualsevol discrepància de font. Una suma econòmica amb municipis absents no és el total de tota la comarca.

Els fulls nous no s'han de donar per calculats perquè ja tinguin nom o capçaleres. El registre final ha d'indicar full i camp d'origen, preparació, fórmula i rang del gràfic o camp del mapa.

# Comprovar el llibre abans d'exportar

La taula municipal ha de conservar una fila per municipi de la comarca. Els codis es tracten com a text, inclosos els zeros inicials. Cal comprovar que tots els municipis esperats hi són i que cap clau apareix duplicada; tenir el nombre de files correcte no demostra per si sol que les claus siguin correctes.

Les taules es relacionen per codi, mai per ordre de fila. Abans d'acceptar una cerca exacta o una unió, cal comptar les coincidències i les absències i revisar les claus repetides. Una funció que retorna la primera coincidència no resol un duplicat. Els buits i les dades no disponibles no s'han de convertir automàticament en zero.

El llibre treballat a la pràctica d'indicadors ofereix aquestes lectures. La selecció per a la infografia depèn de la pregunta i dels apartats comunicats pel professorat, no de la necessitat de mostrar tots els càlculs.

| Indicador treballat | Càlcul i límit de lectura |
| --- | --- |
| Pes de la població de 0–14 anys | Població de 0–14 dividida pel total i multiplicada per 100. |
| Pes de la població de 65 anys o més | Població de 65+ dividida pel total i multiplicada per 100. |
| Índex d'envelliment | Població de 65+ dividida per la de 0–14 i multiplicada per 100; cal un denominador positiu. |
| Densitat de població | Població dividida per la superfície en km²; exigeix justificar la compatibilitat de dates i límits territorials. |
| Pes de l'habitatge no principal | Habitatges no principals dividits pel total d'habitatges i multiplicats per 100; no mesura directament habitatge turístic. |
| Residents per habitatge principal | Població dividida pels habitatges principals; no és la grandària oficial de la llar. |

Table: Indicadors de continuïtat del llibre de població i habitatge.

Aquestes sis definicions es conserven, però no són un límit al nombre de dades útils. Es poden calcular percentatges de població nascuda a l'estranger o de nacionalitat estrangera amb els totals propis de cada font; no s'han de sumar entre si ni interpretar-los com a flux migratori. La taxa d'activitat sobre població de 16 anys o més i el pes dels serveis entre la població ocupada necessiten denominadors diferents.

Quan la pregunta tracti l'oferta turística, cal utilitzar establiments o places. Les places d'una tipologia per `1.000 residents` requereixen població i oferta del mateix període i territori; la composició de l'oferta necessita categories compatibles i cobertura coneguda. Una densitat de places per km² també exigeix justificar la superfície emprada. Ni aquests indicadors ni els sis anteriors es poden acceptar només perquè la fórmula retorna un nombre.

Cal comprovar fórmules, denominadors, unitats i valors després de recalcular i reobrir el llibre. Els resums comarcals es reconstrueixen a partir dels components: un percentatge comarcal és una relació entre sumes, no la mitjana simple dels percentatges municipals.

Les advertències temporals es conserven. En la demostració, la superfície publicada el 2025 no s'ha de reetiquetar com si fos de 2021; la densitat continua condicionada a la justificació corresponent. Una fórmula aritmèticament correcta no elimina aquesta limitació.

# Conservar la dada al gràfic i al mapa

El gràfic s'ha de construir des dels rangs del llibre verificat. Cal comprovar categories, ordre, eixos, unitat i període, i conservar l'objecte editable al llibre. L'exportació vectorial no substitueix la taula que permet revisar-ne els valors.

## Crear el gràfic i transferir-lo en PDF

La primera prova utilitza el rang propi de `charts_data`. Si el professorat facilita taules petites per assajar la construcció del gràfic, cal identificar-les com a preparacions rebudes, no com a càlculs fets per l'equip. En la demostració, `taules/habitatge.csv` s'importa a `habitatge!A1:B23`; `taules/places-vila-seca.csv`, a `places_vila_seca!A1:B6`; i `taules/origen.csv`, a `origen!A1:C23`. Són tres lectures possibles, no tres gràfics obligatoris.

1. Si s'utilitza un CSV, importar-lo en UTF-8, amb separador coma i configuració numèrica que reconegui el punt decimal. Si el rang propi ja està preparat al llibre, no cal reimportar-lo. Les categories són text i les sèries, nombres. Els percentatges d'aquests CSV ja són valors de `0–100`; no s'hi ha d'aplicar un format que els multipliqui de nou per cent.
2. Seleccionar dades i capçaleres, i executar `Insereix → Diagrama`. Cal comprovar la primera fila com a etiqueta de sèrie, la primera columna com a categoria i les sèries en columnes.
3. Escollir barres horitzontals simples per a habitatge o places. Per comparar lloc de naixement i nacionalitat, utilitzar barres agrupades, no apilades. Cal revisar ordre, origen zero dels eixos, unitat, any i tractament dels buits.
4. Desar el llibre amb el gràfic editable, sortir de l'edició del diagrama i seleccionar-ne el marc exterior. No s'ha de confondre la selecció del gràfic amb una barra interna o amb el rang de cel·les.
5. A Calc, situar el gràfic en un full dedicat o definir una àrea d'impressió acotada amb `Format → Àrees d'impressió → Defineix`. Revisar `Format → Estil de pàgina` i la previsualització. Executar `Fitxer → Exporta com a → Exporta com a PDF`, limitant la sortida al full o a la selecció pertinents.
6. A Excel, utilitzar `Disseny de gràfic → Mou el gràfic → Full nou` i exportar amb `Fitxer → Exporta → Crea un document PDF/XPS`, o desar com a PDF. A les opcions s'escull el full actiu o la selecció, no tot el llibre. Els noms varien segons la plataforma.
7. Desar el PDF a `outputs/figures`, obrir-lo i contrastar-lo amb el llibre: una figura completa, sense cel·les alienes, valors o etiquetes tallats. Al README s'anoten llibre, full, rang i format; la comprovació de text i formes es completa en importar-lo a Inkscape.

Si la selecció de Calc no aïlla només el gràfic, cal utilitzar el full dedicat i revisar-ne l'àrea d'impressió. Si es treballa en ODS, s'identifica com a màster i es distingeix de l'XLSX original o d'intercanvi, sense mantenir dos càlculs divergents.

Les places de Vila-seca de 2021 són `8.511` hoteleres, `1.008` de càmping, `0` de turisme rural, `248` d'apartaments i `6.611` d'habitatges d'ús turístic. El zero de turisme rural és una dada observada, no una absència. Canviar l'extensió d'un PNG a SVG no produeix un gràfic vectorial.

La ruta de la demostració és gràfic editable → PDF vectorial → importació a Inkscape → màster SVG. L'exportació directa SVG també és vàlida si la versió l'ofereix i es comprova el resultat. Cal escollir una transferència, no generar formats duplicats sense necessitat; el gràfic vinculat a les dades es conserva al llibre.

## Unió de classe: Tarragonès–Vila-seca

La taula de transferència a QGIS conserva el codi municipal textual, els components i els indicadors seleccionats. La demostració anterior parteix de `tigit-04-dades-espacials.qgz`, sense unió, i `municipal-indicators-tarragones-2021.csv`, amb el seu CSVT. El projecte `tigit-05-integracio-sig.qgz` és el resultat docent, no el punt de partida.

La taula antiga utilitza `municipality`, `year` i `indicator_status`. La nova preparació `mapa/municipal-tarragones.csv` utilitza `municipality_name` i anys separats per font, com `housing_year`. Cal escollir una taula identificada i consultar-ne la capçalera; no demanar a una els camps de l'altra ni presentar la nova com si ja estigués unida al projecte.

La base municipal i la taula tenen cadascuna 22 codis diferents. La relació prevista és **1:1**: un municipi de la base correspon a una fila de la taula. La geometria utilitza `CODIMUNI`, de sis caràcters, i tots dos CSV utilitzen `mun_code`, també textual. Vila-seca és `431711` i la comarca és `36`. Els noms ajuden a interpretar, però no són la clau d'unió.

Al full de càlcul es compten les aparicions de cada clau abans d'acceptar una cerca exacta: zero és absència i més d'una exigeix revisar la unitat de fila o els duplicats. A QGIS es conserva tota la base amb una unió esquerra, sense descartar els municipis no aparellats.

1. Afegir el CSV amb el CSVT del mateix nom base des de l'Explorador de QGIS. Si s'utilitza text delimitat, triar `Cap geometria` i revisar els tipus. Cal confirmar `mun_code` textual i els indicadors numèrics.
2. Si la base encara conté Catalunya, fer clic dret a la capa municipal i obrir `Filtre…`; per a la demostració, aplicar `"CODICOMAR" = '36'`. Han de quedar els 22 municipis, no només Vila-seca.
3. Obrir `Propietats → Unions → +` de la capa municipal. Escollir el CSV com a capa d'unió, `mun_code` com a camp d'unió i `CODIMUNI` com a camp de destinació.
4. Seleccionar el nom disponible —`municipality` a la taula antiga o `municipality_name` a la nova—, `housing_total`, `housing_non_main` i `housing_non_main_pct`. Definir, per exemple, el prefix `indic_` i acceptar amb `D'acord → Aplica`.
5. Obrir els atributs i utilitzar `Selecciona per expressió` amb `"CODIMUNI" = '431711'`. Vila-seca ha de conservar `17.417` totals i `8.692` no principals. Un nom unit nul indica manca de correspondència; un indicador nul amb nom present exigeix revisar els components i el seu estat a la font.

La comprovació final relaciona coincidències i absències amb les 22 files de la base, identifica separadament claus de la taula sense correspondència i contrasta altres municipis per codi. Els nuls no es converteixen en zero. Després es desa el projecte amb les dades locals i es reobre una còpia en una altra carpeta: un QGZ aïllat no incorpora automàticament les capes, les taules o les tipografies.

La coropleta necessita un indicador relatiu, classes i llegenda. A `Propietats → Simbologia`, cal escollir `Graduat` i seleccionar el camp percentual efectiu, com `indic_housing_non_main_pct` amb aquell prefix. Després es trien rampa seqüencial, mètode i nombre de classes, es prem `Classifica`, es revisen intervals i recomptes i es prem `Aplica`. Cinc classes poden ser una prova inicial, no una obligació independent de les dades.

Si hi ha nuls i l'estil els deixa invisibles, cal passar a `Basat en regles`, conservar els intervals i afegir `"indic_housing_non_main_pct" IS NULL` amb símbol gris i etiqueta «Sense dades». Cal comprovar que la resta de classes es mantingui. Els símbols proporcionals, en canvi, representen una magnitud amb escala de mida explícita. Canviar de territori obliga a revisar valors, classificació, etiquetes i extensió.

Si un valor no coincideix, la correcció es fa al llibre o al projecte QGIS d'origen i es repeteix l'exportació. No es canvia una xifra dins d'Inkscape per dissimular la diferència.

## Conservar una capa comarcal amb dades unides

Una base comarcal semipreparada pot facilitar una part dels atributs units, igual que el llibre incorpora dades d'entrada. El diccionari ha d'identificar-los i relacionar-los amb full, camp, fórmula, any, unitat i clau. Cal entendre i comprovar la preparació rebuda, no presentar-la com si ja resolgués tot el projecte.

La unió configurada a `Propietats → Unions` depèn de la taula externa. Per obtenir atributs persistents, després dels controls es pot seguir aquest procediment, desenvolupat al [capítol d'integració SIG](https://geourv.github.io/tigit/ca/chapters/integracio-sig/):

1. Obrir la caixa d'eines i cercar `Join attributes by field value` (`native:joinattributestable`). Triar la capa municipal de la comarca com a entrada, amb `CODIMUNI`, i la taula com a segona entrada, amb `mun_code`; totes dues claus són textuals.
2. Copiar només els camps necessaris i mantenir les geometries sense correspondència. La primera coincidència no resol duplicats: abans d'executar, la cardinalitat ha de ser 1:1 i els casos sense dades han d'estar identificats.
3. Desar la sortida en un fitxer nou. Si es prepara un Shapefile, utilitzar `Reestructura els camps` (`native:refactorfields`) per definir noms curts inequívocs, tipus i precisió. Per exemple, `hab_np_pct` correspon a `housing_non_main_pct`; l'escurçament no canvia la fórmula ni la unitat.
4. Tornar a carregar el `.shp` en un projecte buit i comprovar recompte, CRS, claus, nuls i diversos valors del llibre. Els atributs han de ser al DBF, sense necessitar la unió virtual del projecte anterior.

Cal mantenir junts `.shp`, `.shx`, `.dbf`, `.prj`, `.cpg` quan es genera i qualsevol altre auxiliar produït. L'exportació de QGIS no necessita crear `.sbn` o `.sbx` si no els escriu. Els set components de la descàrrega ICGC original, en canvi, es conserven tal com s'han rebut. La capa unida no substitueix el llibre ni els originals.

## Exportar la composició de QGIS

El mapa ha de conservar la llegenda, el període, la font i l'escala amb què s'interpreta. Cal exportar-lo des d'una composició d'impressió, no fotografiar el llenç de QGIS.

1. Obrir el projecte temàtic i comprovar la unió i els valors del camp que es representarà. A la demostració, `mapa/municipal-tarragones.csv` i el seu CSVT conserven 22 municipis i el camp `housing_non_main_pct`. Les dades de tots els municipis continuen separades de les taules comarcals.
2. Obrir una composició o crear-la amb `Projecte → Nova composició d'impressió`. Definir una pàgina adequada a la peça que ocuparà el mapa dins del pòster.
3. Afegir el mapa i ajustar-ne extensió i escala a les propietats de l'element. Incorporar llegenda, barra d'escala vinculada al mapa correcte, unitat, període i fonts estadística i cartogràfica. Una base d'origen `1:250.000` no guanya detall ampliant-la.
4. Desar el projecte amb les dependències locals. Des de la composició de la coropleta, executar `Exporta com a PDF` i desar a `outputs/maps`. Revisar text, fonts i efectes, evitant rasteritzar tota la pàgina sense necessitat. Cal exportar la composició, no una captura del llenç.
5. Obrir el PDF i comparar-lo amb la composició: retolació, classes, llegenda, símbols, absències, escala, fonts i localitzador han de coincidir. Després s'importa la pàgina pertinent a Inkscape. L'SVG de la mateixa composició també és vàlid si es comprova; l'agrupació de capes pot facilitar-ne l'edició.

Una extensió SVG o PDF no garanteix que tot el mapa sigui vectorial. Les imatges de fons i alguns efectes poden ser ràster. El projecte QGIS continua sent l'original on es corregeixen dades i decisions cartogràfiques.

# Seleccionar l'argument de la infografia

La composició parteix d'una pregunta, un resultat principal i una limitació, expressats en frases breus. Cal seleccionar dues o tres peces visuals complementàries en total, comptant conjuntament gràfics i mapes. Un mapa de context separat també compta com una peça; un localitzador integrat dins del mateix mapa no n'afegeix una.

Les tres o quatre mètriques de capçalera orienten sobre magnituds rellevants i no substitueixen la interpretació. El mapa mostra la distribució espacial, el gràfic facilita una comparació i el text explica què s'observa i què no es pot afirmar. Repetir el mateix rànquing en diverses formes no afegeix necessàriament evidència.

Una associació entre municipis no demostra una causa. La conclusió ha de referir-se al territori, al període i a les variables realment treballats, sense atribuir al turisme un patró que només s'ha mesurat amb població i habitatge.

## Explicar les decisions amb els conceptes del curs

La lectura de resultats reprèn fonts, procedència, cobertura i absències de la pràctica 01; numeradors, denominadors i agregació de 02; marques, variables visuals, escales i auditoria de 03; i geometria, atributs, CRS, claus i unió de 04. Els capítols de llenguatge cartogràfic, color i cartografia temàtica afegeixen escala, extensió, llegenda, paleta, normalització i classificació. La síntesi els relaciona mitjançant jerarquia, retícula, contrast i agrupació, no amb un glossari independent.

El pas de dades a informació exigeix context i comparació. El cicle de C1 recorda que la interpretació també necessita contrastar definicions, fonts i límits; una figura ben acabada no demostra automàticament coneixement nou.

Per a cada peça seleccionada cal poder respondre:

- Què mostra i quina variable, unitat i escala de mesura utilitza?
- Sobre quin univers, territori i any, amb quin numerador i denominador?
- Quina decisió gràfica o cartogràfica en modifica la lectura?
- Quina limitació impedeix anar més enllà del resultat observat?

Un codi numèric pot ser un identificador nominal, no una magnitud; l'escala de mesura no és l'escala del mapa. Restar dos percentatges dona una diferència en punts percentuals. Lloc de naixement i nacionalitat són estocs, no fluxos, i una associació no prova causalitat.

La revisió ha de localitzar mecanismes concrets de distorsió: eix de barres truncat, 3D decoratiu, àrees de pictogrames mal escalades, zeros o nuls omesos, casos exclosos, colors o intervals que exageren contrastos, denominadors inadequats i llegendes incompletes. Una coropleta de recomptes absoluts pot confondre volum i intensitat; una mitjana o una extensió massa estreta pot amagar contrastos territorials.

Cal contrastar una decisió mantenint les mateixes dades i la resta de condicions: per exemple, només l'origen de l'eix o només el mètode de classificació. Es pot recuperar l'auditoria o l'alternativa ja treballades. La comparació es comenta a l'informe d'equip, a la prova de lectura i a la defensa oral; no exigeix dues infografies finals ni una rúbrica nova. Detectar un error o una distorsió no demostra per si sol intenció fraudulenta.

# Compondre el màster a Inkscape

La infografia del treball en equip es prepara en **DIN-A1**. Les plantilles inicials són `infografia-a1-vertical.svg`, de `594 × 841 mm`, i `infografia-a1-horitzontal.svg`, de `841 × 594 mm`. Cal escollir l'orientació segons la pregunta i el recorregut de lectura i comprovar la pàgina abans d'importar les peces.

Les dues plantilles A1 són buides: els camps, els marcs i les mètriques s'han de substituir amb resultats propis comprovats. La vertical ordena el mapa i el gràfic de dalt a baix; l'horitzontal situa el mapa i els blocs complementaris de costat. No s'han d'estirar gràfics o mapes per omplir l'espai ni canviar-ne la proporció.

La plantilla `infografia-a3.svg`, de `297 × 420 mm`, es conserva com a alternativa d'inici per al treball individual de segona convocatòria. No és una A1 reanomenada ni substitueix les dues variants del projecte en equip.

1. Obrir `Fitxer → Propietats del document` (`Maj+Ctrl+D`) i fixar la pàgina en mil·límetres. No s'ha d'ajustar la pàgina al dibuix per obtenir l'A1. Cal desar el document com a SVG d'Inkscape a `outputs/infographics`.
2. Revisar les guies de la plantilla escollida. La vertical té marges de `30 mm`, sis columnes de `79 mm` i separacions de `12 mm`; un bloc de tres columnes fa `261 mm`. L'horitzontal utilitza dotze columnes d'aproximadament `54,08 mm`, amb els mateixos marges i separacions. Les guies es poden precisar amb un doble clic.
3. Obrir `Objecte → Capes i objectes` i separar fons, mapes, gràfics, textos i auxiliars. Cal disposar d'un fons opac real dins de l'SVG, no només del color del llenç, i bloquejar-lo.
4. Activar la capa de destinació i importar amb `Fitxer → Importa` (`Ctrl+I`). Per a SVG, triar objectes editables si apareix aquesta opció; per a PDF, seleccionar la pàgina i revisar tipografies i etiquetes.
5. Amb l'eina de selecció (`F1`), seleccionar la peça completa i agrupar-la amb `Ctrl+G` si és necessari. Cal anomenar el grup al panell d'objectes. No cal desagrupar tot el mapa per moure'l.
6. Tancar el cadenat de proporció a la barra de selecció i introduir només l'amplada o l'alçada, en mil·límetres. No s'han d'arrossegar vores independents per omplir una caixa.
7. Seleccionar diversos grups amb `Maj+clic` i obrir `Objecte → Alinea i distribueix` (`Maj+Ctrl+A`). Cal comprovar si l'ordre és relativa a la pàgina o a la selecció; per repartir mètriques entre si, s'utilitza la selecció.
8. Crear els textos amb l'eina `T`, mantenint valor, unitat i etiqueta de cada mètrica junts. Com a primera prova A1 es pot partir de `60–72 pt` al títol, `22–26 pt` al cos, `18–22 pt` a les etiquetes i `16–18 pt` a fonts i notes. Cal provar-ne la lectura a la mida final.
9. En importar una imatge ràster, triar «incrustar» per incorporar-la al document. Incrustar un PNG no el converteix en vectorial; cal comprovar-ne la resolució a la mida d'ús i preservar l'original.
10. Aplicar el registre cromàtic i revisar fonts, llegendes i recursos. Retirar o ocultar els rectangles auxiliars que sí que es podrien imprimir; les guies no apareixen al PDF.

Els colors de la composició no han de canviar el significat de la paleta quantitativa del mapa o del gràfic. Les fonts i les limitacions han de continuar sent llegibles; reduir-les fins que càpiguen no resol una composició massa carregada.

La barra d'escala s'ha de redimensionar amb el mapa. Una escala numèrica només és correcta a la mida per a la qual s'ha calculat: reduir al 50 % un mapa `1:250.000` el converteix en `1:500.000`. No es pot conservar l'etiqueta numèrica original com si la mida no hagués canviat.

## Adaptar grups i components importats

Les capes organitzen funcions; els grups mantenen junts els objectes d'una peça. El paper opac queda bloquejat i els mapes, els gràfics, els textos i els auxiliars es treballen separadament. Això permet adaptar la composició sense reconstruir les dades dins d'Inkscape.

1. Activar la capa de destinació i importar el PDF amb `Ctrl+I`. Escollir la pàgina que conté la figura i revisar el tractament de text i tipografies.
2. Amb `F1`, seleccionar el grup exterior, anomenar-lo i redimensionar-lo amb el cadenat de proporció tancat. Un PDF importat pot combinar text, camins vectorials i imatges.
3. Fer doble clic per entrar en un grup o `Ctrl+clic` per seleccionar un objecte intern. Amb l'eina de text es comprova si una etiqueta encara és text: els contorns de lletres no es converteixen automàticament en paraules editables.
4. Desagrupar amb `Maj+Ctrl+G` només el nivell necessari, sobre una còpia de treball. Comprovar retalls, màscares, llegenda, unitats i posicions abans de continuar; no s'esborra un rectangle només perquè sembli un fons.
5. Reagrupar amb `Ctrl+G` els components que s'han de moure junts. Mapa, llegenda i escala es conserven coherents; no s'estira una barra o un polígon per fer-lo cabre.
6. Comparar amb el PDF original. Si canvien dades, eixos, classificació o geometria, cal corregir-los al llibre o a QGIS i repetir l'exportació. Inkscape no recalcula el gràfic.

# Revisió, exportació i carpeta reproduïble

El màster SVG i l'únic PDF prefinal complet es conserven a `outputs/infographics`. Els noms incorporen el parell territorial i el període real:

```text
infografia_<comarca>-<municipi>_<periode>.svg
infografia_<comarca>-<municipi>_<periode>_review.pdf
```

Els fragments entre `< >` se substitueixen pels identificadors corresponents. Sense explicació oral prèvia, una persona que no hagi fet la maquetació ha de poder identificar la pregunta, el resultat, l'evidència i una limitació. Al `README.md` es registren els dubtes detectats i els canvis que se n'han derivat.

Per crear el PDF cal desar primer l'SVG, executar `Fitxer → Desa una còpia` i escollir PDF. L'àrea de sortida ha de ser la pàgina, no la selecció ni el dibuix. Cal conservar les fonts incrustades quan la llicència ho permeti i evitar l'opció que omet el text per crear un fitxer LaTeX. La resolució de rasterització dels efectes pot ser de `300 dpi` o superior en paper, però no recupera detall d'una imatge petita.

El PDF s'obre fora d'Inkscape per comprovar a les propietats que té la mida DIN-A1 prevista, una sola pàgina, cap retall accidental i recursos, fonts, colors i proporcions correctes. També s'ha de revisar a mida real, no només amb tota la pàgina reduïda a pantalla. Si s'ha modificat substancialment l'argument o la composició, cal repetir la prova de lectura i exportar els canvis des del màster, no limitar-se a canviar el nom del PDF.

La versió final es conserva a `dist` amb el nom `infografia_<comarca>-<municipi>_<periode>.pdf`. Cal presentar la infografia i lliurar-la amb el paquet reproduïble: README, llibre canònic, projecte QGIS, dades redistribuïbles i auxiliars necessaris, màster SVG, recursos i PDF final. No inclou memòries cau, logs, proves negatives, perfils d'aplicació o còpies redundants.

Abans de lliurar el paquet, s'extreu en una carpeta nova i se n'obren llibre, projecte, SVG i PDF. Moodle concreta la tramesa efectiva i els criteris vigents. La documentació relaciona cada mètrica i gràfic amb fitxer, full i rang, i cada mapa amb projecte, capa, camp i composició.

## Informe breu de l'equip

L'informe de l'equip és un document separat de la infografia, no un bloc afegit al pòster. Ha d'explicar qui ha fet què, les decisions i la seva justificació, la coordinació i els canvis o dificultats rellevants. També identifica les fonts i les transformacions necessàries per reconstruir el treball, amb referència als fitxers editables i al registre tècnic del README.

Tots els membres han de poder explicar una font, una decisió i un control. L'informe d'equip acompanya la presentació i el lliurament, sense crear una rúbrica nova ni una ponderació per persona.

# Treball bàsic, ampliacions i documentació

El professorat enumera a classe i a Moodle els apartats que formen el treball bàsic del lliurament. El recorregut complet manté quatre entrades de continuïtat:

- **B1 · Dades i indicadors:** fonts, components, fórmules i controls.
- **B2 · Gràfics i mapes:** exportacions contrastades amb els originals editables.
- **B3 · Composició:** màster SVG DIN-A1 amb dues o tres peces visuals en total.
- **B4 · Revisió:** PDF prefinal, prova de lectura, canvis i PDF final comprovat.

Una preparació facilitada del mateix territori s'ha d'identificar; no es presenta com una operació feta per l'equip.

Les ampliacions permeten desenvolupar una pregunta addicional sense substituir els apartats bàsics:

- **A1 · Lloc de naixement i nacionalitat.** Comparar les dues definicions al municipi i a la llista completa de municipis de la comarca, mantenint els totals de referència i l'any. Cal explicar un contrast observable i per què no descriu fluxos migratoris.
- **A2 · Intensitat de l'oferta turística.** Comparar una tipologia en places absolutes i en places per `1.000 residents`, amb dades del mateix període. Cal conservar els components, les absències i les diferències entre magnitud i intensitat; una densitat territorial només és admissible amb superfície compatible.
- **A3 · Arquitectura alternativa.** Provar un altre esquema de blocs amb les mateixes evidències, textos i mida de pàgina, sense afegir dades. Cal explicar quina relació es llegeix millor o pitjor i justificar l'esquema escollit; el màster i el PDF final han de continuar identificats inequívocament.

La distribució interna és **70 % treball bàsic, 20 % ampliacions i 10 % documentació**, amb màxims de `7`, `2` i `1` punts. Els punts del bàsic exigeixen correcció i controls, no només presència de fitxers. Una ampliació seleccionada com a bàsica es valora només en aquell bloc. La documentació pot sumar sense ampliacions: bàsic i documentació complets poden arribar a `8/10`. No es puntua dues vegades una mateixa aportació ni s'alteren els pesos globals de l'assignatura.
