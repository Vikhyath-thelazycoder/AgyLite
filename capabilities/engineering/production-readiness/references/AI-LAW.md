<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# AI-LAW — AI transparency law and provider terms

Applies — with facet ai: static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service, cli-or-library, browser-extension.
Not applicable when: no AI feature; recheck if an AI feature is added.

## AI-LAW-01 — Tell people they are talking to an AI (blocker)

People are told when they interact with an AI system (EU AI Act Article 50, in force since 2 August 2026).

- Test: The chat or feature shows the AI notice before first use.
- Phase: Load test and launch
- Only for: markets EU
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:eu-ai-act-50

## AI-LAW-02 — Machine-readable marking of AI output (blocker)

AI-generated audio, image, video and text are marked so the marking is machine-detectable; deepfakes are labelled; systems on the market before 2 August 2026 have until 2 December 2026 for marking.

- Test: A generated file carries the marker; a deepfake shows the label.
- Phase: Load test and launch
- Only for: markets EU
- Confirm against the current official text (checked 2026-11-27); not legal advice
- Sources: C:eu-ai-act-50

## AI-LAW-03 — Provider data terms (blocker)

Use zero or limited data retention where offered, no training on customer data, and name the processing region in the privacy notice.

- Test: The provider settings and DPA are saved; the privacy notice names the region.
- Phase: Load test and launch
- Sources: A§4.7, C:general

## AI-LAW-04 — AI content rules in the Terms

The Terms state AI-content rules and who owns the output, with third-party licence limits.

- Test: The Terms contain both sections.
- Phase: Load test and launch
- Sources: A§4.5
