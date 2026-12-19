from typing import Annotated, Literal
from urllib.parse import parse_qs, urlsplit
import re
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError
from .core import Problem, fail

def txt(limit):
    return Annotated[str,StringConstraints(strip_whitespace=True,max_length=limit)]
Short=txt(120); Label=txt(160); Alt=txt(250); Long=txt(5000); URL=txt(2048); ID=txt(64)
class Strict(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
class Video(Strict):
    kind: Literal["video"]="video"
    label: Label=""
    provider: Literal["youtube","instagram"]="youtube"
    url: URL=""
    confirmed_video: bool=False
class Picture(Strict):
    kind: Literal["image"]="image"
    asset: ID=""
    alt: Alt=""
class Character(Strict):
    name: Short=""
    asset: ID=""
    alt: Alt=""
class Film(Strict):
    title: Short=""
    synopsis: Long=""
    poster: ID=""
    poster_alt: Alt=""
    characters: list[Character]=Field(default_factory=list,max_length=500)
    trailers: list[Video]=Field(default_factory=list,max_length=500)
class Project(Strict):
    title: Short=""
    description: Long=""
    media: list[Annotated[Video|Picture,Field(discriminator="kind")]]=Field(default_factory=list,max_length=500)
class Social(Strict):
    title: Short=""
    thumbnail: ID=""
    alt: Alt=""
    provider: Literal["youtube","instagram"]="youtube"
    url: URL=""
class Art(Strict):
    stark: ID=""
    youtube: ID=""
    instagram: ID=""
    edits: ID=""
class Site(Strict):
    about: Long=""
    whatsapp: txt(36)=""
    logo: ID=""
    cards: Art=Field(default_factory=Art)
class Credentials(Strict):
    email: txt(254)
    password: Annotated[str,Field(min_length=1,max_length=256)]
    return_to: txt(200)=""
class Forgot(Strict):
    email: txt(254)
class Reset(Strict):
    token: txt(180)
    password: Annotated[str,Field(min_length=1,max_length=256)]
    confirmation: Annotated[str,Field(min_length=1,max_length=256)]
Payload=Film|Social|Project|Site
class Draft(Strict):
    kind: Literal["film","project","youtube","instagram","settings"]
    payload: dict
class Save(Draft):
    version: int=Field(ge=1)
class Transition(Strict):
    version: int=Field(ge=1)
    revision: ID=""
MODELS={"film":Film,"project":Project,"youtube":Social,"instagram":Social,"settings":Site}
EMPTY={k:t().model_dump() for k,t in MODELS.items()}
VIDEOID=re.compile(r"^[A-Za-z0-9_-]{11}$")
IGCODE=re.compile(r"^[A-Za-z0-9_-]{1,64}$")
def canonical(provider, value):
    try:
        u=urlsplit(value)
        if u.scheme!="https" or u.username is not None or u.password is not None or u.port is not None or any(ord(c)<33 or c=="\\" for c in value):
            raise ValueError
        parts=u.path.strip("/").split("/")
        if provider=="youtube":
            if u.hostname in ("www.youtube.com","youtube.com","m.youtube.com"):
                video=parse_qs(u.query).get("v",[""])[0] if u.path=="/watch" else parts[1] if len(parts)==2 and parts[0]=="shorts" else ""
            elif u.hostname=="youtu.be" and len(parts)==1:video=parts[0]
            else:raise ValueError
            if VIDEOID.fullmatch(video):return "https://www.youtube.com/watch?v="+video
        elif provider=="instagram" and u.hostname in ("www.instagram.com","instagram.com") and len(parts)==2 and parts[0] in ("reel","p") and IGCODE.fullmatch(parts[1]):
            return "https://www.instagram.com/"+"/".join(parts)+"/"
    except (ValueError,UnicodeError):
        pass
    raise ValueError("Enter a supported HTTPS "+provider.title()+" video or post link.")
def validate(kind,raw,complete=False):
    if kind not in MODELS:fail(422,"Unknown content type.","kind")
    try:data=MODELS[kind].model_validate(raw).model_dump()
    except ValidationError as err:
        e=err.errors(include_input=False,include_url=False)[0]
        fail(422,e["msg"],".".join(map(str,e["loc"])))
    refs=set()
    def required(value,field):
        if complete and not value:fail(422,"This field is required to publish.",field)
    def photo(id_,alt,field,mandatory=True):
        if mandatory:required(id_,field)
        if id_:
            if not re.fullmatch(r"[a-f0-9]{32}",id_):fail(422,"Choose a valid uploaded image.",field)
            refs.add(id_)
            if alt is not None:required(alt,field+" alt text")
    def video(v,path):
        required(v["label"],path+".label");required(v["url"],path+".url")
        if v["url"]:
            try:v["url"]=canonical(v["provider"],v["url"])
            except ValueError as err:fail(422,str(err),path+".url")
            if complete and v["provider"]=="instagram" and "/p/" in v["url"] and not v["confirmed_video"]:
                fail(422,"Preview the Instagram post and confirm that it contains video.",path+".confirmed_video")
    if kind in ("project","film","instagram","youtube"):required(data["title"],"title")
    if kind=="project":
        required(data["description"],"description");required(data["media"],"media")
        for i,m in enumerate(data["media"]):
            path=f"media.{i}"
            if m["kind"]=="video":video(m,path)
            else:photo(m["asset"],m["alt"],path+".asset")
    elif kind=="film":
        required(data["synopsis"],"synopsis")
        photo(data["poster"],data["poster_alt"],"poster",False)
        for i,ch in enumerate(data["characters"]):
            required(ch["name"],f"characters.{i}.name");photo(ch["asset"],ch["alt"],f"characters.{i}.asset")
        for i,v in enumerate(data["trailers"]):video(v,f"trailers.{i}")
    elif kind in ("youtube","instagram"):
        if kind=="youtube" and data["provider"]!="youtube":fail(422,"This section accepts YouTube destinations.","provider")
        photo(data["thumbnail"],data["alt"],"thumbnail");required(data["url"],"url")
        if data["url"]:
            try:data["url"]=canonical(data["provider"],data["url"])
            except ValueError as e:fail(422,str(e),"url")
    else:
        phone=re.sub(r"[\s().-]","",data["whatsapp"])
        if phone and not re.fullmatch(r"\+[1-9][0-9]{6,14}",phone):fail(422,"Use an international number beginning with + and a country code.","whatsapp")
        data["whatsapp"]=phone;photo(data["logo"],None,"logo",False)
        for section,asset in data["cards"].items():photo(asset,None,"cards."+section,False)
    return data,refs
