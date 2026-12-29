import io, pathlib, sys, contextlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import build

def run(tmp_path, text, rate="0.50"):
    p = tmp_path / "t.csv"
    p.write_text(text, encoding="utf-8")
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            build.main([str(p), "--rate", rate])
    except SystemExit as e:
        return str(e)
    return out.getvalue()

H = "date,purpose,miles\n"

def test_total(tmp_path):
    assert "TOTAL 15.00" in run(tmp_path, H + "2026-01-05,Practice visit,10\n2026-01-06,Practice visit,20\n")

def test_a_correction_with_negative_miles_is_fine(tmp_path):
    assert "TOTAL 5.00" in run(tmp_path, H + "2026-01-05,Practice visit,20\n2026-01-06,Correction,-10\n")

def test_bad_date_stops(tmp_path):
    assert "row 2" in run(tmp_path, H + "Jan 5,Practice visit,10\n")

def test_words_for_miles_stop(tmp_path):
    assert "row 2" in run(tmp_path, H + "2026-01-05,Practice visit,ten\n")

def test_zero_rate_stops(tmp_path):
    assert "more than zero" in run(tmp_path, H, rate="0")
