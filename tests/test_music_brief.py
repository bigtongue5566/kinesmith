"""Exercise the actual visual-first CLI, including project and AV schema validation."""
import json
from pathlib import Path

import pytest

from kinesmith.cli import main
from kinesmith.interchange import make_visual_request, validate_contract, verify_sources
from kinesmith.tools import write_json


@pytest.fixture
def picture(tmp_path):
    (tmp_path / "scene.html").write_text("<canvas></canvas>", encoding="utf-8")
    return {
        "schema_version": "1.0", "id": "film", "title": "月報", "revision": 1,
        "width": 640, "height": 360, "fps": "30", "duration_frames": 180,
        "prompt": "private production notes",
        "music_brief": {"theme": "資安月報", "target": "先警戒再收束", "avoid": "柔和長音",
                        "palette": "低音切分", "review": "數字前是否留白"},
        "scenes": [
            {"id": "reveal", "title": "揭露", "intent": "數字前抽掉鼓組", "engine": "canvas",
             "source": "scene.html", "start_frame": 120, "duration_frames": 45},
            {"id": "overlay", "layer": 1, "engine": "canvas", "source": "scene.html",
             "start_frame": 120, "duration_frames": 30},
        ],
    }


def test_scoring_handoff_preserves_brief_cue_and_full_picture_duration(picture, tmp_path):
    path = write_json(tmp_path / "project.json", picture)
    output = tmp_path / "music.av.json"
    assert main(["handoff", str(path), "--output", str(output), "--require-music-brief",
                 "--request", "保留旁白空間"]) == 0
    data = validate_contract(json.loads(output.read_text(encoding="utf-8")))
    request = data["requests"][0]
    assert request["status"] == "proposed" and request["scope"] == "music"
    assert request["text"].startswith("保留旁白空間")
    assert all(v in request["text"] for v in picture["music_brief"].values())
    assert picture["prompt"] not in request["text"]
    cue = data["events"][0]
    assert (cue["name"], cue["intent"], cue["start_frame"], cue["end_frame"]) == (
        "揭露", "數字前抽掉鼓組", 120, 165)
    assert data["duration"]["timeline_seconds"] == 6
    assert verify_sources(data)[0]["status"] == "unchanged"


@pytest.mark.parametrize("missing", ["brief", "intent", "target", "avoid", "palette", "theme", "review"])
def test_incomplete_scoring_handoff_preserves_previous_request(picture, tmp_path, missing):
    if missing == "brief":
        del picture["music_brief"]
    elif missing == "intent":
        picture["scenes"][0]["intent"] = "  "
    else:
        picture["music_brief"][missing] = "  "
    path = write_json(tmp_path / "project.json", picture)
    output = tmp_path / "music.av.json"
    output.write_bytes(b"previous")
    assert main(["handoff", str(path), "--output", str(output), "--require-music-brief"]) == 1
    assert output.read_bytes() == b"previous"


def test_legacy_request_and_optional_brief(picture):
    assert "資安月報" in make_visual_request(picture)["requests"][0]["text"]
    del picture["music_brief"]
    assert make_visual_request(picture, request="custom")["requests"][0]["text"] == "custom"


def test_packaged_project_schema_matches_repository():
    root = Path(__file__).resolve().parents[1]
    schema = "schemas/project-1.schema.json"
    assert (root / schema).read_bytes() == (root / "src/kinesmith" / schema).read_bytes()
