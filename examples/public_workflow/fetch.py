"""Fetch four pinned annotation members, not the 6.9GB cohort or clinical metadata."""
import hashlib,io,json,urllib.request,zipfile,sys
from pathlib import Path
MANIFEST=Path(__file__).with_name('inputs.json')

class BoundedHTTP(io.RawIOBase):
    def __init__(self,url,size):self.url=url;self.size=size;self.pos=0;self.transferred=0
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        position=offset if whence==0 else self.pos+offset if whence==1 else self.size+offset
        if not 0<=position<=self.size:raise ValueError('invalid archive seek')
        self.pos=position;return position
    def read(self,n=-1):
        n=min(self.size-self.pos,n if n>=0 else self.size-self.pos)
        if not n:return b''
        if n>4000000 or self.transferred+n>25000000:raise ValueError('range budget exceeded; full archive download refused')
        end=self.pos+n-1;request=urllib.request.Request(self.url,headers={'Range':f'bytes={self.pos}-{end}'})
        with urllib.request.urlopen(request,timeout=30) as response:
            if response.status!=206 or response.headers.get('Content-Range')!=f'bytes {self.pos}-{end}/{self.size}':raise ValueError('server did not honour exact range; full download refused')
            raw=response.read(n+1)
        if len(raw)!=n:raise ValueError('incorrect range length')
        self.pos+=n;self.transferred+=n;return raw


def fetch(output):
    config=json.loads(MANIFEST.read_text());output.mkdir()
    with urllib.request.urlopen(config['source_metadata_url'],timeout=30) as response:metadata=json.load(response)
    if metadata['metadata'].get('license',{}).get('id')!='cc-by-4.0':raise ValueError('dataset licence changed; review before retrieval')
    archive=next(f for f in metadata['files'] if f['key']==config['archive_name'])
    if archive['size']!=config['archive_bytes']:raise ValueError('archive size changed; review pinned version')
    stream=BoundedHTTP(archive['links']['self'],archive['size']);products={}
    with zipfile.ZipFile(stream) as package:
        for member in config['members']:
            info=package.getinfo(member['member'])
            if info.file_size!=member['bytes'] or info.file_size>20000000:raise ValueError('unexpected annotation size')
            raw=package.read(info)
            if hashlib.sha256(raw).hexdigest()!=member['sha256']:raise ValueError('annotation checksum mismatch')
            (output/Path(info.filename).name).write_bytes(raw);products[Path(info.filename).name]=member['sha256']
    (output/'fetch-receipt.json').write_text(json.dumps(dict(record=config['record'],license=config['license'],input_manifest_sha256=hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),output_sha256=products,network_bytes=stream.transferred,clinical_metadata='NOT_DOWNLOADED',other_genomes='NOT_DOWNLOADED'),indent=2,sort_keys=True)+'\n')
    print(f'Fetched four pinned annotation files; {stream.transferred} bytes transferred. No clinical metadata or whole-cohort download.')

if __name__=='__main__':fetch(Path(sys.argv[1]))
