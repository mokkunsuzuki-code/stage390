#!/usr/bin/env python3

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

SRC = ROOT / "development/stage390/authoritative-rebind"
PUB = ROOT / "docs/verification/stage390/authoritative-rebind"

SRC_UP = SRC / "upstream-stage389"
PUB_UP = PUB / "upstream-stage389"

HIST_DEV = ROOT / "development/stage390"
HIST_PUB = ROOT / "docs/verification/stage390"

EXPECTED_NEW = {
    "stage390_authoritative_upstream_binding.json": "fef7c5ae5b572bbca125d855ae044aac38c5b8762dd1661a00cb1b30ce3fa7d1",
    "stage390_authoritative_assessment_submission_schema.json": "63ba137ba312b6a6439616446143920ad24f4445b61897736b55273ef98fd405",
    "stage390_authoritative_assessment_intake_result.json": "04f0545a4eba0ec307b74db97bb560db524127b3a9baee7ee10b10f15434b63e",
    "stage390_authoritative_rebind_manifest.json": "d8d143d375ce2b9adddcecac0aa5aee4aa6e0cc9241248eff4d2d5d0642004d2",
}

EXPECTED_STAGE389 = {
    "stage389_authoritative_2of2_finalization_manifest.json": "98c7b2b3323260d165de9441ad473b20f1155b9c9e8b3f3c9481725f0d2bb172",
    "stage389_authoritative_external_proof_state_2of2.json": "34310d9e9b532c53b7033e01f9e244fb1415fbe80239d3d7350ae68df9a11555",
    "stage389_authoritative_reverification_result_2of2.json": "5ea51ee8f0685ad585c6be435569fb9e46d6ade89b5da93afac31a73a08ac2b2",
    "stage389_authoritative_opentimestamps_verified_evidence_2of2.json": "53f1a2dd950407fd7a7bbcb31cd0f6456c6f5a91cbc19bb6212afc05ad577604",
}

HISTORICAL = {
    "stage390_upstream_state.json": "8caecf6b034729980817d86a1578a5b627bd981ea179faf79342a63eec39887a",
    "stage390_assessment_contract.json": "3f81f06a7e324bb7e7c44d10d9ebe848908ce7c29f4d60516b8f1136194a6e2a",
    "stage390_assessment_intake_policy.json": "b5976e5cfd291c05dfff4cda782ea8c9718c92ef412a824e222e749b6ee63a69",
    "stage390_assessment_intake_result.json": "90f57cfdca45fe7b6f3a150302e22060ce1e6ac46d2ff2b12889ca51e8c8dc4e",
    "stage390_assessment_intake_result.sha256": "28f9f9f01b80391a22510914bc63140d9469418e8e3b4ba9c9be8e60edce94ea",
    "stage390_assessment_submission_schema.json": "01c6b0dcc11527d0eb4aba0344acb19c6bb351b2489e08e8e7a8cace7ff23a86",
    "stage390_assessor_environment_schema.json": "5c594885b07c8b4e1f5a7caae33039648839130f7378b9599245bfc9fe9e4ac6",
    "stage390_reproduction_result_schema.json": "d8ecca4ea8c4aee244c1d6f1f78db698fd8e00b66cbdacc1418f2c980f83b542",
    "verify_stage390_assessment_intake.py": "ff0722eb49ac6efa677baf94e19eb349d437733e9ebbcbc418d83ae7714de686",
    "test_stage390_fail_closed.py": "d171c5dfc10ccbd332fca38ce6c0d09d146397dd50e3f27f4ade5d5e536fb0d2",
    "README.md": "32267c3c037e6284a2abcb102f5b7462634019868b381b9a6805b07e9b5ef9e3",
}

checks = []

def sha256(path):
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

def check(name, condition):
    checks.append(
        (name, bool(condition))
    )

for name, expected in HISTORICAL.items():
    path = HIST_DEV / name

    check(
        "historical:" + name + ":exists",
        path.is_file(),
    )

    if path.is_file():
        check(
            "historical:" + name + ":sha256",
            sha256(path) == expected,
        )

for name in (
    "stage390_upstream_state.json",
    "stage390_assessment_contract.json",
    "stage390_assessment_intake_policy.json",
    "stage390_assessment_intake_result.json",
    "stage390_assessment_intake_result.sha256",
    "stage390_assessment_submission_schema.json",
    "stage390_assessor_environment_schema.json",
    "stage390_reproduction_result_schema.json",
    "README.md",
):
    a = HIST_DEV / name
    b = HIST_PUB / name

    check(
        "historical-mirror:" + name,
        a.is_file()
        and b.is_file()
        and a.read_bytes() == b.read_bytes(),
    )

