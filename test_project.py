import csv

import pytest
import main


수면_설정 = {
    "이름": "수면기록",
    "날짜열": "날짜",
    "분류열": "구분",
    "수치열": "시간",
    "최댓값": 24,
}


def test_read_raises_for_missing_input_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        main.읽기(tmp_path / "missing.csv")


def test_sleep_duration_on_same_day_and_across_midnight():
    assert main.수면시간을_시간으로("14:30~17:30") == 3
    assert main.수면시간을_시간으로("23:30~05:30") == 6


def test_sleep_duration_keeps_fractional_hours():
    assert main.수면시간을_시간으로("22:30~00:00") == pytest.approx(1.5)


def test_sleep_duration_rejects_invalid_time():
    with pytest.raises(ValueError):
        main.수면시간을_시간으로("25:00~05:00")


def test_clean_parses_sleep_intervals_and_keeps_maximum():
    rows = [
        {"날짜": "2026-03-03", "구분": "밤잠", "시간": "23:30~05:30"},
        {"날짜": "2026-04-19", "구분": "낮잠", "시간": "24"},
        {"날짜": "2026-03-14", "구분": "낮잠", "시간": ""},
    ]

    남김, 버림 = main.정제(rows, 수면_설정)

    assert 남김 == [
        ("2026-03-03", "밤잠", 6),
        ("2026-04-19", "낮잠", 24),
    ]
    assert 버림 == {
        "수치가 비어 있음": 1,
        "숫자가 아님": 0,
        "범위 밖": 0,
    }


def test_monthly_comparison_reports_counts_and_averages(capsys):
    rows = [
        ("2026-03-03", "밤잠", 6),
        ("2026-03-04", "낮잠", 4),
        ("2026-04-01", "밤잠", 8),
    ]

    main.분석하고_출력하기(rows, {"단위": "시간"})

    output = capsys.readouterr().out
    assert "2026-03: 2건, 평균 5.0 시간" in output
    assert "2026-04: 1건, 평균 8.0 시간" in output


def test_monthly_summary_exports_csv_in_month_order(tmp_path):
    rows = [
        ("2026-04-01", "밤잠", 8),
        ("2026-03-03", "밤잠", 6),
        ("2026-03-04", "낮잠", 4),
    ]
    output_path = tmp_path / "monthly_summary.csv"

    main.월별_결과를_CSV로_저장(rows, output_path, "시간")

    with open(output_path, newline="", encoding="utf-8-sig") as file:
        exported = list(csv.DictReader(file))

    assert exported == [
        {"월": "2026-03", "기록 건수": "2", "평균 수치 (시간)": "5.0"},
        {"월": "2026-04", "기록 건수": "1", "평균 수치 (시간)": "8.0"},
    ]