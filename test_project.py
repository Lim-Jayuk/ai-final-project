import pytest
import main


수면_설정 = {
    "이름": "수면기록",
    "날짜열": "날짜",
    "분류열": "구분",
    "수치열": "시간",
    "최댓값": 24,
}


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