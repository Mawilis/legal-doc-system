"""
TITLE: WILSY HR Authenticated Named Screening Readback Gate
VERSION: v1.1.1-EXACT-FIELD-PROJECTION
AUTHORITY: Explicit release operator with current EOS HR profile-read permission.
EPITOME: Verify the deployed candidate/reviewer name read without printing, caching or exporting protected PII.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/deployment/hr_screening_authenticated_readback.py
COLLABORATION / OWNERSHIP: EOS HR hiring lifecycle, current auth and protected KMS custody.
CERTIFICATION / UPDATE DATE: 2026-12-09.
CHANGELOG: v1.1.1-EXACT-FIELD-PROJECTION restricts readback to an exact source-owned identity field allowlist; redirects, cacheable responses and non-JSON fail closed.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Token read only from a permission-restricted local file; no PII, token, or response body in logs.
TENANT BOUNDARY: Explicit full tenant and candidate/requisition IDs required; all returned scope must match.
AUTHORITY BOUNDARY: Read-only; no IAM grants or candidate stage mutation.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

VERSION = "v1.1.1-EXACT-FIELD-PROJECTION"
IDENTITY_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$")
REQUIRED = frozenset({
    "candidate_given_name", "candidate_family_name", "reviewer_display_name",
    "candidate_id", "requisition_id", "reviewer_principal_id", "tenant_id",
    "candidate_name_source", "reviewer_name_source", "reviewer_capacity",
})


def verify_identity(body: object, *, tenant: str, candidate: str,
                    requisition: str, principal: str) -> list[str]:
    """Check source and exact scope without returning or logging any PII."""
    if not isinstance(body, dict):
        return ["IDENTITY_RESPONSE_INVALID"]
    errors: list[str] = []
    if not REQUIRED.issubset(body):
        errors.append("PROTECTED_IDENTITY_FIELDS_MISSING")
    for field, expected in (("tenant_id", tenant), ("candidate_id", candidate),
                            ("requisition_id", requisition),
                            ("reviewer_principal_id", principal)):
        if body.get(field) != expected:
            errors.append("EOS_SCOPE_OR_PRINCIPAL_MISMATCH")
            break
    if (body.get("candidate_name_source") != "EOS_PROTECTED_APPLICANT_PROFILE"
            or body.get("reviewer_name_source") != "EOS_AUTHENTICATED_USERNAME"):
        errors.append("EOS_IDENTITY_SOURCE_INVALID")
    for field in ("candidate_given_name", "candidate_family_name", "reviewer_display_name"):
        value = body.get(field)
        if not isinstance(value, str) or not value.strip() or len(value) > 240:
            errors.append("EOS_NAMED_IDENTITY_UNAVAILABLE")
            break
    # The release contract is deliberately an exact projection: no address,
    # contact detail, birth date or future field may leak through this endpoint.
    if set(body) - REQUIRED:
        errors.append("PROTECTED_PROFILE_EXCESS_DATA")
    if (not isinstance(body.get("reviewer_capacity"), str)
        or not body["reviewer_capacity"].strip()
        or body["reviewer_capacity"] == "CAPACITY_NOT_AVAILABLE"):
        errors.append("EOS_REVIEWER_CAPACITY_UNAVAILABLE")
    return sorted(set(errors))


class _DenyRedirect(urllib.request.HTTPRedirectHandler):
    """Never forward the bearer token to a redirected URL or altered host."""

    def redirect_request(self, request, fp, code, msg, headers, newurl):
        raise ValueError("EOS_IDENTITY_REDIRECT_NOT_ALLOWED")


def main() -> int:
    p = argparse.ArgumentParser(description="Read-only named screening EOS production acceptance gate")
    p.add_argument("--base-url", required=True)
    p.add_argument("--tenant", required=True)
    p.add_argument("--candidate", required=True)
    p.add_argument("--requisition", required=True)
    p.add_argument("--reviewer-principal", required=True)
    p.add_argument("--token-file", required=True)
    args = p.parse_args()
    url = urllib.parse.urlsplit(args.base_url)
    if (url.scheme != "https" or not url.hostname or url.username or url.password or
            url.query or url.fragment or url.path not in ("", "/") or
            not all(IDENTITY_PATTERN.fullmatch(v) for v in
                (args.tenant, args.candidate, args.requisition, args.reviewer_principal))):
        print("HR_NAMED_READBACK_DENIED: INVALID_RELEASE_SCOPE_OR_HTTPS")
        return 2
    token_path = Path(args.token_file)
    try:
        mode = token_path.stat().st_mode & 0o777
        if mode & 0o077 or not token_path.is_file():
            raise ValueError("UNSAFE_TOKEN_FILE_PERMISSIONS")
        token = token_path.read_text().strip()
        if len(token) < 20 or any(c.isspace() for c in token):
            raise ValueError("INVALID_AUTH_TOKEN")
        endpoint = args.base_url.rstrip("/") + (
            "/api/hr/hiring/candidates/" +
            urllib.parse.quote(args.candidate, safe="") + "/screening-identity"
        )
        request = urllib.request.Request(endpoint, method="GET", headers={
            "Authorization": "Bearer " + token,
            "X-Tenant-ID": args.tenant,
            "Accept": "application/json",
            "Cache-Control": "no-store",
        })
        opener = urllib.request.build_opener(_DenyRedirect())
        with opener.open(request, timeout=12) as response:
            if response.status != 200:
                raise ValueError("EOS_IDENTITY_RESPONSE_NON_200")
            # Refuse a cached identity response or a silent content-type swap.
            directive = response.headers.get("Cache-Control", "").lower()
            if "no-store" not in directive:
                raise ValueError("EOS_IDENTITY_RESPONSE_CACHEABLE")
            content_type = response.headers.get("Content-Type", "").lower()
            if not content_type.startswith("application/json"):
                raise ValueError("EOS_IDENTITY_CONTENT_TYPE_INVALID")
            payload = response.read(8193)
            if len(payload) > 8192:
                raise ValueError("EOS_IDENTITY_RESPONSE_UNEXPECTED_SIZE")
            data = json.loads(payload)
        failures = verify_identity(
            data, tenant=args.tenant, candidate=args.candidate,
            requisition=args.requisition, principal=args.reviewer_principal,
        )
        if failures:
            print(json.dumps({"status":"HR_NAMED_READBACK_DENIED",
                              "reasons":failures}))
            return 1
        print("HR_NAMED_READBACK_VERIFIED: EOS_AUTHENTICATED_SCOPE_AND_SOURCE")
        return 0
    except urllib.error.HTTPError as e:
        # Never print upstream response bodies or its headers; they may include PII.
        status = e.code
        print("HR_NAMED_READBACK_DENIED: HTTP_" + str(status))
        return 1
    except Exception:
        print("HR_NAMED_READBACK_DENIED: SOURCE_OR_CREDENTIAL_UNAVAILABLE")
        return 1


if __name__ == "__main__":
    sys.exit(main())

# ARTIFACT: tools/eos/deployment/hr_screening_authenticated_readback.py
# VERSION: v1.1.1-EXACT-FIELD-PROJECTION
# AUTHORITY BOUNDARY: Authenticated GET only, no business mutation.
# TENANT POSTURE: Exact tenant, candidate, requisition, and reviewer scope required.
# FAIL-CLOSED POSTURE: Denial, source unavailability or excess PII fails promotion.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
