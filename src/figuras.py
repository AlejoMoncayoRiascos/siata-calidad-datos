"""Figuras A, B y D, reproducibles con las tablas públicas, sin descargar datos."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm, LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator, FuncFormatter
from .diagnostico import OBJETIVOS, ciclos, diagnosticar, huecos, matriz_367, observaciones

DESTINO = Path("docs/figuras")
TINTA, GRIS = "#13334A", "#405E70"
VERDE, AZUL, OCRE, MORADO = "#00776B", "#205798", "#B45119", "#75539A"
NOMBRES = dict(nivel="803 · Nivel", p1="35 · Lluvia p1", p2="35 · Lluvia p2",
               t="367 · Temperatura", h="367 · Humedad", pr="367 · Presión",
               vv="367 · Viento medio", vv_max="367 · Viento máximo",
               dv="367 · Dirección", dv_max="367 · Dirección del máximo",
               p="367 · Lluvia", radiacion="6004 · Radiación")
UNIDADES = dict(nivel="cm", p1="mm", p2="mm", p="mm", t="°C", h="%", pr="hPa",
                vv="m/s", vv_max="m/s", dv="°", dv_max="°", radiacion="W/m²")
MESES = ["Dic", "Ene", "Feb", "Mar", "Abr"]
DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
ESTILO = {"font.family": "DejaVu Sans", "font.size": 10, "text.color": TINTA,
          "axes.labelcolor": GRIS, "xtick.color": GRIS, "ytick.color": GRIS,
          "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#B9CAD4",
          "axes.titleweight": "bold", "axes.titlesize": 11, "axes.axisbelow": True,
          "xtick.labelsize": 9, "ytick.labelsize": 9, "axes.unicode_minus": True}


def hoja(titulo, bajada, alto, margen=.08):
    f = plt.figure(figsize=(13, alto), facecolor="white")
    f.text(.034, 1-.38/alto, titulo, fontsize=18, fontweight="bold")
    f.text(.035, 1-.68/alto, bajada, fontsize=10.5, color=GRIS)
    f.subplots_adjust(top=1-1.15/alto, bottom=.80/alto, left=margen, right=.97)
    return f


def guardar(f, nombre, pie):
    f.text(.035, .18/f.get_figheight(), "SIATA   /   DIC 2025 – ABR 2026      •      " + pie,
           fontsize=9, color=GRIS)
    f.savefig(DESTINO / (nombre + ".png"), dpi=128, metadata={"Software": "SIATA · src.figuras"})
    plt.close(f)


def numero(x, n=2):
    return f"{x:.{n}f}".replace(".", ",")


def distribuciones(x):
    f = hoja("Distribución de las doce variables",
             "Cada barra cuenta horas completas. En lluvia se separan los ceros. En nivel se muestran también las lecturas extremas.", 10.7)
    gs = f.add_gridspec(4, 3, hspace=.75, wspace=.28, top=.875)
    orden = ("p1", "p2", "p", "nivel", "t", "radiacion", "h", "pr", "vv", "vv_max", "dv", "dv_max")
    for i, v in enumerate(orden):
        ax = f.add_subplot(gs[i//3, i%3])
        y = x[v].dropna()
        detalle = f"n = {len(y)}"
        color = VERDE
        if v in ("p1", "p2", "p"):
            detalle = f"{numero(y.eq(0).mean()*100,1)} % secas  ·  {y.gt(0).sum()} con lluvia"
            y = y[y.gt(0)]
            color = AZUL
        if v in ("dv", "dv_max"):
            # Centrar la clase del norte en 0°. Las direcciones se leen en sentido horario.
            ax.hist((y+22.5) % 360, bins=np.arange(0, 361, 45), color=MORADO, rwidth=.92)
            ax.set_xticks(np.arange(22.5, 360, 45), ["N", "NE", "E", "SE", "S", "SO", "O", "NO"])
        else:
            ax.hist(y, bins=45 if v=="nivel" else 26, color=color, rwidth=.92)
        if v in ("p1", "p2", "p", "nivel"):
            ax.set_yscale("log")
            ax.set_ylim(bottom=.7)
            ax.set_ylabel("Horas · log₁₀", fontsize=9)
        else:
            ax.set_ylabel("Horas", fontsize=9)
        ax.set_title(f"{NOMBRES[v]}  ({UNIDADES[v]})", loc="left", pad=19)
        ax.text(0, 1.04, detalle, transform=ax.transAxes, fontsize=9, color=GRIS)
        ax.grid(axis="y", color="#E2EBEF")
    guardar(f, "distribuciones", "Fuente · series.csv. Escala vertical logarítmica solo en lluvia y nivel. El sector N abarca 337,5° a 22,5°.")


def ausencias():
    tabla = huecos()
    f = hoja("Cuándo faltan mediciones", "Minutos sin valor por mes y hora del reloj de cada archivo. Cada fila de la figura corresponde a una red.", 8.7)
    gs = f.add_gridspec(4, 1, hspace=.74, bottom=.135)
    bordes = [-.5,.5,1.5,5.5,15.5,30.5,60.5,1e6]
    mapa = ListedColormap(["#F0F4F6","#C4E8DE","#80CDBE","#3699A4","#216A85","#244671","#382757"])
    for i,v in enumerate(OBJETIVOS):
        a = f.add_subplot(gs[i])
        z = tabla.loc[v].to_numpy()
        a.imshow(z, cmap=mapa, norm=BoundaryNorm(bordes, mapa.N), aspect="auto")
        a.set_yticks(range(5), MESES)
        a.set_xticks(range(24),[f"{k:02}" for k in range(24)])
        a.set_title(f"{NOMBRES[v]}{' · UTC' if v=='radiacion' else ''}     /     {z.sum():,.0f} min".replace(",", " "), loc='left')
        for j,k in zip(*np.nonzero(z)):
            a.text(k,j,str(int(z[j,k])), color="white" if z[j,k]>5 else TINTA,
                   ha="center", va="center", fontsize=8)
        for b in a.spines.values():
            b.set_visible(False)
    barra = f.add_axes([.25,.064,.56,.02])
    barra.imshow([range(7)], cmap=mapa, aspect="auto")
    barra.set_xticks(range(7), ["0","1","2–5","6–15","16–30","31–60",">60"])
    barra.set_yticks([])
    barra.tick_params(length=0)
    guardar(f,"ausencias","Fuente · horas.csv. El número indica minutos ausentes, no episodios. Una colisión con valor cuenta como presencia para I1.")


def perfiles(x):
    f = hoja("El día típico y las diferencias entre días de la semana",
             "A la izquierda, horas completas. A la derecha, solo días con 24 horas. Las cifras pequeñas indican días disponibles.", 9.9)
    gs = f.add_gridspec(4, 2, width_ratios=(1.35,1), hspace=.65, wspace=.24)
    for j,v in enumerate(OBJETIVOS):
        hora, sem = ciclos(x[v], v)
        a,b = (f.add_subplot(gs[j,i]) for i in range(2))
        unidad = UNIDADES[v]
        reloj = " UTC" if v=="radiacion" else ""
        estad = "Mediana" if v=="nivel" else "Media"
        a.set_title(f"{NOMBRES[v]}    /    {estad} por hora{reloj}", loc="left")
        if v == "p1":
            a.bar(hora.index,hora.valor, color=AZUL, width=.72)
        else:
            a.plot(hora.index,hora.valor,color=VERDE,lw=2.1,marker="o",ms=3)
        a.set_xticks([0,3,6,9,12,15,18,21,23])
        a.set_ylabel(unidad)
        if v=="radiacion":
            a.set_ylim(bottom=0)
        b.set_title({"nivel":"Mediana de medianas diarias","p1":"Media de acumulados diarios"}.get(v,"Media de promedios diarios"),loc="left")
        b.plot(range(7),sem.valor,"o",color=MORADO,ms=7)
        b.set_xticks(range(7),[f"{d}\nn={k}" for d,k in zip(DIAS, sem.n)])
        b.set_ylabel(unidad)
        b.margins(x=.09,y=.25)
        for ax in (a,b):
            ax.grid(axis="y", color="#E2EBEF")
            ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
    guardar(f,"ciclos","Fuente · series.csv. Escalas verticales propias de cada panel. Una diferencia entre días no demuestra una periodicidad semanal.")


def descomposicion(x):
    f = hoja("STL  ·  ¿Qué queda después de retirar la tendencia y el ciclo diario?",
             "Cada fila usa el tramo continuo más largo de una variable, sin rellenar huecos. Las cuatro columnas comparten tiempo y unidad por fila.", 9.2, .072)
    g = hoja("Dependencia temporal antes y después de STL",
             "La autocorrelación parcial descuenta los rezagos intermedios. Cada punto usa el mismo tramo que la descomposición.", 9.7, .075)
    gs = f.add_gridspec(4, 4, wspace=.35, hspace=.78, top=.815)
    grille = g.add_gridspec(4, 2, wspace=.19, hspace=.61, bottom=.115)
    for j,v in enumerate(OBJETIVOS):
        partes, coef = diagnosticar(x[v], v)
        tiempo = np.arange(len(partes))
        fila = f"{NOMBRES[v]}  ({UNIDADES[v]})   ·   {len(partes)} h"
        for k,(nombre,color) in enumerate(zip(partes,[AZUL,VERDE,MORADO,OCRE])):
            ax = f.add_subplot(gs[j,k])
            ax.plot(tiempo, partes[nombre], color=color, lw=.86)
            ax.set_xlim(0,len(partes)-1)
            ax.set_xticks([0,(len(partes)-1)//2,len(partes)-1],
                          ["0",str((len(partes)-1)//2),str(len(partes)-1)+" h"])
            ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
            ax.grid(axis="y", color="#E2EBEF")
            if j==0:
                ax.set_title(["Observada","Tendencia","Ciclo de 24 h","Residuo"][k], pad=28)
            if k==0:
                a,b = [t.strftime("%d/%m/%y %H h") for t in (partes.index[0],partes.index[-1])]
                ax.text(0,1.09,f"{fila}    /    {a} – {b}",transform=ax.transAxes,
                        fontsize=10,fontweight="bold")
        for k,clave in enumerate(("acf","pacf")):
            ax = g.add_subplot(grille[j,k])
            ax.set_title(f"{NOMBRES[v]}   ·   {clave.upper()}   /   {len(partes)} horas",loc="left")
            ax.axhline(0, color=GRIS, lw=.8)
            ax.axvline(24, color="#98A9B5", lw=1, ls="--")
            ax.plot(coef.index,coef[clave+"_serie"],"o-",ms=3,color=AZUL,label="Observada",lw=1.3)
            ax.plot(coef.index,coef[clave+"_resto"],"d--",ms=3,color=OCRE,label="Residuo STL",lw=1.2)
            ax.set_ylim(-1.05,1.05)
            ax.set_xlim(.4,48.6)
            ax.set_xticks([1,6,12,18,24,30,36,42,48])
            ax.set_yticks([-1,-.5,0,.5,1])
            ax.grid(axis="y",color="#E2EBEF")
    g.legend(*ax.get_legend_handles_labels(), ncol=2, loc="lower center", bbox_to_anchor=(.5,.039),frameon=False)
    guardar(f,"stl","Fuente · series.csv. Eje horizontal en horas desde el inicio. STL robusta salvo en lluvia, donde los pulsos son parte de la señal.")
    guardar(g,"acf_pacf","Fuente · series.csv. Rezago en horas. La línea vertical indica 24 horas. Son diagnósticos descriptivos sin prueba de significancia.")


def correlaciones(x):
    r = matriz_367(x)
    f = hoja("367  ·  Relaciones entre variables meteorológicas",
             f"Spearman en {r['n']:,} horas completas comunes. A la derecha se resta a cada variable la media de su hora del día.".replace(","," "), 6.95)
    gs = f.add_gridspec(1,2, left=.075,right=.96,bottom=.21,top=.795,wspace=.22)
    cmap = LinearSegmentedColormap.from_list("rho",["#A23B18","#F4C7A0","#F7F9FA","#A2D6D6","#075371"])
    for k,clave in enumerate(("original","sin_ciclo")):
        ax=f.add_subplot(gs[k])
        a=np.array(r[clave])
        im=ax.imshow(a,cmap=cmap,vmin=-1,vmax=1,aspect='auto')
        ax.set_xticks(range(6),r["columnas"])
        ax.set_yticks(range(6),r["columnas"])
        ax.set_title(["Agregados originales", "Sin ciclo diario medio"][k],loc='left',pad=10)
        for (i,j), valor in np.ndenumerate(a):
            ax.text(j,i,numero(valor),ha="center",va="center",fontsize=11,
                    fontweight="bold" if abs(valor)>.65 else "normal",
                    color="white" if abs(valor)>.68 else TINTA)
        for b in ax.spines.values():
            b.set_visible(False)
    f.colorbar(im,cax=f.add_axes([.24,.117,.52,.027]),orientation="horizontal",
               ticks=[-1,-.5,0,.5,1],format=FuncFormatter(lambda v,_:numero(v,1)))
    f.text(.5,.06,"t  temperatura     ·     h  humedad     ·     pr  presión     ·     vv  viento medio     ·     vv_max  máximo     ·     p  precipitación", ha="center",fontsize=9)
    guardar(f,"spearman_367","Fuente · series.csv. Las direcciones del viento requieren distancia circular y se analizan aparte.")


def ejecutar():
    DESTINO.mkdir(exist_ok=True,parents=True)
    x = observaciones()
    with plt.rc_context(ESTILO):
        distribuciones(x)
        ausencias()
        perfiles(x)
        descomposicion(x)
        correlaciones(x)


if __name__ == "__main__":
    ejecutar()
