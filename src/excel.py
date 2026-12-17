"""Build the two Excel workbooks (Spanish) from outputs/metrics.json:
excel/79_Teoria_Conteo.xlsx       - conteo, combinaciones, permutaciones, árboles de 3 etapas, valor esperado; trampas y traductor
excel/79_Esqueleto_Carteras.xlsx  - conteos con el universo real, restricciones, árbol de escenarios, decisión, diversificación y ejercicios
Formulas are stored in Excel's internal (English) form; Excel in Spanish shows them as DISTR.BINOM.N, COMBINAT, etc., with ';'.
"""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
XL = ROOT / "excel"
F = "Arial"
BLUE, BLACK, GREEN, WHITE = "0000FF", "000000", "008000", "FFFFFF"
YELLOW = PatternFill("solid", fgColor="FFFF00")
HEAD = PatternFill("solid", fgColor="1F2430")
SOFT = PatternFill("solid", fgColor="EEF4F6")
THIN = Border(bottom=Side(style="thin", color="D0D5DD"))
SRC = "Fuente: outputs/metrics.json del repo (82 acciones, retornos semanales en USD, dic 2023 - dic 2026, Yahoo Finance)."


def font(cell, color=BLACK, bold=False, size=10, italic=False):
    cell.font = Font(name=F, color=color, bold=bold, size=size, italic=italic)


def title(ws, text, sub=None):
    ws["A1"] = text
    font(ws["A1"], bold=True, size=14)
    if sub:
        ws["A2"] = sub
        font(ws["A2"], color="5B6475", italic=True)


def header(ws, row, labels, col=1):
    for j, t in enumerate(labels):
        c = ws.cell(row=row, column=col + j, value=t)
        c.fill = HEAD
        font(c, WHITE, bold=True)
        c.alignment = Alignment(wrap_text=True, vertical="center")


def put(ws, ref, v, color=BLACK, fmt=None, bold=False, fill=None, wrap=False):
    c = ws[ref]
    c.value = v
    font(c, color, bold)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if wrap:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    return c


def widths(ws, w):
    for i, x in enumerate(w, 1):
        ws.column_dimensions[get_column_letter(i)].width = x


def rows(ws, start, data, wrap=True, fmts=None):
    for i, r in enumerate(data):
        for j, v in enumerate(r):
            c = ws.cell(row=start + i, column=1 + j, value=v)
            font(c)
            c.alignment = Alignment(wrap_text=wrap, vertical="top")
            c.border = THIN
            if fmts and fmts[j]:
                c.number_format = fmts[j]


