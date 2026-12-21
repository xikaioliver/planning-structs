# Changelog

All notable changes to this package are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.3.0] - 2026-12-21

Negative examples and partially observed states, for ROSAME 0.4.0.

### Added
- `Trace.negatives` (optional): one list per state of actions known not to be applicable in that
  state. A negative example on its own (a state and an action not applicable in it) is a trace
  with just that state, no executed actions and the action in `negatives`:
  `Trace(objects, [state], [], negatives=[[action]])`.
- `PartialState({atom: probability})`: a partially observed state. Listed atoms have their
  probability (1 known true, 0 known false); every other atom is unknown.
- States may also be `None` (nothing known), and NaN in a vector state marks an unknown entry.
- `Trace.num_negatives`.

Existing state forms keep their meaning (unlisted atoms have probability 0), so existing code is
unaffected.

## [0.2.0] - 2026-11-06

### Added
- `Trace.proposition_order` and `Trace.action_order` (optional): the data's own order of the entries
  of vector states, and of the actions that integer actions refer to. Both default to `None`, so
  existing code is unaffected.

## [0.1.0] - 2026-11-06

First release, extracted from `rosame` 0.1.0 (`rosame.planning_structs`), where these structures were
developed.

### Added
- `Type`, `Predicate`, `ActionSchema`, `Domain`: typed STRIPS domains, with the lifted bindings of
  every (action schema, predicate) pair.
- `Object`, `Proposition`, `Action`, `Instance`: groundings on object sets, in a fixed documented
  order; grounded actions built on first use.
- `ActionModel`: symbolic lifted action models, with order-independent equality and `diff`.
- `Trace`: objects, states (symbolic or probabilistic) and actions of one trace (previously
  `rosame.Trace`).
