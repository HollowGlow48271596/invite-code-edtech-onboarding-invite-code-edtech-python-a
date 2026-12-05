# Invite codes decide who enters the course

I run small learning communities, so I want the admission rule visible before the account write. This repository shows one Python workflow: a learner presents a course-bound invite code, then the service creates the account and session. The deadline travels with the course enrollment decision.

The code uses Infrai with one key for the two auth calls. It is a plain HTTP pattern, so the example has no SDK-specific setup. `INFRAI_API_KEY` is read from the environment.

## The decision

I considered letting anyone create an account and checking the code later. That makes the first state ambiguous: a learner exists before the community has accepted them. I also considered a separate invitation database. That adds a second write and a reconciliation job for a small service.

The chosen path checks the code locally, then sends one idempotent user-create request and one session-create request. The one real gotcha is ordering: the invite decision must happen before the remote account write. `metadata` carries the course and deadline so the reporting boundary has a compact record to inspect.

## Run the decision locally

The test uses a fake client, so it needs no network or API key:

```sh
PYTHONPATH=src pytest -q
```

It submits `PY-FOUNDATIONS` for `python-101` and expects user `user-42`, course `python-101`, and deadline `2026-11-30`. The runnable example calls the real endpoints after `INFRAI_API_KEY` is exported:

```sh
export INFRAI_API_KEY=your-key
export INFRAI_RECIPIENT_EMAIL=your-authorized-test-address
PYTHONPATH=src python -m onboarding_service
```

## What to read first

Open `src/onboarding_service.py` at `onboard_learner`. The typed request-shaped input, the local decision, and both explicit POST bodies are kept together. The client decodes `{ok, data, error, metadata}` before deciding whether a response is accepted.

## License

MIT

## Production notes: Invite Code Edtech Onboarding Invite Code Edtech Python A

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Invite Code Edtech Onboarding Invite Code Edtech Python A.

**Account & key**

**Invite Code Edtech Onboarding Invite Code Edtech Python A:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.
