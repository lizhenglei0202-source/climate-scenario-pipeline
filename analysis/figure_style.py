"""Nature-style figure tokens and helpers for the climate scenario paper.

Usage:
    from figure_style import (
        apply_nature_style, panel_label, save_fig,
        SCENARIO, WG, MODEL, PAIRED,
        DIVERGING_8, SEQ_ORANGE, DIVERGING_CMAP, SEQ_ORANGE_CMAP,
        AR6_CAT_COLORS, WIDTH_MM,
    )

    apply_nature_style()
    fig, axes = plt.subplots(1, 2, figsize=mm_to_in(WIDTH_MM['double'], 90))
    ...
    panel_label(axes[0], 'a'); panel_label(axes[1], 'b')
    save_fig(fig, 'Fig2_pipeline_validation')
"""

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from pathlib import Path

FIG_DIR = Path(__file__).resolve().parent

WIDTH_MM = {'single': 89, '1.5col': 120, 'double': 183}
MAX_HEIGHT_MM = 247

DIVERGING_8 = ['#599CB4', '#92B5CA', '#AECFD4', '#CCE4EF',
               '#F5DFDB', '#EDB8B0', '#E69191', '#C25759']

AR6_CAT_COLORS = {f'C{i+1}': DIVERGING_8[i] for i in range(8)}

SCENARIO = {'SSP': '#599CB4', 'RCP': '#DAA87C',
            'SRES': '#7C9895', 'Custom': '#AEB2D1'}

WG = {'WGI': '#377483', 'WGII': '#4F845C', 'WGIII': '#B83945'}

MODEL = {'OpenAI': '#599CB4', 'DeepSeek': '#4F845C', 'Kimi': '#DAA87C'}

PAIRED = {'AR6': '#377483', 'Literature': '#C25759'}

SEQ_ORANGE = ['#F5DFDB', '#EDB8B0', '#E69191', '#C25759']
SEQ_TEAL = ['#CCE4EF', '#AECFD4', '#92B5CA', '#599CB4']

GREY_NEUTRAL = '#6C757D'
TEXT = '#212529'
AXIS = '#212529'

DIVERGING_CMAP = LinearSegmentedColormap.from_list('cc_diverge', DIVERGING_8, N=256)
SEQ_ORANGE_CMAP = LinearSegmentedColormap.from_list('cc_orange', ['#FFFFFF'] + SEQ_ORANGE, N=256)
SEQ_TEAL_CMAP = LinearSegmentedColormap.from_list('cc_teal', ['#FFFFFF'] + SEQ_TEAL, N=256)
AR6_CAT_CMAP = ListedColormap(DIVERGING_8, name='ar6_c1_c8')


def mm_to_in(*mm_values):
    return tuple(v / 25.4 for v in mm_values)


def apply_nature_style():
    """Set rcParams to Nature house style. Call once at script top."""
    mpl.rcParams.update({
        'font.family': ['Times New Roman', 'Times', 'DejaVu Serif'],
        # keep in-text maths (°C, CO2 subscripts, italics) in the same Times face
        'mathtext.fontset': 'custom',
        'mathtext.rm': 'Times New Roman',
        'mathtext.it': 'Times New Roman:italic',
        'mathtext.bf': 'Times New Roman:bold',
        'mathtext.default': 'regular',
        'font.size': 7,
        'axes.titlesize': 8,
        'axes.labelsize': 7,
        'xtick.labelsize': 6,
        'ytick.labelsize': 6,
        'legend.fontsize': 5,
        'legend.title_fontsize': 5.5,
        'figure.titlesize': 8,

        'axes.linewidth': 0.5,
        'axes.edgecolor': AXIS,
        'axes.labelcolor': TEXT,
        'text.color': TEXT,
        'xtick.color': AXIS,
        'ytick.color': AXIS,

        'axes.spines.top': True,
        'axes.spines.right': True,
        'axes.spines.bottom': True,
        'axes.spines.left': True,
        'axes.grid': False,

        'xtick.direction': 'out',
        'ytick.direction': 'out',
        'xtick.major.size': 2.5,
        'ytick.major.size': 2.5,
        'xtick.major.width': 0.5,
        'ytick.major.width': 0.5,
        'xtick.minor.size': 1.5,
        'ytick.minor.size': 1.5,

        'lines.linewidth': 0.9,
        'lines.markersize': 3.5,
        'patch.linewidth': 0.5,

        'legend.frameon': False,
        'legend.facecolor': 'none',
        'legend.edgecolor': 'none',
        'legend.borderaxespad': 0.3,
        'legend.handlelength': 1.2,
        'legend.handletextpad': 0.5,
        'legend.columnspacing': 1.0,

        'figure.dpi': 150,
        'savefig.dpi': 300,
        'savefig.bbox': 'tight',
        'savefig.pad_inches': 0.02,
        'pdf.fonttype': 42,
        'ps.fonttype': 42,
        'svg.fonttype': 'none',
    })


def panel_label(ax, letter, x=-0.14, y=1.04, **kwargs):
    """Nature-style panel label: bold lowercase, left-top, no brackets."""
    ax.text(x, y, letter,
            transform=ax.transAxes,
            fontsize=8, fontweight='bold',
            ha='left', va='bottom',
            color=TEXT, **kwargs)


def save_fig(fig, name, out_dir=None, formats=('pdf', 'png')):
    """Save figure with matching basename.

    PNGs land in `out_dir` (default = `figures/`).
    SVGs always go to `figures/svg-fig/` regardless of `out_dir`, so
    the editable vector copies are kept side-by-side with the PNGs.
    """
    out_dir = Path(out_dir) if out_dir else FIG_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_dir = FIG_DIR / 'svg-fig'
    svg_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for ext in formats:
        target_dir = svg_dir if ext == 'svg' else out_dir
        p = target_dir / f'{name}.{ext}'
        fig.savefig(p, format=ext)
        paths.append(p)
    return paths


def despine(ax, keep=('left', 'bottom')):
    for side, spine in ax.spines.items():
        spine.set_visible(side in keep)


def thousands_formatter(x, _pos):
    return f'{int(x):,}' if abs(x) >= 1000 else f'{x:g}'
