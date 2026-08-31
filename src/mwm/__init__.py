"""Mechanical world model MVP primitives."""

from .oracle_mobility import Contact, MobilityResult, analyze_contacts

__all__ = ["Contact", "MobilityResult", "analyze_contacts"]
