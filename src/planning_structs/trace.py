"""
Traces: sequences of states and actions over one object set.

    Trace(objects=[("r1", "room"), ("r2", "room"), ("s1", "switch")],
          states=[["(robot-at r1)", "(off s1)"], ["(robot-at r2)", "(off s1)"]],
          actions=["(move r1 r2)"])

Atoms and actions may be written "(in s1 r2)", "in s1 r2", ("in", "s1", "r2") or ("in", ("s1", "r2")).

A state gives every proposition either a probability (1 known true, 0 known false, anything between
for an uncertain observation) or no probability at all (unknown). The fully observed forms are a list
of true atoms (every other atom has probability 0), a dict {atom: probability} (unlisted atoms 0) and a
vector of probabilities. Partially observed states are a PartialState (unlisted atoms unknown), None
(everything unknown), or a vector with NaN for the unknown entries.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, Iterator, Mapping, Optional, Sequence, Tuple


class PartialState:
    """A partially observed state: a probability for each listed atom, no probability for the others.

        PartialState({"(robot-at r1)": 1, "(on s1)": 0, "(off s1)": 0.8})

    Listed atoms are observations (1 = known true, 0 = known false, between = uncertain); every atom
    not listed is unknown. The goal of a planning problem, known to hold after its last action, is
    PartialState({g: 1 for g in goal}).
    """

    __slots__ = ("probabilities",)

    def __init__(self, probabilities: Optional[Mapping[Any, float]] = None):
        probabilities = dict(probabilities or {})
        for atom, p in probabilities.items():
            if isinstance(p, bool) or not isinstance(p, (int, float)) or math.isnan(p) or not 0 <= p <= 1:
                raise ValueError(f"PartialState: the probability of {atom!r} must be a number in [0, 1], got {p!r}")
        self.probabilities: Dict[Any, float] = probabilities

    def items(self):
        return self.probabilities.items()

    def __iter__(self) -> Iterator[Any]:
        return iter(self.probabilities)

    def __len__(self) -> int:
        return len(self.probabilities)

    def __eq__(self, other) -> bool:
        return isinstance(other, PartialState) and self.probabilities == other.probabilities

    def __repr__(self) -> str:
        return f"PartialState({self.probabilities!r})"


@dataclass
class Trace:
    """One trace of T transitions.

    objects  [(name, type), ...]: every object the states and actions mention, including domain
             constants.
    states   T + 1 states. Each state is an iterable of true atoms, a dict {atom: probability} (atoms
             not listed have probability 0), a vector of probabilities, a PartialState (atoms not
             listed are unknown), or None (nothing known); a whole [T + 1, P] array is also accepted.
             In vectors, NaN marks an unknown entry. Vector entries follow `proposition_order` if
             given, otherwise the propositions of Instance(domain, objects) in their order.
    actions  T actions, each an action (e.g. "(move r1 r2)"), an integer, or None for an unknown
             action. Integers index `action_order` if given, otherwise Instance(domain, objects).actions.

    Optional:
    negatives          T + 1 lists, one per state: actions known NOT to be applicable in that state
                       (same forms as `actions`). A negative example on its own (a state and an
                       action not applicable in it) is a trace with just that state, no executed
                       actions and the action in `negatives`:
                       Trace(objects, [state], [], negatives=[[action]]).
    proposition_order  the atoms naming the entries of vector states, in the data's order.
    action_order       the actions that integer actions refer to, in the data's order.

    These fields only describe the data; programs that consume traces resolve and validate them.
    """
    objects: Sequence[Tuple[str, str]]
    states: Any
    actions: Sequence[Any]
    proposition_order: Optional[Sequence[Any]] = None
    action_order: Optional[Sequence[Any]] = None
    negatives: Optional[Sequence[Sequence[Any]]] = None

    def __post_init__(self) -> None:
        n_states = len(self.actions) + 1
        if hasattr(self.states, "__len__") and len(self.states) != n_states:
            raise ValueError(f"a trace with {len(self.actions)} actions needs {n_states} states, "
                             f"got {len(self.states)}")
        if self.negatives is not None and len(self.negatives) != n_states:
            raise ValueError(f"negatives must hold one list per state ({n_states}), got {len(self.negatives)}")

    @property
    def length(self) -> int:
        """Number of transitions."""
        return len(self.actions)

    @property
    def num_negatives(self) -> int:
        """Number of negative examples (inapplicable actions) over all states."""
        return sum(len(n) for n in self.negatives) if self.negatives is not None else 0
