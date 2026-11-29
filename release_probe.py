"""Published-release metadata and version checks; no Tk or editor data sent online."""
from pathlib import Path
import json
import re
import sys
import urllib.request

FEED='https://pypi.org/pypi/pocket-editor/json'


def version_key(value):
    match=re.fullmatch(r'(\d{4})\.(\d{1,2})\.(\d{1,2})(?:\.post(\d+))?',str(value))
    if not match:raise ValueError('Unsupported release version.')
    return tuple(int(part or 0) for part in match.groups())


def current_version(directory):
    directory=Path(directory)
    try:
        text=(directory/'packaging/pocket_editor_app/__init__.py').read_text(encoding='utf-8')
        value=re.search(r'__version__\s*=\s*["\']([^"\']+)',text).group(1)
        version_key(value);return value
    except (OSError,ValueError,AttributeError):pass
    try:
        from pocket_editor_app import __version__
        version_key(__version__);return __version__
    except (ImportError,ValueError):pass
    try:
        value=json.loads((directory/'RELEASE.json').read_text(encoding='utf-8'))['version']
        version_key(value);return value
    except (OSError,ValueError,KeyError,TypeError):return 'unknown'


def release_info(data):
    if data.get('info',{}).get('name','').lower().replace('_','-')!='pocket-editor':
        raise ValueError('Unexpected project in release response.')
    versions=[]
    for value,files in data.get('releases',{}).items():
        try:key=version_key(value)
        except ValueError:continue
        if files and any(not file.get('yanked',False) for file in files):versions.append((key,value))
    if not versions:raise ValueError('No published stable release was found.')
    value=max(versions)[1]
    return dict(latest=value,url=f'https://pypi.org/project/pocket-editor/{value}/',
                notes='https://github.com/somidouth-collab/pocket-editor/releases/latest')


def check_release():
    request=urllib.request.Request(FEED,headers={'User-Agent':'Pocket-Editor-Update-Check','Accept':'application/json'})
    with urllib.request.urlopen(request,timeout=10) as response:
        raw=response.read(2*1024*1024+1)
    if len(raw)>2*1024*1024:raise ValueError('Release response exceeded the size limit.')
    return release_info(json.loads(raw))


if __name__=='__main__':
    try:result=check_release()
    except Exception as error:result={'error':str(error)[:500]}
    Path(sys.argv[1]).write_text(json.dumps(result),encoding='utf-8')
