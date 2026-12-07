from agent import case


def test_create_new_case(tmp_path, monkeypatch):
    monkeypatch.setattr(case, "DB_PATH", str(tmp_path / "test.db"))

    case.init_db()

    saved_case, created = case.create_case("1009", "return")

    assert created is True
    assert saved_case["order_id"] == "1009"


def test_duplicate_case(tmp_path, monkeypatch):
    monkeypatch.setattr(case, "DB_PATH", str(tmp_path / "test.db"))

    case.init_db()

    first_case, first_created = case.create_case("1009", "return")
    second_case, second_created = case.create_case("1009", "return")

    assert first_created is True
    assert second_created is False
    assert first_case["case_id"] == second_case["case_id"]


def test_different_orders(tmp_path, monkeypatch):
    monkeypatch.setattr(case, "DB_PATH", str(tmp_path / "test.db"))

    case.init_db()

    first_case, _ = case.create_case("1009", "return")
    second_case, _ = case.create_case("1010", "return")

    assert first_case["case_id"] != second_case["case_id"]