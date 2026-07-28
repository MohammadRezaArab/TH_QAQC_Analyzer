from pathlib import Path

import matplotlib.pyplot as plt


# General figure settings
DEFAULT_DPI = 300

DEFAULT_FIGSIZE_WIDE = (12, 5.5)
DEFAULT_FIGSIZE_STANDARD = (8, 6)
DEFAULT_FIGSIZE_TALL = (10, 7)


# Shared professional color palette
COLOR_ACCEPTABLE = '#5DADE2'
COLOR_WARNING = '#E6A23C'
COLOR_FAIL = '#D1495B'

COLOR_TECH_BLUE = '#4C78A8'
COLOR_NEUTRAL_DARK = '#555555'
COLOR_EDGE = '#2F2F2F'
COLOR_GRID = '#9E9E9E'


# Transparency and line settings
BAR_ALPHA = 0.58
SCATTER_ALPHA = 0.82
GRID_ALPHA = 0.22
TEXT_ALPHA = 0.90

BAR_EDGE_WIDTH = 0.50
SCATTER_EDGE_WIDTH = 0.55

TARGET_LINE_WIDTH = 0.90
WARNING_LINE_WIDTH = 1.20
FAIL_LINE_WIDTH = 1.40
REFERENCE_LINE_WIDTH = 1.15


# Marker settings
MARKER_ACCEPTABLE = 'o'
MARKER_WARNING = 's'
MARKER_FAIL = '^'

MARKER_SIZE_STANDARD = 58
MARKER_SIZE_TH = 52


STATUS_COLORS = {
    'Acceptable': COLOR_ACCEPTABLE,
    'Warning': COLOR_WARNING,
    'Fail': COLOR_FAIL
}


STATUS_MARKERS = {
    'Acceptable': MARKER_ACCEPTABLE,
    'Warning': MARKER_WARNING,
    'Fail': MARKER_FAIL
}


TH_ZONE_COLORS = {
    'Inside 90%': COLOR_ACCEPTABLE,
    'Between 90% and 99%': COLOR_WARNING,
    'Outside 99%': COLOR_FAIL
}


TH_ZONE_MARKERS = {
    'Inside 90%': MARKER_ACCEPTABLE,
    'Between 90% and 99%': MARKER_WARNING,
    'Outside 99%': MARKER_FAIL
}


def apply_common_axes_style(
    ax,
    grid_axis: str = 'y',
    grid_which: str = 'major'
):
    ax.grid(
        True,
        axis=grid_axis,
        which=grid_which,
        linewidth=0.45,
        alpha=GRID_ALPHA,
        color=COLOR_GRID
    )

    ax.set_axisbelow(True)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    ax.tick_params(
        axis='both',
        labelsize=8
    )


def add_footer(
    fig,
    text: str,
    y_position: float = 0.01,
    fontsize: int = 8
):
    fig.text(
        0.5,
        y_position,
        text,
        ha='center',
        fontsize=fontsize,
        alpha=TEXT_ALPHA
    )


def save_figure(
    fig,
    output_path: str,
    tight_rect: list[float] | None = None
):
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    if tight_rect is None:
        tight_rect = [0, 0.08, 1, 1]

    fig.tight_layout(rect=tight_rect)
    fig.savefig(output_file, dpi=DEFAULT_DPI)
    plt.close(fig)

    return str(output_file)
