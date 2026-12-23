"""Separates what makes a plan impossible from what it depends on.

A gate appends plain strings for impossible things and ``soft(...)`` for limits that rest on a chosen number.
``GateResult`` files the second kind under ``conditions``, which make a plan CONDITIONAL instead of failing it.
"""

from __future__ import annotations


class Condition(str):
    """A broken limit without a decisive basis."""


def soft(message: str, hard_if: bool = False) -> str:
    """Mark a message as a condition, unless ``hard_if`` says the plan is truly impossible."""
    return message if hard_if else Condition(message)
