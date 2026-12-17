from content_automation import _valid_beats, _valid_script, _with_fixed_tags
from video_workflow import format_youtube_meta, with_chapters


def test_script_without_timestamp_is_rejected():
    assert _valid_script([{"text": "Selam!"}], 5) is None


def test_script_with_bad_or_unordered_times_is_rejected():
    assert _valid_script([{"start": "0:00", "text": "a"}, {"start": "abc", "text": "b"}], 5) is None
    assert _valid_script([{"start": "1:00", "text": "a"}, {"start": "0:30", "text": "b"}], 5) is None
    assert _valid_script([{"start": "6:00", "text": "a"}], 5) is None


def test_script_keeps_or_derives_word_targets():
    sections = _valid_script(
        [{"start": "0:00", "title": "Giriş", "text": "a", "target_words": 50}, {"start": "1:00", "text": "b"}], 3
    )
    assert sections[0]["target_words"] == 50
    assert sections[1]["target_words"] == 280  # 2 dakika x 140 kelime
    assert sections[1]["title"] == "Bölüm 2"


def test_incomplete_beats_are_rejected():
    assert _valid_beats([{"voice": "Bak!"}]) is None
    assert _valid_beats([{"time": "0-3 sn", "voice": "Bak!"}, {"time": "yok", "voice": "x"}]) is None
    assert _valid_beats([{"time": "0-3 sn", "voice": "Bak!"}])[0]["time"] == "0-3 sn"


def test_fixed_tags_are_always_kept():
    meta = _with_fixed_tags({"title": "t", "description": "d", "tags": ["oyun", "yeni"]}, {"sabit_etiketler": ["oyun", "piksel"]})
    assert meta["tags"] == ["oyun", "yeni", "piksel"]


def test_chapters_saved_in_metadata_and_10_00_does_not_block_them():
    meta = {"title": "t", "description": "Saat 10:00'da yayında.", "tags": ["x"]}
    sections = [{"start": "0:00", "title": "Giriş"}, {"start": "1:00", "title": "Oynanış"}]
    result = with_chapters(meta, sections)
    assert "0:00 Giriş" in result["description"]
    assert "0:00 Giriş" in format_youtube_meta(meta, sections)
    existing = {"title": "t", "description": "0:00 Başlangıç\n1:00 Son", "tags": []}
    assert with_chapters(existing, sections)["description"] == existing["description"]
