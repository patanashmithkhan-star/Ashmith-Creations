from contextlib import contextmanager
from pathlib import Path
import sqlite3
from .core import ROOT, now, uid, dump

class Connection:
    def __init__(self, conn, postgres):
        self.conn, self.postgres = conn, postgres
    def execute(self, sql, params=()):
        return self.conn.execute(sql.replace("%","%%").replace("?","%s") if self.postgres else sql,tuple(params))
    def one(self, sql, params=()):
        row=self.execute(sql,params).fetchone()
        return dict(row) if row is not None else None
    def all(self,sql,params=()):
        return [dict(row) for row in self.execute(sql,params).fetchall()]

class Database:
    def __init__(self,config):
        self.config=config
        self.pg=config.database_url.startswith(("postgres://","postgresql://"))
        if not self.pg and not config.database_url.startswith("sqlite:///"):
            raise ValueError("DATABASE_URL must be sqlite:/// or postgresql://")
    def connect(self):
        if self.pg:
            import psycopg
            from psycopg.rows import dict_row
            return psycopg.connect(self.config.database_url,autocommit=True,row_factory=dict_row,connect_timeout=8)
        path=self.config.database_url.removeprefix("sqlite:///")
        con=sqlite3.connect(path,timeout=15,isolation_level=None)
        con.row_factory=sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        con.execute("PRAGMA busy_timeout=15000")
        return con
    @contextmanager
    def tx(self,write=False):
        raw=self.connect();c=Connection(raw,self.pg)
        try:
            if self.pg:
                c.execute("BEGIN" if write else "BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
                if write:c.execute("SELECT pg_advisory_xact_lock(71350518)")
            else:c.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield c
            c.execute("COMMIT")
        except BaseException:
            try:c.execute("ROLLBACK")
            except Exception:pass
            raise
        finally:raw.close()
    def migrate(self):
        if not self.pg:
            with self.connect() as con:con.execute("PRAGMA journal_mode=WAL")
        with self.tx(True) as c:
            c.execute("CREATE TABLE IF NOT EXISTS schema_migrations(version TEXT PRIMARY KEY, applied_at BIGINT NOT NULL)")
            for f in sorted((ROOT/"migrations").glob("*.sql")):
                if c.one("SELECT version FROM schema_migrations WHERE version=?",(f.stem,)):continue
                for sql in f.read_text().split(";"):
                    if sql.strip():c.execute(sql)
                c.execute("INSERT INTO schema_migrations VALUES(?,?)",(f.stem,now()))
            for id_,kind,payload in [('stark','film',{'title':'Stark','synopsis':'','characters':[],'trailers':[]}),('site','settings',{})]:
                if c.one("SELECT id FROM records WHERE id=?",(id_,)):continue
                rev=uid()
                c.execute("INSERT INTO records(id,kind,film_slot,created_at,version) VALUES(?,?,?,?,1)",(id_,kind,id_ if kind=='film' else None,now()))
                c.execute("INSERT INTO revisions VALUES(?,?,?,?,?,?)",(rev,id_,1,None,now(),dump(payload)))
                c.execute("INSERT INTO pointers(record_id,work) VALUES(?,?)",(id_,rev))
