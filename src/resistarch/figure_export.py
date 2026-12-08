"""Optional, bounded offline export; CairoSVG owns PDF/PNG rendering."""
import hashlib
import io
import json
import math
from pathlib import Path
import re


def _deny_resource(*args, **kwargs):
    raise ValueError('external resources are not supported; export a self-contained SVG')


def export_figure(input_path, output, formats=None, width_mm=None, dpi=300):
    directory=Path(output);directory.mkdir()
    receipt=dict(valid=False,scope='figure_export_only',errors=[],output_sha256={},
                 width_mm=width_mm if type(width_mm) in (int,float) and math.isfinite(width_mm) else None,dpi=dpi if type(dpi) is int else None,scientific_coordinates='unchanged; SVG is the master',
                 reproducibility='PNG deterministic within a fixed backend/font environment; PDF may contain backend timestamps')
    try:
        from defusedxml import ElementTree
        from cairosvg.surface import PNGSurface,PDFSurface
        import cairosvg,cairocffi
        from PIL import Image
        receipt['backend']={'cairosvg':cairosvg.__version__,'cairo':cairocffi.cairo_version_string()}
        if type(dpi) is not int or dpi not in (300,600):raise ValueError('PNG dpi must be 300 or 600')
        formats=list(dict.fromkeys(formats or ['pdf','png']))
        if not formats or set(formats)-{'pdf','png'}:raise ValueError('formats must be pdf and/or png')
        path=Path(input_path)
        if path.stat().st_size>10000000:raise ValueError('SVG exceeds 10 MB')
        raw=path.read_bytes();receipt['input_sha256']=hashlib.sha256(raw).hexdigest()
        root=ElementTree.fromstring(raw,forbid_dtd=False,forbid_entities=True,forbid_external=True)
        if root.tag!='{http://www.w3.org/2000/svg}svg':raise ValueError('input must be SVG')
        if width_mm is None:
            declared=re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)mm',root.get('width',''))
            width_mm=float(declared[1]) if declared else 180
        if type(width_mm) not in (int,float) or not math.isfinite(width_mm) or not 90<=width_mm<=400:
            raise ValueError('width_mm must be between 90 and 400')
        receipt['width_mm']=width_mm
        box=[float(v) for v in re.split(r'[ ,]+',root.get('viewBox','').strip())]
        if len(box)!=4 or not all(math.isfinite(v) for v in box) or min(box[2:])<=0:
            raise ValueError('SVG needs a finite positive viewBox')
        for node in root.iter():
            if node.tag.split('}')[-1] in ('script','foreignObject','image'):
                raise ValueError('export supports self-contained vector SVG, without scripts or embedded images')
            if node.tag.split('}')[-1]=='style' and '@import' in (node.text or '').lower():
                raise ValueError('external stylesheets are not supported')
            for key,value in node.attrib.items():
                if key.split('}')[-1] in ('href','src') and not value.startswith('#'):
                    raise ValueError('external references are not supported')
                if '@import' in value or re.search(r'url\(\s*[\'"]?(?!#)',value,re.I):
                    # Pattern/clip references are local only; all actual fetches are denied too.
                    if re.search(r'url\(\s*[\'"]?#[\w-]+[\'"]?\s*\)',value,re.I) is None:
                        raise ValueError('external CSS resources are not supported')
        ratio=box[3]/box[2]
        native_width=re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)mm',root.get('width',''))
        native_height=re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)mm',root.get('height',''))
        if native_width and native_height and float(native_width[1])>0:
            ratio=float(native_height[1])/float(native_width[1])
        if not math.isfinite(ratio) or ratio<=0:raise ValueError('invalid SVG page aspect ratio')
        pixels=round(width_mm/25.4*dpi);height=round(pixels*ratio)
        if ('png' in formats and pixels*height>40000000) or height<1:raise ValueError('export exceeds 40 megapixels; reduce width/dpi or label density')
        receipt.update(formats=formats,png_pixels=[pixels,height],height_mm=width_mm*ratio,background='white',font_scope='locally installed fonts; environment-dependent substitution possible')
        products={}
        for fmt in formats:
            backend=PNGSurface if fmt=='png' else PDFSurface
            content=backend.convert(bytestring=raw,url_fetcher=_deny_resource,
                dpi=dpi if fmt=='png' else 72,output_width=pixels if fmt=='png' else width_mm/25.4*72,
                output_height=height if fmt=='png' else width_mm/25.4*72*ratio,
                background_color='white',unsafe=False)
            if fmt=='png':
                with Image.open(io.BytesIO(content)) as image:
                    buffer=io.BytesIO();image.save(buffer,format='PNG',dpi=(dpi,dpi));content=buffer.getvalue()
            products['figure.'+fmt]=content
        for name,content in products.items():
            (directory/name).write_bytes(content)
            receipt['output_sha256'][name]=hashlib.sha256(content).hexdigest()
        receipt['valid']=True
    except ImportError:
        receipt['errors'].append('Optional export libraries unavailable; install resistarch[export] and the system Cairo library.')
    except Exception as exc:
        # Backend/parser failures are reported without replacing inputs or earlier outputs.
        receipt['errors'].append(f'{type(exc).__name__}: {exc}')
    (directory/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    return receipt
