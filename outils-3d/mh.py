import gzip,json,struct,numpy as np
A='./assets/ara/package/assets/'
T={'Uint32Array':'u4','Float32Array':'f4','Uint8Array':'u1','Uint16Array':'u2','Int16Array':'i2','Int32Array':'i4','Int8Array':'i1'}
def load(f):
    b=gzip.decompress(open(A+f,'rb').read()); n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); o=8+n
    size=sum(np.dtype(T[a['type']]).itemsize*a['length'] for a in h['arrays'])
    end=max(a['offset']+np.dtype(T[a['type']]).itemsize*a['length'] for a in h['arrays']); o=8+n
    return h['meta'],{a['name']:np.frombuffer(b,T[a['type']],a['length'],o+a['offset']) for a in h['arrays']}
