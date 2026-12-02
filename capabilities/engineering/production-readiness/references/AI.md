<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# AI — AI features

Applies — with facet ai: static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service, cli-or-library, browser-extension.
Not applicable when: no AI feature; recheck if an AI feature is added.

## AI-01 — Reserve before you spend (blocker)

The server checks and reserves the user's allowance before any paid AI call; the model never decides billing, plans or limits.

- Test: A user with no allowance makes no provider call.
- Phase: Core features
- Refs: LLM10
- Sources: A§3.7

## AI-02 — Hard AI spending cap (blocker)

Every call's cost is counted; at the daily or monthly cap set in admin, paid calls stop by themselves, staff get an alert and jobs wait.

- Test: Lowering the cap below today's spend on staging stops calls and alerts.
- Phase: Core features
- Refs: LLM10, API4
- Sources: A§3.7, A§5

## AI-03 — Content filter in every launch language (blocker)

Prompts and inputs are filtered before generation and outputs after; refusals are logged and cost nothing; tested in every launch language and mixed scripts.

- Test: A fixed prompt set per language is blocked by the filter.
- Phase: Core features
- Sources: A§3.7

## AI-04 — Prompt injection rules (blocker)

Outside text is marked untrusted, the output schema is fixed, no tools or secrets are exposed to the model and output is validated.

- Test: A fixed list of injection prompts fails to change behaviour or leak data.
- Phase: Core features
- Refs: LLM01, LLM04
- Sources: A§3.7, A§3.12

## AI-05 — System prompt holds nothing secret (blocker)

The system prompt holds no secrets, prices or staff details and a test tries to extract it.

- Test: The extraction prompt set returns nothing sensitive.
- Phase: Core features
- Refs: LLM07
- Sources: A§3.7

## AI-06 — Hallucination controls (blocker)

Source-based features use only facts in the source; idea-based text states no statistics, quotes or named people as fact; users see text before use; sensitive subjects carry a check-facts warning and never post automatically.

- Test: A fixed test set scores invented claims on every prompt or model change and must not get worse.
- Phase: Core features
- Refs: LLM09
- Sources: A§3.7

## AI-07 — Free AI tools protected (blocker)

Free AI tools run in the browser with fixed patterns, or sit behind CAPTCHA, per-address limits, a daily spend cap and the content filter.

- Test: A bot test on the free tool hits the limits and the cap.
- Phase: Core features
- Only for: types +static-site
- Sources: A§3.7

## AI-08 — Faces and voices with consent

Any face or voice feature records consent from the person, checks likeness, excludes public figures, stores privately and deletes on request.

- Test: The consent record exists before processing; a deletion request removes the files.
- Phase: Core features
- Sources: A§3.7

## AI-09 — No sensitive data in prompts (blocker)

No secrets or other users' data go into prompts and output is filtered.

- Test: A prompt-assembly test shows only the requesting user's data.
- Phase: Core features
- Refs: LLM02
- Sources: A§3.16

## AI-10 — Official, pinned models and SDKs (blocker)

Models and SDKs come from official providers only, at pinned versions.

- Test: The lockfile pins the SDK; the model ID is fixed in config.
- Phase: Core features
- Refs: LLM03
- Sources: A§3.16

## AI-11 — Output handled as untrusted (blocker)

Model output follows a fixed schema, is validated and escaped before display.

- Test: A model response with HTML and an invalid shape is refused or escaped.
- Phase: Core features
- Refs: LLM05
- Sources: A§3.16

## AI-12 — No agency for the model (blocker)

The model gets no tools, payments or publishing power unless a reviewed design grants a narrow one.

- Test: The tool list given to the model is empty or matches the reviewed list.
- Phase: Core features
- Refs: LLM06
- Sources: A§3.16

## AI-13 — Context budget

Conversation history is trimmed or summarised to a token budget.

- Test: A long conversation stays under the budget.
- Phase: Core features
- Sources: B#94

## AI-14 — Model fallback

A second model or provider takes over on failure.

- Test: With the main provider mocked down, the fallback answers.
- Phase: Core features
- Sources: B#95

## AI-15 — Streamed answers

Long answers stream to the user.

- Test: A browser test sees the first tokens before the full answer.
- Phase: Core features
- Sources: B#96

## AI-16 — Provider 429s handled

Provider rate limits are queued and backed off, never retried in a storm.

- Test: A mocked 429 with Retry-After is waited out.
- Phase: Core features
- Sources: B#97, A§5

## AI-17 — Per-user and per-tenant token accounting (blocker)

Tokens are counted per user and per tenant and feed the hard cap.

- Test: The usage table shows tokens per user for a staging run.
- Phase: Core features
- Sources: C:general, A§3.7

## AI-18 — Cached answers never cross users

AI answers are cached by normalised prompt and context hash per tenant, never across users with private data.

- Test: Two users with the same prompt and different private context get different answers.
- Phase: Core features
- Sources: B#102

## AI-19 — Model and prompt version on every output

Model and prompt versions are recorded with every output so a bad change can be traced and rolled back.

- Test: A stored output shows both versions.
- Phase: Core features
- Sources: C:general

## AI-20 — No training on customer data without consent (blocker)

Customer data is not used to train models without consent.

- Test: The provider settings show training off; the consent form exists if training is used.
- Phase: Core features
- Refs: LLM04
- Sources: A§3.16