# ---------------------------------------------------------------------------------------------
def teoria(m):
    N = m["universe"]["stocks"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Mapa"
    title(ws, "Proyecto 79 · Conteo, árboles y valor esperado: teoría masticada", "Probabilidad y Estadística (IIND2106) · Bloque 1: probabilidad básica, conteo y Bayes")
    rows(ws, 4, [
        ["Hoja", "Qué hay"],
        ["Conceptos", "Principio multiplicativo, permutaciones, combinaciones (con y sin repetición), probabilidad clásica, restricciones, árboles de varias etapas, valor esperado y varianza discreta. Cada uno con ejemplo vivo."],
        ["Trampas", "¿Importa el orden?, con o sin repetición, \"al menos uno\", contar dos veces, conjunta vs condicional en un árbol, unidades al anualizar."],
        ["Traductor", "Frases del enunciado → tipo de conteo → fórmula en Excel."],
        ["Excel_ES", "COMBINAT, PERMUTACIONES, COMBINA, FACT, MULTINOMIAL, DISTR.HIPERGEOM.N, SUMAPRODUCTO."],
        ["Cómo se evalúa", "Parciales en computador (opción múltiple e insertar valor) con Excel en español, Wolfram, GeoGebra y hoja de fórmulas. Redondea solo al final."],
    ])
    for c in ws[4]:
        c.fill = HEAD
        font(c, WHITE, bold=True)
    widths(ws, [18, 110])

    ws = wb.create_sheet("Conceptos")
    title(ws, "Conceptos con ejemplo vivo", "Celdas azules = datos. " + SRC)
    for i, (lab, v) in enumerate((("n = acciones en el universo", N), ("k = acciones elegidas", 5), ("Acciones colombianas (EC, CIB, AVAL)", 3), ("Bancos y financieras en el universo", 26))):
        put(ws, f"A{4 + i}", lab)
        put(ws, f"B{4 + i}", v, BLUE)
    header(ws, 9, ["Concepto", "Cuándo se usa", "Fórmula", "En Excel (español)", "Ejemplo", "Resultado"])
    data = [
        ["Principio multiplicativo", "Decisiones en secuencia: se multiplican las opciones de cada etapa.", "n1 · n2 · n3", "Escribe: =3*2*2", "Escenarios del árbol: 3 de tasas × 2 de petróleo × 2 de dólar", "=3*2*2"],
        ["Factorial", "Ordenar n cosas distintas.", "n! = n·(n−1)···1", "Escribe: =FACT(5)", "Formas de ordenar 5 acciones elegidas", "=FACT(B5)"],
        ["Permutaciones P(n,k)", "Elegir k de n y el ORDEN importa (ranking, cargos, posiciones).", "n! / (n−k)!", "Escribe: =PERMUTACIONES(n;k)", "Top 5 en orden de 82 acciones", "=PERMUT(B4,B5)"],
        ["Combinaciones C(n,k)", "Elegir k de n y el orden NO importa (un portafolio equiponderado).", "n! / (k!(n−k)!)", "Escribe: =COMBINAT(n;k)", "Portafolios de 5 acciones", "=COMBIN(B4,B5)"],
        ["Relación P y C", "Cada grupo de k se puede ordenar de k! formas.", "P(n,k) = C(n,k) · k!", "Escribe: =PERMUTACIONES(n;k)/COMBINAT(n;k)", "Debe dar 5! = 120", "=PERMUT(B4,B5)/COMBIN(B4,B5)"],
        ["Combinaciones con repetición", "Se puede repetir (p. ej. repartir k unidades de inversión en n acciones).", "C(n+k−1, k)", "Escribe: =COMBINA(n;k)", "Repartir 5 bloques iguales entre 82 acciones", "=COMBIN(B4+B5-1,B5)"],
        ["Probabilidad clásica", "Todos los resultados igual de probables.", "casos favorables / casos posibles", "Escribe: =favorables/posibles", "P(un portafolio al azar es solo de colombianas) = C(3,5)/C(82,5)", "=COMBIN(B6,MIN(B5,B6))*(B5<=B6)/COMBIN(B4,B5)"],
        ["\"Al menos uno\" en conteo", "Complemento: todos menos los que no tienen ninguno.", "C(n,k) − C(n−m,k)", "Escribe: =COMBINAT(n;k)-COMBINAT(n-m;k)", "Portafolios con al menos una colombiana", "=COMBIN(B4,B5)-COMBIN(B4-B6,B5)"],
        ["Exactamente j de un grupo", "Grupo de m con éxito y n−m sin éxito: se eligen por separado y se multiplica.", "C(m,j) · C(n−m, k−j) / C(n,k)", "Escribe: =DISTR.HIPERGEOM.N(j;k;m;n;FALSO)", "P(exactamente 2 financieras en 5)", "=COMBIN(B7,2)*COMBIN(B4-B7,B5-2)/COMBIN(B4,B5)"],
        ["Árbol de 3 etapas", "Probabilidad de un camino = producto de las condicionales.", "P(A∩B∩C) = P(A)·P(B|A)·P(C|A∩B)", "Escribe: =pA*pB_A*pC_AB", "Tasas suben, petróleo sube, dólar se fortalece (hoja Arbol del esqueleto)", "=0.327*0.627*0.719"],
        ["Valor esperado discreto", "Promedio ponderado por probabilidad.", "E[X] = Σ p·x", "Escribe: =SUMAPRODUCTO(p;x)", "E con p = {0,5; 0,3; 0,2} y x = {2%; −1%; 4%}", "=SUMPRODUCT({0.5;0.3;0.2},{0.02;-0.01;0.04})"],
        ["Varianza discreta", "Dispersión alrededor de E[X].", "Var = Σ p·(x − E)² = E[X²] − E[X]²", "Escribe: =SUMAPRODUCTO(p;x^2)-E^2", "Misma variable", "=SUMPRODUCT({0.5;0.3;0.2},{0.0004;0.0001;0.0016})-F20^2"],
    ]
    for i, r in enumerate(data):
        rr = 10 + i
        for j, v in enumerate(r):
            c = ws.cell(row=rr, column=1 + j, value=v)
            font(c, bold=(j == 0))
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = THIN
        ws.cell(row=rr, column=6).number_format = "#,##0.######"
    widths(ws, [26, 44, 30, 38, 44, 18])

    ws = wb.create_sheet("Trampas")
    title(ws, "Trampas de enunciado y cómo no caer", "Las que más aparecen en conteo y árboles")
    header(ws, 4, ["Trampa", "Cómo aparece", "Cómo detectarla", "Ejemplo", "Resultado"])
    rows(ws, 5, [
        ["¿Importa el orden?", "\"Elegir 3 acciones\" vs \"elegir presidente, vice y tesorero\".", "Si cambiar el orden da OTRO resultado, son permutaciones; si da el mismo grupo, combinaciones.", "C(10,3) vs P(10,3)", "=PERMUT(10,3)-COMBIN(10,3)"],
        ["Con o sin repetición", "\"Puede elegir la misma acción más de una vez\".", "Con repetición y sin orden: COMBINA. Con repetición y con orden: n^k.", "Códigos de 4 dígitos (con orden y repetición)", "=10^4"],
        ["\"Al menos uno\" sumando casos", "Sumar \"exactamente 1\" + \"exactamente 2\" + ... es lento y propenso a errores.", "Usa el complemento: total − ninguno.", "Al menos una colombiana en 5 de 82", "=COMBIN(82,5)-COMBIN(79,5)"],
        ["Contar dos veces", "\"Al menos un banco y al menos una colombiana\".", "Principio de inclusión-exclusión: |A ∪ B| = |A| + |B| − |A ∩ B|.", "Elegir primero 1 colombiana y luego 4 de las 81 restantes cuenta portafolios repetidos", "=3*COMBIN(81,4)-(COMBIN(82,5)-COMBIN(79,5))"],
        ["Conjunta vs condicional", "En el árbol, las ramas de la etapa 2 son P(B|A), no P(B).", "Las ramas que salen de un nodo suman 1; la conjunta es el producto del camino.", "P(petróleo sube) = Σ P(tasas)·P(petróleo sube | tasas) (probabilidad total)", "=0.34*0.358+0.333*0.538+0.327*0.627"],
        ["Hipergeométrica vs binomial", "\"Se eligen 5 acciones distintas\" es sin reemplazo.", "Población finita y sin reemplazo: hipergeométrica.", "P(2 financieras) hipergeométrica − binomial", "=_xlfn.HYPGEOM.DIST(2,5,26,82,FALSE)-_xlfn.BINOM.DIST(2,5,26/82,FALSE)"],
        ["Anualizar mal", "Retornos semanales y piden anual.", "La media se multiplica por 52; la volatilidad por RAIZ(52) (la varianza por 52).", "Vol semanal 2,65% → anual", "=0.0265*SQRT(52)"],
        ["Varianza en %", "Varianza de retornos en %: las unidades son %².", "Trabaja en decimales (0,02) o recuerda que 2%² = 0,0004.", "(2%)² en decimales", "=0.02^2"],
        ["Redondear antes de tiempo", "\"Responda con 4 decimales\".", "Redondea solo la respuesta final.", "Con REDONDEAR al final", "=ROUND(1-COMBIN(79,6)/COMBIN(82,6),4)"],
    ], fmts=[None, None, None, None, "#,##0.######"])
    widths(ws, [26, 44, 52, 44, 16])

    ws = wb.create_sheet("Traductor")
    title(ws, "Traductor de palabras", "Del enunciado al tipo de conteo")
    header(ws, 4, ["Frase en el enunciado", "Tipo de conteo", "En Excel (español)"])
    rows(ws, 5, [
        ["\"de cuántas formas se pueden escoger\", \"comités\", \"grupos\", \"portafolios equiponderados\"", "Combinación (sin orden)", "COMBINAT(n;k)"],
        ["\"ordenar\", \"ranking\", \"primero, segundo, tercero\", \"cargos distintos\"", "Permutación (con orden)", "PERMUTACIONES(n;k)"],
        ["\"con repetición\", \"puede repetirse\"", "Con orden: n^k · Sin orden: combinación con repetición", "n^k · COMBINA(n;k)"],
        ["\"al menos uno\"", "Complemento", "COMBINAT(n;k)-COMBINAT(n-m;k)"],
        ["\"exactamente j de tipo A\"", "Producto de combinaciones (hipergeométrica)", "COMBINAT(m;j)*COMBINAT(n-m;k-j)"],
        ["\"si primero ocurre A y luego B\"", "Árbol: multiplicar condicionales", "pA*pB_dado_A"],
        ["\"el valor esperado\", \"en promedio\"", "Esperanza discreta", "SUMAPRODUCTO(p;x)"],
        ["\"la desviación\"", "Raíz de la varianza", "RAIZ(SUMAPRODUCTO(p;(x-E)^2))"],
    ])
    widths(ws, [60, 46, 44])

    ws = wb.create_sheet("Excel_ES")
    title(ws, "Funciones de Excel en español para este tema", "Separador ';' en Excel en español")
    header(ws, 4, ["Función (español)", "Sintaxis", "Qué devuelve", "Ejemplo", "Resultado"])
    rows(ws, 5, [
        ["COMBINAT", "COMBINAT(n; k)", "Combinaciones sin repetición", "COMBINAT(82;5)", "=COMBIN(82,5)"],
        ["PERMUTACIONES", "PERMUTACIONES(n; k)", "Permutaciones sin repetición", "PERMUTACIONES(82;5)", "=PERMUT(82,5)"],
        ["COMBINA", "COMBINA(n; k)", "Combinaciones con repetición = COMBINAT(n+k-1;k)", "COMBINA(82;5)", "=COMBIN(86,5)"],
        ["FACT", "FACT(n)", "Factorial", "FACT(5)", "=FACT(5)"],
        ["MULTINOMIAL", "MULTINOMIAL(a; b; c)", "Formas de repartir en grupos de tamaños a, b, c", "MULTINOMIAL(2;2;1)", "=MULTINOMIAL(2,2,1)"],
        ["DISTR.HIPERGEOM.N", "DISTR.HIPERGEOM.N(j; k; m; n; FALSO)", "P(exactamente j éxitos en k sin reemplazo)", "DISTR.HIPERGEOM.N(2;5;26;82;FALSO)", "=_xlfn.HYPGEOM.DIST(2,5,26,82,FALSE)"],
        ["SUMAPRODUCTO", "SUMAPRODUCTO(p; x)", "Valor esperado o probabilidad total", "SUMAPRODUCTO({0,5;0,5};{1;3})", "=SUMPRODUCT({0.5;0.5},{1;3})"],
        ["RAIZ", "RAIZ(x)", "Raíz cuadrada (de la varianza a la desviación; anualizar volatilidad)", "RAIZ(52)", "=SQRT(52)"],
    ], fmts=[None, None, None, None, "#,##0.######"])
    widths(ws, [22, 40, 50, 38, 18])
    for s in wb.worksheets:
        s.sheet_view.showGridLines = False
    return wb


def esqueleto(m):
    N = m["universe"]["stocks"]
    L = m["tree"]["leaves"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Leeme"
    title(ws, "Proyecto 79 · Esqueleto: contar portafolios, árbol de escenarios y decisión", "Fórmulas nativas; cambia los datos y se recalcula.")
    rows(ws, 4, [
        ["Convención", "Significado"],
        ["Texto azul", "Dato de entrada (del proyecto en Python o del enunciado)"],
        ["Texto negro", "Fórmula"],
        ["Texto verde", "Viene de otra hoja"],
        ["Fondo amarillo", "Celda para experimentar"],
        ["Hojas", "Conteos → Restricciones → Arbol → Escenarios → Diversificacion → Ejercicios"],
        ["Fuente", SRC + " Universo: tus 85 acciones; EAND.AE, FAB.AE e IHC.AE no tienen datos en Yahoo, quedan 82."],
    ])
    for c in ws[4]:
        c.fill = HEAD
        font(c, WHITE, bold=True)
    font(ws["B5"], BLUE)
    font(ws["B7"], GREEN)
    ws["B8"].fill = YELLOW
    widths(ws, [18, 110])

    ws = wb.create_sheet("Conteos")
    title(ws, "¿Cuántos portafolios hay?", "n acciones, se eligen k")
    put(ws, "A4", "n (acciones en el universo)")
    put(ws, "B4", N, BLUE, fill=YELLOW)
    put(ws, "A5", "m (acciones colombianas)")
    put(ws, "B5", 3, BLUE, fill=YELLOW)
    header(ws, 7, ["k", "C(n,k) portafolios", "P(n,k) rankings", "P/C = k!", "Con al menos una colombiana", "P(al menos una colombiana)"])
    for i, k in enumerate(list(range(1, 11)) + [15, 20, 30, 41]):
        r = 8 + i
        put(ws, f"A{r}", k, BLUE)
        put(ws, f"B{r}", f"=COMBIN($B$4,A{r})", fmt="#,##0")
        put(ws, f"C{r}", f"=PERMUT($B$4,A{r})", fmt="#,##0")
        put(ws, f"D{r}", f"=C{r}/B{r}", fmt="#,##0")
        put(ws, f"E{r}", f"=B{r}-COMBIN($B$4-$B$5,A{r})", fmt="#,##0")
        put(ws, f"F{r}", f"=1-COMBIN($B$4-$B$5,A{r})/B{r}", fmt="0.0000")
    put(ws, "A23", "Todos los subconjuntos no vacíos: 2^n − 1", bold=True)
    put(ws, "B23", "=2^B4-1", fmt="#,##0")
    put(ws, "A24", "Lectura: con k = 41 hay más de 4×10^23 portafolios; ningún computador los prueba todos, por eso se muestrea.", wrap=True)
    ws.merge_cells("A24:F24")
    widths(ws, [30, 30, 34, 16, 30, 24])

    ws = wb.create_sheet("Restricciones")
    title(ws, "Portafolios con restricciones (5 acciones)", "Grupos del universo según el sector de Yahoo Finance")
    put(ws, "A4", "n")
    put(ws, "B4", "=Conteos!B4", GREEN)
    put(ws, "A5", "k")
    put(ws, "B5", 5, BLUE, fill=YELLOW)
    put(ws, "A6", "Financieras (m)")
    put(ws, "B6", 26, BLUE)
    put(ws, "A7", "Tecnología")
    put(ws, "B7", 14, BLUE)
    put(ws, "A8", "Energía")
    put(ws, "B8", 10, BLUE)
    header(ws, 10, ["j financieras", "Portafolios C(m,j)·C(n−m,k−j)", "Probabilidad (hipergeométrica)", "Con DISTR.HIPERGEOM.N"])
    for j in range(6):
        r = 11 + j
        put(ws, f"A{r}", j, BLUE)
        put(ws, f"B{r}", f"=COMBIN($B$6,A{r})*COMBIN($B$4-$B$6,$B$5-A{r})", fmt="#,##0")
        put(ws, f"C{r}", f"=B{r}/COMBIN($B$4,$B$5)", fmt="0.0000")
        put(ws, f"D{r}", f"=_xlfn.HYPGEOM.DIST(A{r},$B$5,$B$6,$B$4,FALSE)", fmt="0.0000")
    put(ws, "A17", "Suma (debe dar 1)", bold=True)
    put(ws, "C17", "=SUM(C11:C16)", fmt="0.0000")
    put(ws, "A19", "Exactamente 1 de tecnología, 1 de energía y 3 de otros sectores", bold=True)
    put(ws, "B19", "=COMBIN(B7,1)*COMBIN(B8,1)*COMBIN(B4-B7-B8,3)", fmt="#,##0")
    put(ws, "C19", "=B19/COMBIN(B4,B5)", fmt="0.0000")
    put(ws, "A20", "Al menos una financiera Y al menos una de tecnología (inclusión-exclusión)", bold=True)
    put(ws, "B20", "=COMBIN(B4,B5)-COMBIN(B4-B6,B5)-COMBIN(B4-B7,B5)+COMBIN(B4-B6-B7,B5)", fmt="#,##0")
    put(ws, "C20", "=B20/COMBIN(B4,B5)", fmt="0.0000")
    widths(ws, [62, 30, 30, 24])

    ws = wb.create_sheet("Arbol")
    title(ws, "Árbol de escenarios en 3 etapas", "Probabilidades estimadas con 156 semanas: frecuencia de cada rama dado el camino anterior")
    header(ws, 4, ["Tasas EE. UU. (etapa 1)", "P(etapa 1)", "Petróleo (etapa 2)", "P(etapa 2 | 1)", "Dólar (etapa 3)", "P(etapa 3 | 1, 2)", "P(camino) = producto", "Semanas observadas"])
    es = {"Rates fall": "Tasas bajan", "Rates flat": "Tasas estables", "Rates rise": "Tasas suben", "Oil down": "Petróleo baja", "Oil up": "Petróleo sube", "Dollar weakens": "Dólar se debilita", "Dollar strengthens": "Dólar se fortalece"}
    for i, l in enumerate(L):
        r = 5 + i
        a, b, c = l["name"].split(" · ")
        put(ws, f"A{r}", es[a])
        put(ws, f"B{r}", l["p1"], BLUE, "0.0000")
        put(ws, f"C{r}", es[b])
        put(ws, f"D{r}", l["p2"], BLUE, "0.0000")
        put(ws, f"E{r}", es[c])
        put(ws, f"F{r}", l["p3"], BLUE, "0.0000")
        put(ws, f"G{r}", f"=B{r}*D{r}*F{r}", fmt="0.0000", fill=SOFT)
        put(ws, f"H{r}", l["weeks"], BLUE)
    put(ws, "A18", "Chequeo: los 12 caminos suman 1", bold=True)
    put(ws, "G18", "=SUM(G5:G16)", fmt="0.0000")
    put(ws, "A19", "P(dólar se fortalece) por probabilidad total", bold=True)
    put(ws, "G19", "=SUMPRODUCT(G5:G16,--(E5:E16=\"Dólar se fortalece\"))", fmt="0.0000")
    put(ws, "A20", "P(tasas suben | dólar se fortalece) por Bayes", bold=True)
    put(ws, "G20", "=SUMPRODUCT(G5:G16,--(E5:E16=\"Dólar se fortalece\"),--(A5:A16=\"Tasas suben\"))/G19", fmt="0.0000")
    put(ws, "A21", "Cortes de la etapa 1: terciles del cambio semanal del bono a 10 años (pb)", bold=True)
    put(ws, "G21", f"{m['tree']['cut_bp'][0]:.1f} y {m['tree']['cut_bp'][1]:.1f}", BLUE)
    widths(ws, [24, 12, 16, 14, 20, 16, 20, 18])

    ws = wb.create_sheet("Escenarios")
    title(ws, "Decisión: ¿qué portafolio elegir?", "Retorno semanal promedio de cada portafolio en cada escenario (datos de Python)")
    names = list(m["decision"])
    header(ws, 4, ["Escenario", "P(camino)"] + names)
    for i, l in enumerate(L):
        r = 5 + i
        a, b, c = l["name"].split(" · ")
        put(ws, f"A{r}", f"{es[a]} · {es[b]} · {es[c]}")
        put(ws, f"B{r}", f"=Arbol!G{5 + i}", GREEN, "0.0000")
        for j, n in enumerate(names):
            put(ws, f"{get_column_letter(3 + j)}{r}", m["decision"][n]["leaf_r"][i], BLUE, "0.00%")
    labels = [("E[R] semanal = SUMAPRODUCTO(p; r)", "=SUMPRODUCT($B$5:$B$16,{c}5:{c}16)", "0.00%"),
              ("Desviación entre escenarios", "=SQRT(SUMPRODUCT($B$5:$B$16,({c}5:{c}16-{c}18)^2))", "0.00%"),
              ("Peor escenario (MIN)", "=MIN({c}5:{c}16)", "0.00%"),
              ("E[R] anualizado (×52)", "={c}18*52", "0.0%")]
    for k, (lab, f, fmt) in enumerate(labels):
        r = 18 + k
        put(ws, f"A{r}", lab, bold=True)
        for j in range(len(names)):
            c = get_column_letter(3 + j)
            put(ws, f"{c}{r}", f.format(c=c), fmt=fmt)
    put(ws, "A23", "Elección por valor esperado (máximo E[R])", bold=True)
    put(ws, "C23", "=INDEX($C$4:$E$4,MATCH(MAX(C18:E18),C18:E18,0))")
    put(ws, "A24", "Elección por el peor caso (maximin)", bold=True)
    put(ws, "C24", "=INDEX($C$4:$E$4,MATCH(MAX(C20:E20),C20:E20,0))")
    put(ws, "A25", "Ojo: \"Best historical Sharpe\" se escogió mirando los mismos datos; su ventaja está inflada (sesgo de selección).", wrap=True)
    ws.merge_cells("A25:E25")
    widths(ws, [52, 12, 24, 22, 28])

    ws = wb.create_sheet("Diversificacion")
    title(ws, "Diversificación: riesgo promedio de un portafolio de k acciones al azar", "Var(k) = σ²/k + (1 − 1/k)·cov  (semanal)")
    put(ws, "A4", "σ² promedio (varianza semanal de una acción)")
    put(ws, "B4", m["avg_var_w"], BLUE, "0.000000")
    put(ws, "A5", "cov promedio entre dos acciones (semanal)")
    put(ws, "B5", m["avg_cov_w"], BLUE, "0.000000")
    header(ws, 7, ["k", "Varianza semanal", "Volatilidad anual = RAIZ(var·52)", "Python (promedio de portafolios)"])
    for i, d in enumerate(m["diversification"]):
        r = 8 + i
        put(ws, f"A{r}", d["k"], BLUE)
        put(ws, f"B{r}", f"=$B$4/A{r}+(1-1/A{r})*$B$5", fmt="0.000000")
        put(ws, f"C{r}", f"=SQRT(B{r}*52)", fmt="0.0%")
        put(ws, f"D{r}", d["avg_vol"], BLUE, "0.0%")
    put(ws, "A22", "Piso (k → ∞): RAIZ(cov·52)", bold=True)
    put(ws, "C22", "=SQRT(B5*52)", fmt="0.0%")
    ch = LineChart()
    ch.title = "Volatilidad anual vs k"
    ch.add_data(Reference(ws, min_col=3, min_row=8, max_row=7 + len(m["diversification"])), titles_from_data=False)
    ch.set_categories(Reference(ws, min_col=1, min_row=8, max_row=7 + len(m["diversification"])))
    ch.height, ch.width = 7.5, 15
    ch.roundedCorners = False
    ch.legend = None
    ch.title.overlay = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    ch.y_axis.number_format = "0%"
    ws.add_chart(ch, "F4")
    widths(ws, [44, 18, 30, 30])

    ws = wb.create_sheet("Ejercicios")
    title(ws, "Ejercicios tipo parcial (con respuesta)", "Intenta primero sin mirar; los datos en azul vienen del enunciado.")
    ex = [
        ("1. Al menos una colombiana",
         "Un fondo de inversión colombiano arma un portafolio equiponderado eligiendo 6 acciones al azar de un universo de 82, del cual 3 son colombianas (Ecopetrol, Bancolombia y Grupo Aval). ¿Cuál es la probabilidad de que el portafolio incluya al menos una acción colombiana? 4 decimales.",
         [("n", 82), ("k", 6), ("Colombianas", 3)], "=ROUND(1-COMBIN(B{0}-B{2},B{1})/COMBIN(B{0},B{1}),4)",
         "Trampa: \"al menos una\" → complemento. No sumes 3·C(81,5): cuenta portafolios repetidos."),
        ("2. Ranking de sobreponderaciones",
         "El comité escoge, en orden, las 3 acciones a sobreponderar (1.ª, 2.ª y 3.ª) entre 10 finalistas, de las cuales 4 son bancos. ¿De cuántas formas puede hacerlo si la 1.ª debe ser un banco?",
         [("Finalistas", 10), ("Bancos", 4), ("Posiciones", 3)], "=B{1}*PERMUT(B{0}-1,B{2}-1)",
         "Trampa: hay orden (1.ª, 2.ª, 3.ª) → permutaciones; primero se fija la restricción y luego se ordenan las demás."),
        ("3. Exactamente dos financieras",
         "Del universo de 82 acciones, 26 son del sector financiero. Si se eligen 5 acciones distintas al azar, ¿cuál es la probabilidad de que exactamente 2 sean financieras? 4 decimales.",
         [("n", 82), ("Financieras", 26), ("k", 5), ("j", 2)], "=ROUND(_xlfn.HYPGEOM.DIST(B{3},B{2},B{1},B{0},FALSE),4)",
         "Trampa: acciones distintas = sin reemplazo → hipergeométrica: DISTR.HIPERGEOM.N(2;5;26;82;FALSO)."),
        ("4. Árbol de escenarios",
         "En una semana, las tasas suben con probabilidad 0,327. Si suben, el petróleo sube con probabilidad 0,627; si además sube el petróleo, el dólar se fortalece con probabilidad 0,719. ¿Probabilidad de que las tres cosas ocurran juntas? 4 decimales.",
         [("P(tasas suben)", 0.327), ("P(petróleo sube | tasas suben)", 0.627), ("P(dólar fuerte | tasas suben, petróleo sube)", 0.719)], "=ROUND(B{0}*B{1}*B{2},4)",
         "Trampa: las probabilidades de las etapas 2 y 3 son condicionales; la conjunta es el producto del camino."),
        ("5. Valor esperado con unidades",
         "Un portafolio rinde, por semana, 80 pb con probabilidad 0,45, 15 pb con probabilidad 0,35 y −120 pb con probabilidad 0,20. ¿Cuál es su retorno esperado ANUAL en %? (52 semanas). 2 decimales.",
         [("r1 (pb)", 80), ("p1", 0.45), ("r2 (pb)", 15), ("p2", 0.35), ("r3 (pb)", -120), ("p3", 0.2)], "=ROUND((B{0}*B{1}+B{2}*B{3}+B{4}*B{5})/100*52,2)",
         "Trampa: 1 pb = 0,01%. Primero el esperado semanal y luego ×52."),
        ("6. Diversificación",
         "Una acción típica del universo tiene varianza semanal 0,0022 y la covarianza promedio entre dos acciones es 0,00036. ¿Cuál es la volatilidad ANUAL esperada de un portafolio equiponderado de 10 acciones? Responda en % con 2 decimales.",
         [("σ² semanal", 0.0022), ("cov semanal", 0.00036), ("k", 10)], "=ROUND(SQRT((B{0}/B{2}+(1-1/B{2})*B{1})*52)*100,2)",
         "Trampa: la volatilidad se anualiza con RAIZ(52), no con 52."),
    ]
    header(ws, 4, ["Ejercicio", "Dato", "Valor"])
    r = 5
    for name, text, data, formula, trap in ex:
        put(ws, f"A{r}", name, bold=True, fill=SOFT)
        ws.merge_cells(f"A{r}:F{r}")
        r += 1
        put(ws, f"A{r}", text, wrap=True)
        ws.merge_cells(f"A{r}:F{r}")
        ws.row_dimensions[r].height = 58
        r += 1
        cells = []
        for lab, v in data:
            put(ws, f"A{r}", lab)
            put(ws, f"B{r}", v, BLUE, "0.0000" if isinstance(v, float) else "#,##0")
            cells.append(r)
            r += 1
        put(ws, f"A{r}", "Respuesta", bold=True)
        put(ws, f"B{r}", formula.format(*cells), fmt="#,##0.####", bold=True, fill=YELLOW)
        r += 1
        put(ws, f"A{r}", trap, wrap=True)
        font(ws[f"A{r}"], color="B3412E", italic=True)
        ws.merge_cells(f"A{r}:F{r}")
        ws.row_dimensions[r].height = 30
        r += 2
    widths(ws, [48, 16, 14, 14, 14, 14])
    for s in wb.worksheets:
        s.sheet_view.showGridLines = False
    return wb


def main():
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    XL.mkdir(exist_ok=True)
    teoria(m).save(XL / "79_Teoria_Conteo.xlsx")
    esqueleto(m).save(XL / "79_Esqueleto_Carteras.xlsx")


if __name__ == "__main__":
    main()