for name, expected in EXPECTED_STAGE389.items():
    for base, label in (
        (SRC_UP, "source-upstream"),
        (PUB_UP, "public-upstream"),
    ):
        path = base / name
        sidecar = base / (name + ".sha256")

        check(
            label + ":" + name + ":exists",
            path.is_file(),
        )

        if path.is_file():
            check(
                label + ":" + name + ":sha256",
                sha256(path) == expected,
            )

        check(
            label + ":" + name + ":sidecar",
            sidecar.is_file()
            and sidecar.read_text(
                encoding="utf-8"
            )
            == expected + "  " + name + "\n",
        )

    check(
        "upstream-mirror:" + name,
        (SRC_UP / name).read_bytes()
        == (PUB_UP / name).read_bytes(),
    )

for name, expected in EXPECTED_NEW.items():
    for base, label in (
        (SRC, "source"),
        (PUB, "public"),
    ):
        path = base / name
        sidecar = base / (name + ".sha256")

        check(
            label + ":" + name + ":exists",
            path.is_file(),
        )

        if path.is_file():
            check(
                label + ":" + name + ":sha256",
                sha256(path) == expected,
            )

        check(
            label + ":" + name + ":sidecar",
            sidecar.is_file()
            and sidecar.read_text(
                encoding="utf-8"
            )
            == expected + "  " + name + "\n",
        )

    check(
        "new-mirror:" + name,
        (SRC / name).read_bytes()
        == (PUB / name).read_bytes(),
    )

binding = json.loads(
    (SRC / "stage390_authoritative_upstream_binding.json").read_text(
        encoding="utf-8"
    )
)

submission = json.loads(
    (SRC / "stage390_authoritative_assessment_submission_schema.json").read_text(
        encoding="utf-8"
    )
)

result = json.loads(
    (SRC / "stage390_authoritative_assessment_intake_result.json").read_text(
        encoding="utf-8"
    )
)

manifest = json.loads(
    (SRC / "stage390_authoritative_rebind_manifest.json").read_text(
        encoding="utf-8"
    )
)

stage389_state = json.loads(
    (SRC_UP / "stage389_authoritative_external_proof_state_2of2.json").read_text(
        encoding="utf-8"
    )
)

stage389_result = json.loads(
    (SRC_UP / "stage389_authoritative_reverification_result_2of2.json").read_text(
        encoding="utf-8"
    )
)

stage389_manifest = json.loads(
    (SRC_UP / "stage389_authoritative_2of2_finalization_manifest.json").read_text(
        encoding="utf-8"
    )
)

stage389_ots = json.loads(
    (SRC_UP / "stage389_authoritative_opentimestamps_verified_evidence_2of2.json").read_text(
        encoding="utf-8"
    )
)

check(
    "binding:historical-preserved",
    binding["historical_binding"]["preserved"]
    is True,
)

check(
    "binding:historical-not-rewritten",
    binding["historical_binding"]["rewritten"]
    is False,
)

check(
    "binding:new-commit",
    binding["authoritative_binding"]["source_commit"]
    == "43ca0aeff9498953ef32141a8016b1c9b21b0e71",
)

check(
    "binding:rfc3161",
    binding["authoritative_binding"]["rfc3161_verified"]
    is True,
)

check(
    "binding:ots",
    binding["authoritative_binding"]["opentimestamps_verified"]
    is True,
)

check(
    "binding:count",
    binding["authoritative_binding"]["verified_proof_count"]
    == 2,
)

check(
    "binding:dual",
    binding["authoritative_binding"]["dual_timestamp_verified"]
    is True,
)

check(
    "submission:new-commit",
    submission["upstream_binding"]["expected_stage389_commit"]
    == "43ca0aeff9498953ef32141a8016b1c9b21b0e71",
)

check(
    "submission:new-result",
    submission["upstream_binding"]["expected_stage389_result_sha256"]
    == "5ea51ee8f0685ad585c6be435569fb9e46d6ade89b5da93afac31a73a08ac2b2",
)

check(
    "result:decision",
    result["decision"]
    == "third_party_assessment_ready",
)

check(
    "result:ready",
    result["verification_status"]
    == "ready",
)

check(
    "result:upstream",
    result["upstream_binding_verified"]
    is True,
)

