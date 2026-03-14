from pathlib import Path
from datetime import datetime, timedelta
import pytest

import project


def createState(
    wood=300,
    stone=150,
    gold=50,
    sawmill=1,
    quarry=1,
    gold_mine=1,
    warehouse=1,
):
    now = datetime.now().isoformat()
    return {
        "player": "tester",
        "resources": {
            "wood": wood,
            "stone": stone,
            "gold": gold,
        },
        "last_update": {
            "wood": now,
            "stone": now,
            "gold": now,
        },
        "buildings": {
            "sawmill": sawmill,
            "quarry": quarry,
            "gold_mine": gold_mine,
            "warehouse": warehouse,
        },
        "created_at": now,
    }


def test_formatTimeToFill_returns_full_when_limit_reached():
    assert project.formatTimeToFill(300, 300, 100) == "Full"


def test_formatTimeToFill_returns_less_than_one_hour():
    assert project.formatTimeToFill(290, 300, 20) == "<1h"


def test_formatTimeToFill_rounds_up_hours():
    assert project.formatTimeToFill(0, 100, 60) == "2h"


def test_formatTimeToFill_converts_to_days_and_rounds_up():
    assert project.formatTimeToFill(0, 1000, 40) == "2d"


def test_getWarehouseLimit_uses_building_level():
    state = createState(warehouse=3)
    assert project.getWarehouseLimit(state) == 900


def test_getProductionPerHour_uses_base_times_level_and_speed():
    state = createState(sawmill=2)
    assert project.getProductionPerHour(state, "sawmill") == 6000


def test_createNewGame_starts_with_expected_defaults():
    state = project.createNewGame("diogotest")

    assert state["player"] == "diogotest"
    assert state["resources"] == {"wood": 300, "stone": 150, "gold": 50}
    assert state["buildings"] == {
        "sawmill": 1,
        "quarry": 1,
        "gold_mine": 1,
        "warehouse": 1,
    }
    assert set(state["last_update"].keys()) == {"wood", "stone", "gold"}


def test_getElapsedSeconds_returns_non_negative_elapsed_time():
    five_minutes_ago = (datetime.now() - timedelta(minutes=5)).isoformat()
    elapsed = project.getElapsedSeconds(five_minutes_ago)
    assert 299 <= elapsed <= 301


def test_getSavePath_creates_saves_dir_and_returns_json_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    path = project.getSavePath("diogo")

    assert path == Path("saves") / "diogo.json"
    assert (tmp_path / "saves").exists()
    assert (tmp_path / "saves").is_dir()


def test_applyBuildingUpgrade_increases_level_and_spends_resources(tmp_path):
    state = createState(wood=300, stone=300, gold=300, sawmill=1)
    savePath = tmp_path / "save.json"

    project.applyBuildingUpgrade(state, "sawmill", savePath)

    assert state["buildings"]["sawmill"] == 2
    assert state["resources"] == {
        "wood": 240,
        "stone": 270,
        "gold": 290,
    }
    assert savePath.exists()


def test_applyBuildingUpgrade_does_nothing_with_insufficient_resources(tmp_path):
    state = createState(wood=10, stone=10, gold=10, sawmill=1)
    savePath = tmp_path / "save.json"

    project.applyBuildingUpgrade(state, "sawmill", savePath)

    assert state["buildings"]["sawmill"] == 1
    assert state["resources"] == {
        "wood": 10,
        "stone": 10,
        "gold": 10,
    }
    assert not savePath.exists()


def test_applyBuildingUpgrade_does_nothing_when_building_is_none(tmp_path):
    state = createState()
    original = {
        "resources": state["resources"].copy(),
        "buildings": state["buildings"].copy(),
    }
    savePath = tmp_path / "save.json"

    project.applyBuildingUpgrade(state, None, savePath)

    assert state["resources"] == original["resources"]
    assert state["buildings"] == original["buildings"]
    assert not savePath.exists()


@pytest.mark.parametrize(
    "option",
    ["1", "2", "3"],
)
def test_mainMenu_accepts_valid_options(option, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: option)
    assert project.mainMenu() == option
