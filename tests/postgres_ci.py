"""Run against an empty, disposable PostgreSQL database explicitly designated for CI."""
import os,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from .support import Harness,project
from app.core import uid
from app.db import Database
from app.core import Settings

def check():
    url=os.environ["PORTFOLIO_TEST_POSTGRES"]
    if not url.startswith(("postgresql://","postgres://")):raise ValueError("PostgreSQL DSN required")
    with tempfile.TemporaryDirectory() as tmp:
        db=Database(Settings(Path(tmp),database_url=url))
        with db.tx() as c:
            if c.one("SELECT to_regclass('public.records') AS tbl")["tbl"]:raise ValueError("Use a fresh disposable test database")
        h=Harness(tmp,database_url=url)
        a=h.upload();obj=h.act(h.create("project",project("PostgreSQL edition",a)),"publish")
        assert h.guest.get("/edits/"+obj["id"]).status_code==200
        key=uid()
        def writer(_):
            with h.db.tx(True) as c:return h.app.state.content.create(c,"project",{},key)["id"]
        with ThreadPoolExecutor(4) as pool:assert len(set(pool.map(writer,range(4))))==1
        hidden=h.act(obj,"unpublish");assert h.guest.get("/media/"+a+"/thumb").status_code==404
        h.act(hidden,"restore");assert h.guest.get("/media/"+a+"/thumb").status_code==200
        from app.operations import clean
        clean(h.db,h.cfg);h.db.migrate()
        print("PostgreSQL migrations, identity, upload, publication, concurrent create, withdrawal, restore and cleanup passed.")
if __name__=="__main__":check()