check(
    "result:stage389-dual",
    result["stage389_dual_timestamp_verified"]
    is True,
)

check(
    "result:no-submission",
    result["submission_present"]
    is False,
)

check(
    "result:no-reproduction-yet",
    result["independent_reproduction_completed"]
    is False,
)

check(
    "result:no-external-assessment",
    result["external_assessment_completed"]
    is False,
)

check(
    "result:no-certification",
    result["formal_certification"]
    is False,
)

check(
    "result:no-system-acceptance",
    result["system_wide_formal_acceptance"]
    is False,
)

check(
    "result:not-entire-quantum-safe",
    result["entire_system_quantum_safe"]
    is False,
)

check(
    "result:critical-zero",
    result["critical_failure_count"]
    == 0,
)

check(
    "manifest:decision",
    manifest["decision"]
    == "authoritative_stage390_assessment_intake_reverified",
)

check(
    "manifest:historical-preserved",
    manifest["historical_stage390"]["preserved"]
    is True,
)

check(
    "manifest:historical-not-rewritten",
    manifest["historical_stage390"]["rewritten"]
    is False,
)

check(
    "manifest:stage389-dual",
    manifest["authoritative_stage389"]["dual_timestamp_verified"]
    is True,
)

check(
    "manifest:stage390-ready",
    manifest["authoritative_stage390"]["decision"]
    == "third_party_assessment_ready",
)

check(
    "manifest:no-assessment",
    manifest["assessment_boundary"]["external_assessment_completed"]
    is False,
)

check(
    "manifest:no-certification",
    manifest["assessment_boundary"]["formal_certification"]
    is False,
)

for key in (
    "entire_system_quantum_safe",
    "system_wide_formal_acceptance",
    "pipeline_completed",
    "system_wide_public_release_allowed",
):
    check(
        "manifest:non-guarantee:" + key,
        manifest["non_guarantees"][key]
        is False,
    )

check(
    "stage389-state:rfc",
    stage389_state["rfc3161"]["rfc3161_verified"]
    is True,
)

check(
    "stage389-state:ots",
    stage389_state["opentimestamps"]["opentimestamps_verified"]
    is True,
)

check(
    "stage389-state:dual",
    stage389_state["dual_timestamp_verified"]
    is True,
)

check(
    "stage389-result:count",
    stage389_result["verified_proof_count"]
    == 2,
)

check(
    "stage389-result:dual",
    stage389_result["dual_timestamp_verified"]
    is True,
)

check(
    "stage389-result:critical-zero",
    stage389_result["critical_failure_count"]
    == 0,
)

check(
    "stage389-manifest:dual",
    stage389_manifest["dual_timestamp_verified"]
    is True,
)

check(
    "stage389-ots:complete",
    stage389_ots["opentimestamps"]["timestamp_complete"]
    is True,
)

check(
    "stage389-ots:verified",
    stage389_ots["opentimestamps"]["verified"]
    is True,
)

status = PUB / "status-authoritative-rebind.html"

check(
    "status:exists",
    status.is_file(),
)

if status.is_file():
    text = status.read_text(
        encoding="utf-8"
    )

    for required in (
        "Decision:</strong> third_party_assessment_ready",
        "RFC3161 verified: true",
        "OpenTimestamps verified: true",
        "Verified proof count: 2",
        "Dual timestamp verified: true",
        "Submission present: false",
        "External assessment completed: false",
        "Formal certification: false",
        "Entire system quantum safe: false",
    ):
        check(
            "status:" + required,
            required in text,
        )

failures = [
    name
    for name, passed in checks
    if not passed
]

print(
    "stage390_authoritative_rebind_check_count="
    + str(len(checks))
)

print(
    "stage390_authoritative_rebind_pass_count="
    + str(
        len(checks) - len(failures)
    )
)

print(
    "stage390_authoritative_rebind_failure_count="
    + str(len(failures))
)

if failures:
    for failure in failures:
        print("FAIL=" + failure)

    raise SystemExit(1)

print(
    "decision="
    + result["decision"]
)

print(
    "stage389_dual_timestamp_verified="
    + str(
        result["stage389_dual_timestamp_verified"]
    ).lower()
)

print(
    "submission_present="
    + str(
        result["submission_present"]
    ).lower()
)

print(
    "external_assessment_completed="
    + str(
        result["external_assessment_completed"]
    ).lower()
)

print(
    "STAGE390_AUTHORITATIVE_REBIND_VERIFICATION=PASS"
)
