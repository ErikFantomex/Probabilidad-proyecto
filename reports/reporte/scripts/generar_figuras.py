"""Genera las figuras del reporte y las cifras derivadas que se citan en el texto.

Uso (desde cualquier carpeta):
    python reports/reporte/scripts/generar_figuras.py

Entradas:
    reports/presentación/datos_mma.js     peleas con cuota de apertura (exportar_datos.py)
    reports/monte_carlo_favorites.csv     resumen de la prueba de calibración (monte_carlo.py)
Salidas:
    reports/reporte/figuras/*.pdf
    reports/reporte/figuras/cifras.txt    números que se usan en el texto
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
REPORTE = HERE.parent
REPORTS = REPORTE.parent
FIG = REPORTE / "figuras"
FIG.mkdir(exist_ok=True)

BLUE, BLUE_SOFT, RUST, INK, INK_SOFT = "#2f6690", "#d6e3ee", "#b23a17", "#2b2b2b", "#5a5a5a"
TEXTWIDTH = 6.5  # pulgadas, igual al ancho de texto de main.tex
Z = {90: 1.6449, 95: 1.96, 99: 2.5758}
P_PI = np.pi / 4
SIG_PI = 4 * np.sqrt(P_PI * (1 - P_PI))

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Latin Modern Roman", "CMU Serif", "Computer Modern Roman", "DejaVu Serif"],
    "mathtext.fontset": "cm",
    "axes.formatter.use_mathtext": True,
    "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.edgecolor": INK_SOFT, "axes.linewidth": .6, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": INK_SOFT, "ytick.color": INK_SOFT, "axes.labelcolor": INK, "text.color": INK,
    "legend.frameon": False, "savefig.bbox": "tight", "savefig.pad_inches": .02,
})

cifras = []


def nota(texto):
    cifras.append(texto)
    print(texto)


def panel(ax, letra, x=0.0):
    ax.set_title(f"({letra})", loc="left", x=x, fontsize=9, fontweight="bold", color=INK)


def normal_pdf(x, mu, sd):
    return np.exp(-.5 * ((x - mu) / sd) ** 2) / (sd * np.sqrt(2 * np.pi))


# ---------------------------------------------------------------------------
# Figura 1 · TLC y tasa de convergencia
# ---------------------------------------------------------------------------
def figura_tlc_error(rng):
    fig, axes = plt.subplots(1, 3, figsize=(TEXTWIDTH, 1.9), gridspec_kw={"width_ratios": [1, 1, 1.25]})
    for ax, n, letra in [(axes[0], 1, "a"), (axes[1], 30, "b")]:
        medias = rng.exponential(1, size=(5000, n)).mean(axis=1)
        sd = 1 / np.sqrt(n)
        hi = 6 if n == 1 else 1 + 4.2 * sd
        lo = 0 if n == 1 else 1 - 4.2 * sd
        ax.hist(medias, bins=40, range=(lo, hi), density=True, color=BLUE, alpha=.85, edgecolor="white", lw=.3)
        x = np.linspace(lo, hi, 300)
        ax.plot(x, normal_pdf(x, 1, sd), color=RUST, lw=1.4)
        ax.set_xlabel(r"$\bar X_n$")
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        panel(ax, letra)
        # n=1 deja libre la esquina derecha; n=30 (centrada) la izquierda. Las desviaciones van en el texto.
        x_txt, ha = (.97, "right") if n == 1 else (.03, "left")
        ax.text(x_txt, .95, f"$n={n}$", transform=ax.transAxes, ha=ha, va="top", fontsize=8, color=INK_SOFT)
        nota(f"TLC exponencial n={n}: de observada {medias.std(ddof=1):.4f}, teórica {sd:.4f}")

    ax = axes[2]
    Ns = np.unique(np.round(np.logspace(1, 6, 16)).astype(int))
    for N in Ns:
        # Contar puntos dentro del círculo equivale a una Binomial(N, π/4).
        est = 4 * rng.binomial(N, P_PI, size=30) / N
        ax.scatter(np.full(30, N), np.abs(est - np.pi), s=4, color=BLUE, alpha=.45, lw=0)
    x = np.logspace(1, 6, 50)
    ax.plot(x, SIG_PI / np.sqrt(x), color=RUST, lw=1.4, label=r"$\sigma/\sqrt{N}$")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_ylim(1e-5, 3)
    ax.set_xlabel("$N$ (puntos)"); ax.set_ylabel(r"$|\hat\pi_N-\pi|$")
    ax.legend(loc="lower left")
    panel(ax, "c")
    fig.tight_layout(w_pad=1.2)
    fig.savefig(FIG / "fig_tlc_error.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figura 2 · Estimación de π: trayectoria con IC y cobertura
# ---------------------------------------------------------------------------
def figura_pi(rng):
    fig, axes = plt.subplots(1, 2, figsize=(TEXTWIDTH, 2.05), gridspec_kw={"width_ratios": [1.6, 1]})

    ax = axes[0]
    N = 100_000
    u, v = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
    dentro = (u * u + v * v <= 1).astype(float)
    n = np.arange(1, N + 1)
    p = np.cumsum(dentro) / n
    est = 4 * p
    hw = 1.96 * 4 * np.sqrt(p * (1 - p) / n)
    # Se grafican ~1,500 puntos espaciados logarítmicamente para que el PDF no pese de más.
    m = np.unique(np.round(np.logspace(np.log10(20), np.log10(N), 1500)).astype(int)) - 1
    ax.fill_between(n[m], (est - hw)[m], (est + hw)[m], color=BLUE_SOFT, lw=0, label="IC 95 %")
    ax.plot(n[m], est[m], color=BLUE, lw=1, label=r"$\hat\pi_N$")
    ax.axhline(np.pi, color=RUST, lw=1, ls="--", label=r"$\pi$")
    ax.set_xscale("log"); ax.set_ylim(2.6, 3.7)
    ax.set_xlabel("$N$ (puntos)"); ax.set_ylabel("estimación")
    ax.legend(loc="upper right", ncol=3)
    panel(ax, "a")
    for k in (1_000, 100_000):
        nota(f"pi N={k}: {est[k - 1]:.4f} ± {hw[k - 1]:.4f}")

    # (b) Los primeros 1,000 puntos de la misma simulación de (a): dentro y fuera del círculo.
    ax = axes[1]
    k = 1000
    d = dentro[:k].astype(bool)
    ax.scatter(u[:k][d], v[:k][d], s=2.2, color=BLUE, lw=0, label=f"dentro ({d.sum()})")
    ax.scatter(u[:k][~d], v[:k][~d], s=2.2, color=RUST, lw=0, label=f"fuera ({(~d).sum()})")
    t = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(t), np.sin(t), color=INK, lw=.9)
    ax.plot([-1, 1, 1, -1, -1], [-1, -1, 1, 1, -1], color=INK_SOFT, lw=.7)
    ax.set_aspect("equal"); ax.set_xlim(-1.02, 1.02); ax.set_ylim(-1.02, 1.02)
    ax.axis("off")
    ax.text(1.08, .5, f"$N={k}$\n{d.sum()} dentro\n{(~d).sum()} fuera\n\n"
            f"$\\hat\\pi={est[k - 1]:.3f}$\n$\\;\\;\\pm\\,{hw[k - 1]:.3f}$",
            transform=ax.transAxes, va="center", ha="left", fontsize=8, color=INK, linespacing=1.4)
    panel(ax, "b")
    nota(f"Círculo (b): {d.sum()} de {k} dentro, pi = {est[k - 1]:.4f} ± {hw[k - 1]:.4f}")

    # Una tanda de 100 intervalos con N=1000 (se cita en el texto; mantiene la secuencia aleatoria).
    N, R = 1000, 100
    p = rng.binomial(N, P_PI, size=R) / N
    hw = 1.96 * 4 * np.sqrt(p * (1 - p) / N)
    nota(f"Cobertura en una tanda (N=1000, 100 intervalos): {np.sum(np.abs(4 * p - np.pi) <= hw)}")
    fig.tight_layout(w_pad=1.5)
    fig.savefig(FIG / "fig_pi.pdf")
    plt.close(fig)

    # Cobertura de largo plazo con muchas réplicas
    for N in (100, 1000, 10_000):
        for conf in (90, 95, 99):
            p = rng.binomial(N, P_PI, size=100_000) / N
            hw = Z[conf] * 4 * np.sqrt(p * (1 - p) / N)
            cov = np.mean(np.abs(4 * p - np.pi) <= hw)
            nota(f"Cobertura N={N} conf={conf}: {cov:.4f}")


# ---------------------------------------------------------------------------
# Figura 3 · UFC: distribución nula y calibración por grupo
# ---------------------------------------------------------------------------
def leer_peleas():
    texto = (REPORTS / "presentación" / "datos_mma.js").read_text(encoding="utf-8")
    datos = json.loads(texto[texto.index("{"):texto.rstrip().rindex("}") + 1])
    return pd.DataFrame(datos["fights"], columns=datos["columns"])


def figura_ufc(rng):
    peleas = leer_peleas()
    resumen = pd.read_csv(REPORTS / "monte_carlo_favorites.csv")
    bandas = [.5, .6, .7, .8, 1.0]
    etiquetas = list(resumen.band[:4])
    peleas["banda"] = pd.cut(peleas.probabilidad, bandas, labels=etiquetas, include_lowest=True)
    nota(f"UFC: {len(peleas)} peleas, {peleas.fecha.min()} a {peleas.fecha.max()}")

    # Verificación analítica: la suma de Bernoulli independientes es Poisson-binomial
    for banda, g in [*peleas.groupby("banda", observed=True), ("Todas", peleas)]:
        mu = g.probabilidad.sum()
        sd = np.sqrt((g.probabilidad * (1 - g.probabilidad)).sum())
        obs = g.gano_favorito.sum()
        nota(f"{banda}: n={len(g)} obs={obs} media={mu:.1f} de={sd:.2f} "
             f"rango normal={mu - 1.96 * sd:.0f}-{mu + 1.96 * sd:.0f} z={(obs - mu) / sd:.2f}")

    fig, axes = plt.subplots(1, 2, figsize=(TEXTWIDTH, 2.1), gridspec_kw={"width_ratios": [1, 1.1]})

    ax = axes[0]
    g = peleas[peleas.banda == "70–80 %"]
    probs = g.probabilidad.to_numpy()
    sims = (rng.random((20_000, len(probs))) < probs).sum(axis=1)
    lo, hi = np.percentile(sims, [2.5, 97.5])
    obs = int(g.gano_favorito.sum())
    bins = np.arange(sims.min() - .5, max(sims.max(), obs) + 1.5, 4)
    alto = np.histogram(sims, bins=bins)[0].max() * 1.08
    ax.fill_between([lo, hi], 0, alto, color=BLUE_SOFT, lw=0, label="rango 95 %")
    ax.hist(sims, bins=bins, color=BLUE, alpha=.9, edgecolor="white", lw=.3, label="historias simuladas")
    ax.axvline(obs, color=RUST, lw=1.8, label=f"realidad ({obs})")
    ax.set_xlabel("victorias de favoritos, grupo 70–80 %")
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlim(sims.min() - 5, obs + 12)
    ax.set_ylim(0, alto * 1.6)
    ax.legend(loc="upper left", fontsize=7, handlelength=1.2, borderaxespad=.1)
    panel(ax, "a")

    ax = axes[1]
    filas = resumen.iloc[::-1].reset_index(drop=True)
    for i, r in filas.iterrows():
        lo_p, hi_p = r.simulated_95_low / r.fights, r.simulated_95_high / r.fights
        ax.add_patch(plt.Rectangle((100 * lo_p, i - .28), 100 * (hi_p - lo_p), .56,
                                   facecolor=BLUE_SOFT, edgecolor=BLUE, lw=.8))
        ax.plot([100 * r.expected_wins / r.fights] * 2, [i - .28, i + .28], color=BLUE, lw=1.2)
        ax.plot(100 * r.observed_win_rate, i, "o", color=RUST, ms=4.5)
        ax.text(101, i, f"$p={r.p_value:.4f}$", va="center", fontsize=7.2, color=INK_SOFT)
    ax.set_yticks(range(len(filas)))
    ax.set_yticklabels([f"{b} ({n:,})" for b, n in zip(filas.band, filas.fights)])
    ax.set_xlim(50, 109); ax.set_ylim(-.6, len(filas) - .4)
    ax.set_xticks([50, 60, 70, 80, 90, 100])
    ax.set_xlabel("victorias de favoritos (%)")
    ax.plot([], [], "s", color=BLUE_SOFT, mec=BLUE, label="rango 95 % bajo $H_0$")
    ax.plot([], [], "o", color=RUST, ms=4.5, label="observado")
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1), ncol=2, fontsize=7, borderaxespad=.2)
    panel(ax, "b", x=-.48)
    fig.tight_layout(w_pad=1.5)
    fig.savefig(FIG / "fig_ufc.pdf")
    plt.close(fig)


def tamanos_muestra():
    problemas = [("pi", SIG_PI), ("dados", np.sqrt(1 / 12 * 11 / 12)),
                 ("Steveson", np.sqrt(.904 * .096)), ("peor caso", .5)]
    for nombre, s in problemas:
        ns = {c: int(np.ceil((Z[c] * s / .01) ** 2)) for c in Z}
        nota(f"N(eps=0.01) {nombre} sigma={s:.4f}: {ns}")
    nota(f"N pi eps=0.001 95%: {int(np.ceil((1.96 * SIG_PI / .001) ** 2))}")
    nota(f"N pi eps=0.005 95%: {int(np.ceil((1.96 * SIG_PI / .005) ** 2))}")


def main():
    rng = np.random.default_rng(42)
    tamanos_muestra()
    figura_tlc_error(rng)
    figura_pi(rng)
    figura_ufc(rng)
    (FIG / "cifras.txt").write_text("\n".join(cifras) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
