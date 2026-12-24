"""Small, local CSV index for Anima Lite. Never loads Forge or an LLM."""
from contextlib import closing
import csv
from functools import lru_cache
import os
from pathlib import Path
import sqlite3
import threading
import unicodedata
import uuid

FILES = {'main':'tag_files/tags_merged_dedup.csv', 'ja':'translation_files/merged_translations_dedup.csv',
         'artist':'tag_files/anima_artists.csv', 'character':'tag_files/anima_characters.csv'}
LITE = {'main':'tag_files/danbooru_20260731_lite.csv',
        'ja':'translation_files/danbooru_translations_jp_lite_anima29.csv'}
DEFAULT = {'main':True,'ja':True,'artist':False,'character':False}
KANA = str.maketrans({n:n-96 for n in range(0x30a1,0x30f7)})


def canonical(s):
    return ' '.join(unicodedata.normalize('NFKC',s).casefold().replace('_',' ').split())


def key(s):
    return canonical(s).translate(KANA)


def terms(path, source):
    with path.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.reader(f):
            if len(row)<(2 if source=='ja' else 3) or not row[0] or (row[0]=='tag' and (len(row)<3 or not row[2].isdigit())):
                continue
            tag = row[0].strip()
            if source=='ja':
                found = set()
                for word in ','.join(row[1:3]).split(','):
                    term = key(word)
                    if term and term not in found:
                        yield term,tag,word.strip(),0,0
                        found.add(term)
                continue
            if not row[2].isdigit():
                continue
            n = int(row[2])
            if source=='character':
                name,_,traits = tag.partition(',')
                yield key(name),name,tag,n,0
            else:
                yield key(tag),tag,'',n,0
                if source=='main' and len(row)>3:
                    for alias in row[3].split(','):
                        if alias and alias!=tag:
                            yield key(alias),tag,alias,n,1


def build(path, dest, source, main_index=None, extra=None):
    # No partial file is ever used. The source CSVs are read-only.
    tmp=dest.with_name(uuid.uuid4().hex+'.partial')
    try:
        with closing(sqlite3.connect(tmp,uri=True)) as db:
            db.executescript('''PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF;
                PRAGMA cache_size=-8192; PRAGMA temp_store=FILE;
                CREATE TABLE terms(k TEXT, tag TEXT, label TEXT, n INTEGER, alias INTEGER);''')
            db.executemany('INSERT INTO terms VALUES(?,?,?,?,?)', terms(path, source))
            if extra:
                db.executemany('INSERT INTO terms VALUES(?,?,?,?,?)', terms(extra, source))
            db.execute('CREATE INDEX find ON terms(k,n DESC)')
            if source=='ja':
                db.execute('CREATE INDEX tr ON terms(tag)')
                if main_index and main_index.is_file():
                    # Do this join once. A single kana may match thousands of aliases.
                    db.execute('ATTACH DATABASE ? AS base',(main_index.as_uri()+'?mode=ro&immutable=1',))
                    db.executescript('''CREATE TEMP TABLE ranks(tag TEXT PRIMARY KEY,n INTEGER) WITHOUT ROWID;
                        INSERT OR IGNORE INTO ranks SELECT tag,n FROM base.terms WHERE alias=0;
                        UPDATE terms SET n=coalesce((SELECT ranks.n FROM ranks WHERE ranks.tag=terms.tag),0);
                        DROP TABLE ranks;''')
            db.commit()
        os.replace(tmp,dest)
    finally:
        tmp.unlink(missing_ok=True)


