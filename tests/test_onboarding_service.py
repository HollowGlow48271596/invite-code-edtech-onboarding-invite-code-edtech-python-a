from onboarding_service import LearnerSignup, onboard_learner


class FakeClient:
    def create_user(self, signup):
        return {"data": {"user_id": "user-42"}}

    def create_session(self, user_id):
        return {"data": {"session_id": "session-42"}}


def test_course_code_controls_onboarding():
    signup = LearnerSignup("lee@example.com", "pw", "Lee", "PY-FOUNDATIONS", "python-101", "2026-11-30")
    result = onboard_learner(signup, FakeClient(), {"PY-FOUNDATIONS": "python-101"})
    assert result.user_id == "user-42"
    assert result.course_id == "python-101"
    assert result.deadline == "2026-11-30"
