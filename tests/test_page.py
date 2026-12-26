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
