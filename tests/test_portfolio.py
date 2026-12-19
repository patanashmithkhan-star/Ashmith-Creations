import base64,io,json,re,sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit,parse_qs
from html import unescape
from unittest.mock import patch
from PIL import Image
from .support import Harness,project,social,video,EMAIL,YT,IG,image_bytes
from app import release
from app.core import uid,Problem
from app.schemas import canonical,validate

class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.h=Harness(self.temp.name)
        self.g=self.h.guest
    def test_home_sections_settings_and_routes(self):
        home=self.g.get("/");self.assertEqual(home.status_code,200)
        self.assertEqual(re.findall(r'<a class="tile [^"]+" href="([^"]+)"',home.text),["/stark","/youtube","/instagram","/edits"])
        self.assertNotIn('href="/#about"',home.text);self.assertNotIn('wa.me/',home.text)
        self.assertIn("currently unavailable",home.text)
        for url in ("/youtube","/instagram","/edits","/privacy","/health/live","/health/ready"):
            self.assertEqual(self.g.get(url).status_code,200,url)
        self.assertEqual(self.g.get("/stark").status_code,404)
        self.assertNotIn("ac_session",home.cookies)
        for slug in ("stark","youtube","instagram","edits"):
            response=self.g.get("/static/art/"+slug+".webp")
            self.assertEqual(response.status_code,200);self.assertEqual(Image.open(io.BytesIO(response.content)).size,(624,624))
    def test_stark_photographs_order_private_draft_and_removed_child(self):
        h=self.h;a,b=h.upload(),h.upload("violet")
        people=[{"name":"Asha","asset":a,"alt":"Asha portrait"},{"name":"Ravi","asset":b,"alt":"Ravi portrait"}]
        film={"title":"Stark","synopsis":"A short film.","characters":people,"trailers":[video()]}
        live=h.act(h.save(h.record("stark"),film),"publish")
        page=self.g.get("/stark").text
        self.assertLess(page.index("Asha portrait"),page.index("Ravi portrait"));self.assertIn("Play Trailer",page)
        film["characters"]=[people[1],{**people[0],"asset":b}];film["trailers"]=[]
        pending=h.save(live,film);self.assertEqual(self.g.get("/stark").text,page)
        newer=h.act(pending,"publish");updated=self.g.get("/stark").text
        self.assertLess(updated.index("Ravi portrait"),updated.index("Asha portrait"))
        self.assertNotIn(a,updated);self.assertIn("No trailers",updated)
        h.act(newer,"unpublish");self.assertEqual(self.g.get("/stark").status_code,404)
    def test_gallery_destinations_and_public_visibility(self):
        h=self.h;a=h.upload()
        for kind,provider in [("youtube","youtube"),("instagram","instagram"),("instagram","youtube")]:
            r=h.create(kind,social(a,provider))
            self.assertNotIn(r["id"],self.g.get("/"+kind).text)
            if kind=="youtube":h.create(kind,social(a))
            h.act(r,"publish")
        for provider,url in [("YouTube",YT),("Instagram",IG)]:
            html=self.g.get("/instagram").text
            self.assertIn("Open on "+provider,html);self.assertIn('href="'+url+'"',html)
        self.assertEqual(len(self.g.get("/api/sections/youtube").json()["items"]),1)
        bad=h.req("POST","/api/admin/records",{"kind":"youtube","payload":social(a,"instagram")})
        self.assertEqual(bad.status_code,422);self.assertEqual(bad.json()["field"],"provider")
        bad=h.req("POST","/api/admin/records",{"kind":"instagram","payload":{**social(a),"url":IG}})
        self.assertEqual(bad.status_code,422);self.assertEqual(bad.json()["field"],"url")
    def test_same_destination_separate_cards_page_stability(self):
        h=self.h;a=h.upload();service=h.app.state.content
        with h.db.tx(True) as c:
            for _ in range(27):
                r=service.create(c,"youtube",social(a),uid());service.transition(c,r["id"],"publish",1,r["work"],uid())
        first=self.g.get("/api/sections/youtube").json();second=self.g.get("/api/sections/youtube",params={"cursor":first["next"]}).json()
        ids=[r["id"] for r in first["items"]+second["items"]]
        self.assertEqual((len(ids),len(set(ids)),second["next"]),(27,27,None))
        for suffix,expected in [("",ids[:24]),("?cursor="+first["next"],ids[24:])]:
            html=self.g.get("/youtube"+suffix).text
            self.assertEqual(re.findall(r'data-record="([^"]+)"',html),expected)
        self.assertEqual(self.g.get("/api/sections/youtube?cursor=bogus").status_code,400)
    def test_mixed_personal_project_draft_preview_and_stable_url(self):
        h=self.h;a=h.upload();data=project("ఛాయ & Light",a);r=h.create("project",data)
        url="/edits/"+r["id"];self.assertEqual(self.g.get(url).status_code,404)
        self.assertEqual(self.g.get("/media/"+a+"/thumb").status_code,404)
        live=h.act(r,"publish");body=self.g.get(url).text
        self.assertEqual(body.partition('<script id="portfolio-data"')[0].count(data["description"]),1);self.assertIn(a,body);self.assertIn(YT,body)
        self.assertNotIn("<iframe",body);self.assertLess(body.index(a),body.index("Play video"))
        data["title"]="Draft title";data["media"].reverse();draft=h.save(live,data)
        preview="/admin/preview/"+r["id"]+"/"+draft["work"]
        self.assertIn("Draft title",h.client.get(preview).text);self.assertNotIn("Draft title",self.g.get(url).text)
        self.assertEqual(self.g.get(preview,follow_redirects=False).status_code,303)
        live=h.act(draft,"publish");self.assertIn("Draft title",self.g.get(url).text)
        self.assertLess(self.g.get(url).text.index("Play video"),self.g.get(url).text.index(a))
        for item in (data["media"][:1],data["media"][1:]):
            live=h.act(h.save(live,{**data,"media":item}),"publish");self.assertEqual(self.g.get(url).status_code,200)
        pending=h.save(live,{**data,"media":[]})
        out=h.req("POST","/api/admin/records/"+r["id"]+"/publish",{"version":pending["version"],"revision":pending["work"]})
        self.assertEqual(out.status_code,422);self.assertEqual(out.json()["field"],"media")
        self.assertEqual(self.g.get(url).status_code,200)
    def test_shared_media_visibility_withdraw_restore_and_erasure(self):
        from app.operations import erase_record
        h=self.h;asset=h.upload();one=h.act(h.create("project",project("First",asset)),"publish");two=h.act(h.create("project",project("Second",asset)),"publish")
        for variant in ("thumb","display"):
            self.assertEqual(self.g.get("/media/"+asset+"/"+variant).status_code,200)
        pending=h.save(one,project("Unreleased",asset));hidden=h.act(pending,"unpublish")
        self.assertEqual(self.g.get("/edits/"+one["id"]).status_code,404)
        erase_record(h.db,h.cfg,two["id"]);self.assertEqual(self.g.get("/media/"+asset+"/display").status_code,404)
        restored=h.act(hidden,"restore");self.assertTrue(restored["pending"])
        self.assertIn("First",self.g.get("/edits/"+one["id"]).text);self.assertNotIn("Unreleased",self.g.get("/edits/"+one["id"]).text)
        self.assertEqual(self.g.get("/media/"+asset+"/thumb").status_code,200)
    def test_settings_publication_whatsapp_and_fallback(self):
        h=self.h;image=h.upload();settings={"about":"Meet the filmmaker.","whatsapp":"+1 (202) 555-0142","cards":{"edits":image}}
        r=h.save(h.record("site"),settings);self.assertNotIn("wa.me",self.g.get("/").text)
        live=h.act(r,"publish");home=self.g.get("/").text
        self.assertIn("Meet the filmmaker",home);self.assertIn("wa.me/12025550142",home);self.assertIn('/media/'+image,home)
        proj=h.act(h.create("project",project("చిత్రం & Light")),"publish")
        page=self.g.get("/edits/"+proj["id"]).text
        href=unescape(re.search(r'href="(https://wa.me/[^"]+)"',page)[1])
        self.assertIn("చిత్రం & Light",parse_qs(urlsplit(href).query)["text"][0])
        settings["whatsapp"]="+1 202 555 0174";new=h.save(live,settings)
        self.assertIn("12025550142",self.g.get("/").text);live=h.act(new,"publish")
        self.assertIn("12025550174",self.g.get("/").text)
        hidden=h.act(live,"unpublish");self.assertNotIn("wa.me",self.g.get("/").text);h.act(hidden,"restore")
        self.assertIn("wa.me",self.g.get("/").text)
        self.assertEqual(h.req("PUT","/api/admin/records/site",{"kind":"settings","payload":{"whatsapp":"abc"},"version":h.record("site")["version"]}).status_code,422)
    def test_asset_verification_limits_strip_metadata_and_previews(self):
        h=self.h;asset=h.upload();url="/media/"+asset+"/display"
        self.assertEqual(self.g.get(url+"?preview=1").status_code,401);self.assertEqual(h.client.get(url+"?preview=1").status_code,200)
        img=Image.open(io.BytesIO(h.client.get(url+"?preview=1").content))
        self.assertEqual(img.format,"WEBP");self.assertFalse(img.getexif())
        csrf=h.client.get("/api/session").json()["csrf"]
        head={"X-CSRF-Token":csrf,"X-File-Extension":"png","Content-Type":"image/png","X-Operation-Key":uid()}
        for blob,extra,status in [(b"unreadable image",{},422),(image_bytes(),{"X-File-Extension":"jpg"},422),(b"x"*(h.cfg.image_bytes+1),{},413)]:
            self.assertEqual(h.client.post("/api/uploads",content=blob,headers={**head,**extra}).status_code,status)
        with patch.object(h.cfg,"image_pixels",32):
            self.assertEqual(h.client.post("/api/uploads",content=image_bytes(),headers=head).status_code,422)
        with h.db.tx() as c:self.assertEqual(c.one("SELECT COUNT(*) AS n FROM assets")["n"],1)
    def test_keyed_racing_create_save_and_release(self):
        h=self.h;service=h.app.state.content;key=uid();data=project()
        def create(_):
            with h.db.tx(True) as c:return service.create(c,"project",data,key)
        with ThreadPoolExecutor(4) as pool:rs=list(pool.map(create,range(4)))
        self.assertEqual(len({r["id"] for r in rs}),1);r=rs[0]
        self.assertEqual(h.req("POST","/api/admin/records",{"kind":"project","payload":project("changed")},key).status_code,409)
        def save(i):
            try:
                with h.db.tx(True) as c:return service.save(c,r["id"],"project",project(str(i)),1,uid())["version"]
            except Problem as err:return err.status
        with ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(save,range(2))),[2,409])
        r=h.record(r["id"]);path="/api/admin/records/"+r["id"]+"/publish"
        args={"version":r["version"],"revision":r["work"]};key=uid()
        first=h.req("POST",path,args,key);again=h.req("POST",path,args,key)
        self.assertEqual(first.status_code,200);self.assertEqual(first.json(),again.json())
        with h.db.tx() as c:self.assertEqual(c.one("SELECT COUNT(*) AS n FROM audit WHERE action='publish'")["n"],1)
    def test_validation_canonical_and_no_external_requests(self):
        self.assertEqual(canonical("youtube","https://youtu.be/AbC1234_-xy?t=7"),YT)
        self.assertEqual(canonical("youtube","https://www.youtube.com/shorts/AbC1234_-xy"),YT)
        for url in ("http://youtu.be/AbC1234_-xy","https://example.test/other","https://www.youtube.com/channel/other"):
            with self.assertRaises(ValueError):canonical("youtube",url)
        entry={**video("instagram"),"url":"https://www.instagram.com/p/ModelPost/"}
        with self.assertRaises(Problem):validate("project",{"title":"X","description":"D","media":[entry]},True)
        entry["confirmed_video"]=True;validate("project",{"title":"X","description":"D","media":[entry]},True)
        self.assertEqual(self.g.get("/api/sections/film").status_code,200 if release.ADDITIONAL_FILMS else 404)
    def test_record_isolation_transaction_rollback_retry_window(self):
        h=self.h;one=h.create("project",project());two=h.create("project",project("Another"))
        self.assertEqual(h.client.get("/api/admin/preview/"+one["id"]+"/"+two["work"]).status_code,404)
        with self.assertRaises(sqlite3.IntegrityError):
            with h.db.tx(True) as c:c.execute("UPDATE pointers SET live=? WHERE record_id=?",(one["work"],two["id"]))
        with h.db.tx() as c:self.assertIsNone(h.app.state.content.record(c,two["id"])["live"])
        with patch("app.content.audit",side_effect=RuntimeError("controlled test rollback")):
            with self.assertRaises(RuntimeError):
                with h.db.tx(True) as c:h.app.state.content.transition(c,one["id"],"publish",1,one["work"],uid())
        self.assertEqual(self.g.get("/api/content/"+one["id"]).status_code,404)
        key=uid();payload={"kind":"project","payload":{}}
        h.req("POST","/api/admin/records",payload,key)
        with h.db.tx(True) as c:c.execute("UPDATE receipts SET created_at=0 WHERE key=?",(key,))
        self.assertEqual(h.req("POST","/api/admin/records",payload,key).status_code,409)
    def test_dashboard_lists_filters_and_known_editors(self):
        h=self.h;draft=h.create("project",project());live=h.act(h.create("project",project("Published")),"publish")
        for path in ("/admin","/admin/settings","/admin/content/film/stark","/admin/content/instagram/new","/admin/content/youtube/new","/admin/content/project/new"):
            self.assertEqual(h.client.get(path).status_code,200,path)
            self.assertEqual(self.g.get(path,follow_redirects=False).status_code,303,path)
        rows=h.client.get("/api/admin/records?kind=project&status=draft").json()["items"]
        self.assertEqual([r["id"] for r in rows],[draft["id"]])
        self.assertEqual(h.client.get("/api/admin/records?kind=bad").status_code,400)
        with patch.object(release,"ADDITIONAL_FILMS",False):
            self.assertEqual(h.client.get("/admin/content/film/new").status_code,403)
            self.assertEqual(h.req("POST","/api/admin/records",{"kind":"film","payload":{}}).status_code,403)
        self.assertEqual(h.client.get("/api/admin/records/"+live["id"]).json()["state"],"live")