class Dictionary:
    def __init__(self, folder, data, *, supplement=True):
        self.folder, self.data = folder, data
        self.supplement=supplement
        self.lock=threading.Lock()
        self.ready={}
        self.pending=set()
        self.failed={}
        self.signatures={}
        self.inputs={}
        self.rank_source=None
        self.running=False
        self.recent={}
        self.cache=lru_cache(maxsize=128)(self.lookup)

    def prepare(self, enabled, force=False):
        with self.lock:
            for source,file in FILES.items():
                if not enabled.get(source) or source in self.pending:
                    continue
                path=self.folder/file
                if source in LITE and not path.is_file():
                    path=self.folder/LITE[source]
                try:
                    info=path.stat()
                except OSError:
                    self.failed[source]='ファイルなし'
                    self.ready.pop(source,None)
                    continue
                extra=None
                stamp=f'{info.st_size}-{info.st_mtime_ns}'
                if source in LITE and path==self.folder/LITE[source]:
                    stamp='lite-'+stamp
                    extra_path=path.with_name('common_'+source+'.csv')
                    if self.supplement and extra_path.is_file():
                        x=extra_path.stat()
                        extra=extra_path
                        stamp+=f'-{x.st_size}-{x.st_mtime_ns}'
                self.inputs[source]=(path,extra)
                signature=f'{source}-v1-{stamp}'
                if source=='ja' and enabled.get('main') and 'main' not in self.failed:
                    self.rank_source=self.signatures['main']
                    signature=f'ja-v2-{stamp}-{self.rank_source.stem}'
                elif source=='ja':
                    self.rank_source=None
                dest=self.data/(signature+'.sqlite3')
                self.signatures[source]=dest
                self.failed.pop(source,None)
                if dest.is_file() and not force:
                    self.ready[source]=dest
                else:
                    self.pending.add(source)
            if self.pending and not self.running:
                self.running=True
                # Finish the atomic index write even if the window is closed immediately.
                threading.Thread(target=self._build,daemon=False).start()
        return self.status()

    def status(self):
        with self.lock:
            return dict(ready=list(self.ready),pending=list(self.pending),failed=self.failed.copy(),
                        files={k:v[0].name for k,v in self.inputs.items() if k in self.ready})

    def _build(self):
        while True:
            with self.lock:
                if not self.pending:
                    self.running=False
                    return
                src=next(k for k in FILES if k in self.pending)
                dest=self.signatures[src]
            try:
                self.data.mkdir(exist_ok=True,parents=True)
                path,extra=self.inputs[src]
                build(path,dest,src,self.rank_source if src=='ja' else None,extra)
                with self.lock:
                    self.ready[src]=dest
                    self.cache.cache_clear()
                family='ja-v2-' if dest.name.startswith('ja-v2-') else src+'-v1-'
                for old in self.data.glob(family+'*.sqlite3'):
                    if old!=dest:
                        try: old.unlink()
                        except OSError: pass
            except (OSError,sqlite3.Error,csv.Error,ValueError,OverflowError):
                with self.lock:
                    self.failed[src]='索引を作成できません'
            finally:
                with self.lock:
                    self.pending.discard(src)

    def search(self, raw, enabled):
        q=raw.get('query','')
        if not isinstance(q,str) or len(q)>200:
            return []
        with self.lock:
            sources=tuple((k,str(self.ready[k])) for k in FILES if enabled.get(k) and k in self.ready)
        artist=q.lstrip().startswith('@')
        term=key(q.lstrip()[1:] if artist else q)
        if not term and not artist:
            return []
        records=self.cache(term,artist,sources)
        ranked=sorted(records,key=lambda r:(r[0],-self.recent.get(r[1]['tag'],0),-r[1]['count']))
        return [x[1] for x in ranked[:80]]

    def lookup(self,q,artist,sources):
        candidates={}
        paths=dict(sources)
        for src,path in sources:
            if artist != (src=='artist'): continue
            with closing(sqlite3.connect(Path(path).as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
                if q:
                    # Rank on the covering index. Read long aliases/traits only for
                    # the shortlisted rows, even for one-letter prefixes.
                    sql='''SELECT t.k,t.tag,t.label,t.n,t.alias
                           FROM (SELECT rowid AS rid FROM terms WHERE k>=? AND k<?
                                 ORDER BY n DESC LIMIT 128) AS best
                           JOIN terms AS t ON t.rowid=best.rid ORDER BY t.n DESC'''
                    rows=db.execute(sql,(q,q+'\U0010ffff')).fetchall()
                    rows+=db.execute('SELECT k,tag,label,n,alias FROM terms WHERE k=? LIMIT 64',(q,)).fetchall()
                else:
                    rows=db.execute('SELECT k,tag,label,n,alias FROM terms ORDER BY n DESC LIMIT 80').fetchall()
                for k,tag,label,n,alias in rows:
                    phrase=label if src=='character' else ''
                    priority=(0 if k==q else 2)+alias
                    identity=canonical(tag)
                    if identity in candidates:
                        current,entry=candidates[identity]
                        if phrase:entry['phrase']=phrase
                        if current>priority:
                            candidates[identity]=(priority,entry)
                        if src=='ja' and current>priority:
                            entry['label']=label
                        entry['count']=max(n,entry['count'])
                        continue
                    candidates[identity]=(priority,dict(tag=('@' if artist else '')+tag,
                        label=label if not phrase else '',count=n,phrase=phrase,source=src))
        if 'ja' in paths and not artist:
            with closing(sqlite3.connect(Path(paths['ja']).as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
                for _,row in candidates.values():
                    if row['source']=='main':
                        jp=db.execute('SELECT label FROM terms WHERE tag=? LIMIT 1',(row['tag'],)).fetchone()
                        if jp:
                            row['label']=' · '.join(filter(None,(row['label'],jp[0])))
        return list(candidates.values())

