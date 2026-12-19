"""Check an actual MVP → later release → MVP rollback against one disposable database."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def check_stage(stage, area):
    from starlette.testclient import TestClient
    from app import release
    from app.core import Settings, uid
    from app.web import create_app
    from tests.support import Harness, project

    state = area / "expected.json"
    database = area / "site"
    if stage == "seed":
        assert not release.ADDITIONAL_FILMS
        owner = Harness(database)
        published = owner.act(owner.save(owner.record("stark"), {
            "title": "Stark", "synopsis": "Original public synopsis."
        }), "publish")
        draft = owner.save(published, {"title": "Stark", "synopsis": "Private revision."})
        edit = owner.act(owner.create("project", project("Original portfolio project")), "publish")
        assert owner.guest.get("/films").status_code == 404
        state.write_text(json.dumps({"edit": edit["id"], "live": published["live"], "work": draft["work"]}))
        return

    expected = json.loads(state.read_text())
    app = create_app(Settings(database))
    service = app.state.content
    guest = TestClient(app)
    with app.state.db.tx() as conn:
        original = service.record(conn, "stark")
        assert (original["live"], original["work"]) == (expected["live"], expected["work"])
    stark = guest.get("/stark")
    assert stark.status_code == 200 and "Original public synopsis." in stark.text
    assert "Private revision." not in stark.text
    assert guest.get("/edits/" + expected["edit"]).status_code == 200
    if stage == "upgrade":
        assert release.ADDITIONAL_FILMS and "More films" not in stark.text
        with app.state.db.tx(True) as conn:
            extra = service.create(conn, "film", {"title": "Later film", "synopsis": "The second film."}, uid())
            live = service.transition(conn, extra["id"], "publish", extra["version"], extra["work"], uid())
        address = "/films/" + extra["id"]
        assert "More films" in guest.get("/stark").text
        assert "Later film" in guest.get("/films").text
        assert "The second film." in guest.get(address).text
        with app.state.db.tx(True) as conn:
            removed = service.transition(conn, extra["id"], "unpublish", live["version"], live["work"], uid())
        assert guest.get(address).status_code == 404 and "More films" not in guest.get("/stark").text
        with app.state.db.tx(True) as conn:
            service.transition(conn, extra["id"], "restore", removed["version"], removed["work"], uid())
        assert guest.get(address).status_code == 200
        expected["extra"] = extra["id"]
        state.write_text(json.dumps(expected))
    else:
        assert not release.ADDITIONAL_FILMS and "More films" not in stark.text
        assert guest.get("/films").status_code == 404
        assert guest.get("/films/" + expected["extra"]).status_code == 404
        assert guest.get("/api/content/" + expected["extra"]).status_code == 404


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--later", type=Path, help="Path to a clean copy with releases/phase-2.patch applied")
    parser.add_argument("--stage", choices=("seed", "upgrade", "rollback"), help=argparse.SUPPRESS)
    parser.add_argument("--area", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.stage:
        check_stage(args.stage, args.area)
        return
    if not args.later:
        parser.error("supply --later with the path to the later release checkout")
    script = Path(__file__).resolve()
    initial = script.parents[1]
    with TemporaryDirectory() as directory:
        for stage, checkout in [("seed", initial), ("upgrade", args.later.resolve()), ("rollback", initial)]:
            subprocess.run([sys.executable, str(script), "--stage", stage, "--area", directory],
                           cwd=checkout, env={**os.environ, "PYTHONPATH": str(checkout)}, check=True)
    print("MVP, later release, and rollback passed. Existing URLs, private revisions, and later-film visibility were preserved.")


if __name__ == "__main__":
    main()
