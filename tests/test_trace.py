import pytest

import math

from planning_structs import PartialState, Trace


def test_trace_forms_and_length():
    objs = [("r1", "room"), ("r2", "room")]
    t = Trace(objs, [["(robot-at r1)"], {"(robot-at r2)": 0.9}], ["(move r1 r2)"])
    assert t.length == 1
    assert Trace(objs, [["(robot-at r1)"], ["(robot-at r1)"]], [None]).length == 1     # unknown action


def test_states_must_be_one_more_than_actions():
    with pytest.raises(ValueError):
        Trace([("r1", "room")], [["(robot-at r1)"]], ["(move r1 r2)"])


def test_optional_orders_default_to_none_and_are_kept():
    objs = [("r1", "room"), ("r2", "room")]
    plain = Trace(objs, [["(robot-at r1)"], ["(robot-at r2)"]], ["(move r1 r2)"])
    assert plain.proposition_order is None and plain.action_order is None
    ordered = Trace(objs, [[1.0, 0.0], [0.0, 1.0]], [0],
                    proposition_order=["(robot-at r1)", "(robot-at r2)"], action_order=["(move r1 r2)"])
    assert ordered.proposition_order == ["(robot-at r1)", "(robot-at r2)"] and ordered.action_order == ["(move r1 r2)"]


def test_negatives_one_list_per_state_and_standalone_pairs():
    objs = [("r1", "room"), ("r2", "room")]
    t = Trace(objs, [["(robot-at r1)"], ["(robot-at r2)"]], ["(move r1 r2)"], negatives=[["(move r2 r1)"], []])
    assert t.num_negatives == 1 and Trace(objs, [["(robot-at r1)"]], []).num_negatives == 0
    single = Trace(objs, [["(robot-at r1)"]], [], negatives=[["(move r2 r1)", "(move r2 r2)"]])
    assert single.length == 0 and single.num_negatives == 2
    with pytest.raises(ValueError, match="one list per state"):
        Trace(objs, [["(robot-at r1)"], ["(robot-at r2)"]], ["(move r1 r2)"], negatives=[[]])


def test_partial_states_and_unknown_states():
    goal = PartialState({"(robot-at r2)": 1, ("on", ("s1",)): 0, "(off s1)": 0.8})
    assert len(goal) == 3 and dict(goal.items())["(off s1)"] == 0.8 and goal == PartialState(dict(goal.items()))
    assert len(PartialState()) == 0
    Trace([("r1", "room"), ("r2", "room")], [["(robot-at r1)"], None, goal], ["(move r1 r2)", None])
    Trace([("r1", "room")], [[1.0, math.nan]], [])                                  # NaN = unknown entry
    for bad in (1.5, -0.1, math.nan, "1", True):
        with pytest.raises(ValueError):
            PartialState({"(robot-at r1)": bad})
