# Reporte: Método de Monte Carlo y control probabilístico del error

Artículo de 5 páginas que resume la presentación de [`../presentación/`](../presentación/index.html). El entregable es `main.pdf`.

## Estructura

```
reporte/
├── main.tex                 preámbulo, título y orden de las secciones
├── secciones/
│   ├── 00-resumen.tex
│   ├── 01-introduccion.tex
│   ├── 02-metodo.tex          planteamiento, propiedades (LGN, TLC) y componentes
│   ├── 03-control-error.tex   tamaño de muestra, IC, cobertura, limitaciones
│   ├── 04-aplicacion-ufc.tex  prueba de calibración de cuotas por simulación
│   └── 05-conclusiones.tex
├── figuras/                 PDFs generados por el script y cifras.txt
├── scripts/generar_figuras.py
├── referencias.bib
└── .latexmkrc               pdflatex + biber
```

## Compilar

Requiere una distribución LaTeX con `latexmk` y `biber` (MiKTeX o TeX Live).

```
cd reports/reporte
latexmk main.tex        # genera main.pdf
latexmk -c              # borra los auxiliares
```

## Regenerar figuras

Las figuras usan los mismos datos que la presentación: `../presentación/datos_mma.js` y `../monte_carlo_favorites.csv`. El script usa la semilla 42 y escribe en `figuras/cifras.txt` los números que se citan en el texto (coberturas, tamaños de muestra, verificación Poisson-binomial).

```
python reports/reporte/scripts/generar_figuras.py
```

Si cambian los datos (`monte_carlo.py`, `exportar_datos.py`), hay que actualizar a mano la tabla 2 y las cifras del texto.
