"""Read one pinned DEFLATE stream by HTTP range, then let common.files verify SHA-256.

This avoids downloading unrelated experiments. The archive version, byte
offsets, sizes and member hash are part of the analysis. When a repository
does not support ranges, extract the named member locally as in README.md.
"""
import urllib.request
import zlib


def deflated(total, start, compressed, size):
    def fetch(url, path):
        inflate = zlib.decompressobj(-zlib.MAX_WBITS)
        with path.open('xb') as dest:
            stop = start + compressed
            step = 32_768_000
            for i in range(start, stop, step):
                j = min(stop, i + step) - 1
                request = urllib.request.Request(url, headers={
                    'Range': f'bytes={i}-{j}', 'Accept-Encoding': 'identity',
                    'User-Agent': 'MindUploadResearchGuide/1.0'})
                with urllib.request.urlopen(request, timeout=180) as r:
                    if r.status != 206 or r.headers.get('Content-Range') != f'bytes {i}-{j}/{total}':
                        raise ValueError('Unexpected archive range. Extract the named file manually.')
                    n = 0
                    while chunk := r.read(512 * 1024):
                        n += len(chunk)
                        dest.write(inflate.decompress(chunk, size + 1 - dest.tell()))
                        if n > j - i + 1 or dest.tell() > size or inflate.unused_data:
                            raise ValueError('Unexpected member length')
                    if n != j - i + 1:
                        raise ValueError('Incomplete archive range')
            if not inflate.eof or dest.tell() != size:
                raise ValueError('Incomplete member')
    return fetch
