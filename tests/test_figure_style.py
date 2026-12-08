"""Visual settings cannot change evidence tables, identities or native intervals."""
from pathlib import Path
import importlib.util,json
import xml.etree.ElementTree as ET
import pytest
from resistarch.comparative import write_comparison
from resistarch.figure_style import normalize_style

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def dense(tmp_path):
    spec=importlib.util.spec_from_file_location('dense_example',ROOT/'examples/figures/dense.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.make_inputs(tmp_path/'input')


def test_style_tables_glyph_coordinates_and_label_density(dense,tmp_path):
    glyphs=[];tables=[];counts=[]
    for labels,palette,width,size in [('all','muted',240,8),('anchors','earth',180,9),('none','classic',210,7)]:
        out=tmp_path/labels
        r=write_comparison(dense,out,450,dict(palette=palette,labels=labels,width_mm=width,label_size_pt=size));assert r['valid'],r
        tables.append({p.name:p.read_bytes() for p in out.glob('*.tsv')})
        root=ET.parse(out/'neighbourhoods.svg').getroot()
        assert root.get('width')==f'{width}mm'
        polys=root.findall('.//{*}polygon')
        glyphs.append(sorted(tuple(n.get(k) for k in ('data-evidence-id','data-native-start','data-native-end','data-offset-start','data-offset-end','data-strand'))+(tuple(point.split(',')[0] for point in n.get('points').split()),) for n in polys))
        counts.append(len(root.findall('.//{*}text')))
    assert tables[0]==tables[1]==tables[2]
    assert glyphs[0]==glyphs[1]==glyphs[2] and len(glyphs[0])>=75
    assert counts[0]>counts[1]>counts[2]


def test_dense_determinism_and_height_gate(dense,tmp_path):
    style=dict(palette='earth',labels='all',width_mm=180,label_size_pt=8)
    for name in ('a','b'):assert write_comparison(dense,tmp_path/name,450,style)['valid']
    assert (tmp_path/'a/neighbourhoods.svg').read_bytes()==(tmp_path/'b/neighbourhoods.svg').read_bytes()
    r=write_comparison(dense,tmp_path/'too-short',450,dict(style,height_mm=30))
    assert not r['valid'] and not (tmp_path/'too-short/neighbourhoods.svg').exists()


@pytest.mark.parametrize('style',[{'width_mm':float('nan')},{'labels':'hide_features'},{'palette':'unknown'},{'font_family':'x" onload="x'},{'label_wrap':0},{'label_size_pt':99},{'unused':1}])
def test_invalid_style(style):
    with pytest.raises(ValueError):normalize_style(style)


def test_missing_export_dependency_has_actionable_receipt(tmp_path,monkeypatch):
    import sys
    from resistarch.figure_export import export_figure
    monkeypatch.setitem(sys.modules,'cairosvg.surface',None)
    p=tmp_path/'source.svg';p.write_text('<svg/>')
    r=export_figure(p,tmp_path/'out')
    assert not r['valid'] and 'resistarch[export]' in r['errors'][0]
    assert sorted(x.name for x in (tmp_path/'out').iterdir())==['receipt.json']


@pytest.mark.parametrize('title,legend,footnotes',[(a,b,c) for a in (True,False) for b in (True,False) for c in (True,False)])
def test_compact_controls_preserve_tables_coordinates_and_explanation(dense,tmp_path,title,legend,footnotes):
    base=tmp_path/'base';out=tmp_path/'controlled'
    style=dict(palette='muted',labels='anchors',label_size_pt=8)
    assert write_comparison(dense,base,450,style)['valid']
    assert write_comparison(dense,out,450,dict(style,show_title=title,show_legend=legend,show_footnotes=footnotes))['valid']
    assert {p.name:p.read_bytes() for p in base.glob('*.tsv')}=={p.name:p.read_bytes() for p in out.glob('*.tsv')}
    roots=[ET.parse(folder/'neighbourhoods.svg').getroot() for folder in (base,out)]
    def coordinates(root):
        return [(n.get('data-evidence-id'),n.get('data-native-start'),n.get('data-native-end'),tuple(p.split(',')[0] for p in n.get('points').split())) for n in root.findall('.//{*}polygon')]
    assert coordinates(roots[0])==coordinates(roots[1])
    text=' '.join(n.text or '' for n in roots[1].findall('.//{*}text'))
    assert ('Generic dense annotation neighbourhoods' in text)==title
    assert ('Resistance annotation' in text)==legend
    assert ('omitted/unplaced:' in text)==footnotes
    assert 'lanes are not separate contigs' in text
    if not all((title,legend,footnotes)):
        assert float(roots[1].get('height')[:-2])<float(roots[0].get('height')[:-2])
    assert all(n.get('stroke')!=n.get('fill') for n in roots[1].findall('.//{*}polygon'))
    assert len([n for n in roots[1].findall('.//{*}path') if n.get('data-guide')=='anchor'])==3
    assert any(n.get('data-origin-offset')=='-39' and n.get('stroke-width')=='1.8' for n in roots[1].findall('.//{*}path'))
