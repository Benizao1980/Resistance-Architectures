"""Presentation-only settings; never consumed by coordinate calculations."""
import math
import re

PALETTES = {
    'classic': ('#247b8a', '#896ca7', '#a5adb5'),
    'muted': ('#4f7f86', '#8b789a', '#a4a9ae'),
    'earth': ('#667f70', '#b28a6a', '#a7a4a0'),
}


def normalize_style(settings=None):
    if settings is not None and not isinstance(settings,dict):raise ValueError('style must be a mapping')
    settings = dict(settings or {})
    allowed = {'palette', 'labels', 'width_mm', 'height_mm', 'label_size_pt', 'label_wrap', 'font_family', 'show_title', 'show_legend', 'show_footnotes'}
    if set(settings) - allowed:
        raise ValueError('unknown figure style setting')
    result = dict(palette='muted', labels='all', width_mm=180, height_mm=None,
                  label_size_pt=None, label_wrap=16, font_family='Arial, sans-serif',
                  show_title=True, show_legend=True, show_footnotes=True)
    result.update(settings)
    if not isinstance(result['palette'],str) or result['palette'] not in PALETTES or result['labels'] not in ('all', 'anchors', 'none'):
        raise ValueError('choose classic/muted/earth palette and all/anchors/none labels')
    if any(type(result[key]) is not bool for key in ('show_title','show_legend','show_footnotes')):
        raise ValueError('title, legend and footnote settings must be boolean')
    for key, lo, hi in [('width_mm', 90, 400), ('height_mm', 30, 2000), ('label_size_pt', 5, 14)]:
        value = result[key]
        if value is None and key != 'width_mm':
            continue
        if type(value) not in (int, float) or not math.isfinite(value) or not lo <= value <= hi:
            raise ValueError(f'{key} must be between {lo} and {hi}')
    if type(result['label_wrap']) is not int or not 8 <= result['label_wrap'] <= 40:
        raise ValueError('label_wrap must be an integer from 8 to 40')
    if not isinstance(result['font_family'], str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9 ,_-]{0,79}', result['font_family']):
        raise ValueError('use a plain font family name; fonts must be installed locally')
    return result
