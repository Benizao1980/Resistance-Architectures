"""Optional actual exporter: no network/resources; physical dimensions and pixel counts."""
from pathlib import Path
import hashlib,json,struct
import pytest
pytest.importorskip('cairosvg',reason='optional figure tests require resistarch[export]')
from resistarch.figure_export import export_figure

SVG=b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 500"><rect width="1000" height="500" fill="white"/><text x="50" y="100">Synthetic text</text></svg>'

@pytest.mark.parametrize('dpi',[300,600])
def test_actual_exports_dimensions_determinism_and_input_preservation(tmp_path,dpi):
    p=tmp_path/'source.svg';p.write_bytes(SVG)
    r=export_figure(p,tmp_path/'a',width_mm=180,dpi=dpi);assert r['valid'],r
    png=(tmp_path/'a/figure.png').read_bytes();assert png[:8]==b'\x89PNG\r\n\x1a\n'
    assert struct.unpack('>II',png[16:24])==tuple(r['png_pixels'])
    assert r['png_pixels'][0]==round(180/25.4*dpi)
    from PIL import Image
    with Image.open(tmp_path/'a/figure.png') as image:assert abs(image.info['dpi'][0]-dpi)<.02
    assert (tmp_path/'a/figure.pdf').read_bytes().startswith(b'%PDF-')
    assert p.read_bytes()==SVG
    assert export_figure(p,tmp_path/'b',['png'],180,dpi)['valid']
    assert png==(tmp_path/'b/figure.png').read_bytes()
    for name,h in r['output_sha256'].items():assert hashlib.sha256((tmp_path/'a'/name).read_bytes()).hexdigest()==h
    with pytest.raises(FileExistsError):export_figure(p,tmp_path/'a')


@pytest.mark.parametrize('payload',[
    b'<svg xmlns="http://www.w3.org/2000/svg"/>',
    SVG.replace(b'<rect',b'<image href="https://example.org/private"/><rect'),
    b'<!DOCTYPE svg [<!ENTITY x "bad">]>'+SVG,
    SVG.replace(b'1000 500',b'1000 9999999'),
    SVG.replace(b'<rect',b'<use href="file:///etc/passwd"/><rect'),
])
def test_malformed_or_external_svg_fails_with_receipt(tmp_path,payload):
    p=tmp_path/'source.svg';p.write_bytes(payload)
    r=export_figure(p,tmp_path/'out');assert not r['valid'] and r['errors']
    assert sorted(x.name for x in (tmp_path/'out').iterdir())==['receipt.json']


def test_export_preserves_declared_physical_width_by_default(tmp_path):
    p=tmp_path/'source.svg';p.write_bytes(SVG.replace(b'viewBox=',b'width="240mm" viewBox='))
    r=export_figure(p,tmp_path/'out',['png'])
    assert r['valid'] and r['width_mm']==240 and r['png_pixels'][0]==round(240/25.4*300)


def test_established_library_svg_with_internal_css_exports(tmp_path):
    source=Path(__file__).resolve().parents[1]/'examples/annotations/figures/pygenomeviz.svg'
    r=export_figure(source,tmp_path/'out')
    assert r['valid'],r


def test_explicit_page_height_and_fractional_pixels_are_preserved(tmp_path):
    from PIL import Image
    p=tmp_path/'page.svg';p.write_bytes(SVG.replace(b'viewBox=',b'width="180mm" height="121mm" viewBox='))
    r=export_figure(p,tmp_path/'out',['png'])
    assert r['valid'] and r['height_mm']==pytest.approx(121)
    with Image.open(tmp_path/'out/figure.png') as image:assert list(image.size)==r['png_pixels']
