"""Invite-code gated onboarding for a small learning community."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


class InfraiError(RuntimeError):
    """A business response returned in the Infrai envelope."""

    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class LearnerSignup:
    email: str
    password: str
    name: str
    invite_code: str
    course_id: str
    deadline: str


@dataclass(frozen=True)
class OnboardingResult:
    user_id: str
    session_id: str
    course_id: str
    deadline: str


class InfraiClient:
    base_url = "https://api.infrai.cc/v1"

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]

    def _post(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        payload = json.dumps(body).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=payload,
            method="POST",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=15) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as error:
                status = error.code
                envelope = json.loads(error.read().decode("utf-8"))
                if status == 429 and attempt < 2:
                    delay = float(error.headers.get("Retry-After", 2**attempt))
                    time.sleep(delay)
                    continue
            except urllib.error.URLError as error:
                raise RuntimeError(f"Infrai transport error: {error.reason}") from error

            if not envelope.get("ok"):
                error = envelope.get("error", {})
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            return envelope
        raise RuntimeError("Infrai request was rate limited")

    def create_user(self, signup: LearnerSignup) -> dict[str, Any]:
        return self._post(
            "/auth/user/create",
            {
                "email": signup.email,
                "password": signup.password,
                "name": signup.name,
                "metadata": {"course_id": signup.course_id, "deadline": signup.deadline},
                "vendor": "in-house",
                "mode": "default_vendor",
                "idempotency_key": f"invite:{signup.email}:{signup.course_id}",
            },
        )

    def create_session(self, user_id: str) -> dict[str, Any]:
        return self._post(
            "/auth/session/create",
            {"user_id": user_id, "method": "password", "mfa_factor": None, "require_mfa": False},
        )


def onboard_learner(
    signup: LearnerSignup,
    client: InfraiClient,
    invite_codes: dict[str, str],
) -> OnboardingResult:
    """Accept only a course-bound code, then create the learner and session."""
    if invite_codes.get(signup.invite_code) != signup.course_id:
        raise ValueError("invite code is not valid for this course")

    user = client.create_user(signup)
    user_id = user["data"]["user_id"]
    session = client.create_session(user_id)
    session_id = session["data"]["session_id"]
    return OnboardingResult(user_id, session_id, signup.course_id, signup.deadline)


def main() -> None:
    recipient = os.environ.get("INFRAI_RECIPIENT_EMAIL")
    if not recipient:
        raise RuntimeError("INFRAI_RECIPIENT_EMAIL must be set")
    signup = LearnerSignup(recipient, "correct-horse", "Lee", "PY-FOUNDATIONS", "python-101", "2026-11-30")
    result = onboard_learner(signup, InfraiClient(), {"PY-FOUNDATIONS": "python-101"})
    print(json.dumps(result.__dict__, indent=2))


if __name__ == "__main__":
    main()
