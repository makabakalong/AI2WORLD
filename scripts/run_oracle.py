"""Run the first deterministic geometry-to-mobility demonstration."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from mwm.oracle_mobility import AXIS_LABELS, analyze_contacts  # noqa: E402
from mwm.scenes import benchmark_scenes  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "reports" / "first_oracle_result.json",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    records: list[dict[str, object]] = []

    print("scene                dof  allowed axes   expected      status")
    print("-------------------  ---  -------------  ------------  ------")
    all_passed = True
    for scene in benchmark_scenes():
        result = analyze_contacts(scene.contacts)
        actual = tuple(result.allowed_axes())
        passed = actual == scene.expected_axes
        all_passed = all_passed and passed
        print(
            f"{scene.name:19}  {result.degrees_of_freedom:>3}  "
            f"{','.join(actual) or '-':13}  "
            f"{','.join(scene.expected_axes) or '-':12}  "
            f"{'PASS' if passed else 'FAIL'}"
        )
        records.append(
            {
                "scene_id": scene.name,
                "description_generator_only": scene.description,
                "oracle_input": {"contacts": scene.contact_input()},
                "expected_axes_generator_only": list(scene.expected_axes),
                "oracle_result": result.to_dict(),
                "matches_expected": passed,
            }
        )

    payload = {
        "run_id": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": "bilateralized_constraint_sample_nullspace",
        "twist_order": list(AXIS_LABELS),
        "all_scenes_passed": all_passed,
        "known_limitations": [
            "idealized closure constraint samples and normals are supplied",
            "contact separation and unilateral stops are not modeled",
            "friction, force magnitude, and finite travel are not modeled",
        ],
        "scenes": records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nresult: {args.output}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
