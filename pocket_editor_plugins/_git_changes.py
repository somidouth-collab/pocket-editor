"""Readable Git status and bounded, read-only file-change previews."""
from pathlib import Path

CONFLICTS={'DD','AU','UD','UA','DU','AA','UU'}
CODES={' ':'—','M':'Modified','A':'Added','D':'Deleted','R':'Renamed','C':'Copied','U':'Conflict','T':'Type changed','?':'Untracked','!':'Ignored'}
SCOPES=('All','Staged','Unstaged','Untracked','Conflicts')


def describe(state):
    if state in CONFLICTS:return 'Conflict'
    if state=='??':return 'Untracked'
    for code in 'RDATCM':
        if code in state:return CODES[code]
    return state.strip() or 'Changed'


def matches(row,query='',scope='All'):
    state,path,paths=row
    if query.casefold() not in ' '.join(paths).casefold():return False
    if scope=='Staged':return state[0] not in (' ','?','!')
    if scope=='Unstaged':return state[1] not in (' ','?','!')
    if scope=='Untracked':return state=='??'
    if scope=='Conflicts':return state in CONFLICTS
    return True


def summary(rows):
    return dict(total=len(rows),staged=sum(matches(row,scope='Staged') for row in rows),
                unstaged=sum(matches(row,scope='Unstaged') for row in rows),
                untracked=sum(row[0]=='??' for row in rows),conflicts=sum(row[0] in CONFLICTS for row in rows))


def preview(runner,folder,row):
    state,path,paths=row;folder=Path(folder).resolve();limit=1024*1024
    target=folder/path
    result={}
    if state=='??':
        if not target.resolve().is_relative_to(folder):return {'Untracked':'Link points outside the repository; content not read.'}
        try:
            with target.open('rb') as stream:data=stream.read(limit+1)
        except OSError as error:return {'Untracked':str(error)}
        if len(data)>limit:return {'Untracked':'File exceeds the 1 MB preview limit. Open it in the editor.'}
        if b'\0' in data:return {'Untracked':'Binary file — not yet tracked by Git.'}
        return {'Untracked':data.decode('utf-8','replace') or '(empty file)'}
    # Bound blob sizes before asking Git to produce an potentially huge patch.
    for item in paths:
        if (folder/item).is_file() and (folder/item).stat().st_size>limit:
            return {'Summary':'Large file: patch preview limited to 1 MB source files.'}
        for revision in (':'+item,'HEAD:'+item):
            try:
                size,_=runner.run(folder,['cat-file','-s',revision])
                if int(size)>limit:return {'Summary':'Large Git blob: patch preview limited to 1 MB source files.'}
            except (RuntimeError,ValueError):pass
    for title,extra in (('Unstaged',[]),('Staged',['--cached'])):
        output,_=runner.run(folder,['--literal-pathspecs','diff','--no-ext-diff','--no-textconv','--no-color',*extra,'--',*paths])
        text=output.decode('utf-8','replace')
        result[title]=text[:200000]+('\n[Preview truncated]' if len(text)>200000 else '') or '(No '+title.lower()+' changes.)'
    return result
