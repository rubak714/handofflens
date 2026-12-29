from streamlit.testing.v1 import AppTest


def open_page():
    page = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not page.exception
    return page


def test_the_page_opens():
    assert open_page().title[0].value == "Where work waits between teams"


def test_the_tiles_show_the_whole_log():
    tiles = {tile.label: tile.value for tile in open_page().metric}
    assert tiles["Handoffs between teams"] == "18,856"
    assert tiles["Picked up in 4 hours"] == "62%"


def test_the_filter_changes_the_numbers():
    page = open_page()
    page.button_group[0].set_value(["1 - Critical"]).run()
    assert not page.exception
    assert page.metric[0].value != "18,856"


def test_no_priority_shows_a_hint_instead_of_an_error():
    page = open_page()
    page.button_group[0].set_value([]).run()
    assert not page.exception
    assert "at least one priority" in page.info[0].value


def test_the_brief_changes_with_the_week():
    page = open_page()
    assert any("week 21 of 2016" in text.value for text in page.markdown)
    page.selectbox[0].set_value("2016-W19").run()
    assert not page.exception
    assert any("week 19 of 2016" in text.value for text in page.markdown)


def test_other_assumptions_give_another_cost():
    page = open_page()
    total = next(tile for tile in page.metric if tile.label == "Total")
    assert total.value == "€386,753"
    page.slider[0].set_value(0).run()
    total = next(tile for tile in page.metric if tile.label == "Total")
    assert total.value == "€202,907"


def test_the_whole_stuck_list_can_be_downloaded():
    page = open_page()
    page.selectbox[0].set_value("2016-W19").run()
    labels = [button.label for button in page.get("download_button")]
    assert labels == [
        "Download the brief",
        "Download all 163 stuck cases",
        "Download five weeks of KPIs",
    ]
