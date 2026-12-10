# vitaDrop AI

## Modes

Default `AI_PROVIDER=none` runs deterministic local intent handling and Markdown knowledge retrieval. No network credentials are required. The response explicitly reports `mode=fallback`; this mode does not pretend to provide open-ended generative reasoning.

Examples: “Which blood groups are compatible with A+?”, “Find A+ donors in Karachi”, “What is my availability?”, “Show critical requests”, “What is the progress of request <UUID>?”, and administrator “How many donors are registered?”. Unsupported searches require an explicit group and supported city name; the full matching REST endpoint supports all valid locations.

## Providers

Set `AI_PROVIDER=openai`, `OPENAI_API_KEY` and `AI_MODEL` to a model available to your account that supports Chat Completions tools. The adapter calls the [OpenAI Chat Completions API](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create).

Alternatively set `AI_PROVIDER=gemini`, `GEMINI_API_KEY` and `AI_MODEL` to a model supporting generateContent function calling. The adapter calls Gemini's `v1beta/models/<model>:generateContent` endpoint using the `x-goog-api-key` header, typed declarations and function responses. It preserves returned model parts and thought signatures. See [Gemini function calling](https://ai.google.dev/gemini-api/docs/function-calling).

Model names are intentionally configured, not hardcoded. Restart/recreate the backend after changing `.env`: `docker compose up -d --force-recreate backend`. Missing keys/model or provider errors fall back locally. HTTP timeout, maximum output tokens, history length and tool calls are bounded. Transient HTTP 5xx errors are retried once. Multiple tool calls count toward the total loop budget.

## Tool permissions

| Tool | Permission |
|---|---|
| check_blood_compatibility | public |
| get_compatible_donor_groups | public |
| get_application_help | public |
| search_compatible_donors | verified hospital or admin |
| get_available_donor_count | verified hospital or admin |
| get_emergency_requests | authenticated, role-filtered |
| get_request_status | authenticated, request access checked |
| get_request_progress | authenticated, request access checked |
| get_my_donor_profile | own donor |
| get_my_donation_history | own donor |
| get_my_donor_responses | own donor |
| get_admin_statistics | admin |

Every tool validates a Pydantic schema with unknown fields forbidden, receives the server's actor context and checks authorization again. There is no arbitrary SQL/code/shell tool and no mutation tool. Prompt instructions cannot override these checks.

## Persistence and privacy

Guests use `/chat/public` without stored conversations. Signed-in users create sessions, send messages, page through history and delete only their own sessions. PostgreSQL stores messages and metadata; deletion cascades only within the chosen conversation. Provider context contains at most `CHATBOT_MAX_HISTORY` messages.

The API retains authorized `structured_results` for client compatibility, but the chat widget renders only the reply text. Provider labels and raw result panels are hidden. Replies default to 1–3 short sentences under 60 words; medical caveats are limited to relevant medical questions. External providers see only allowlisted counts, statuses, compatibility and aggregate data. Phone numbers and email patterns are redacted from messages, and known actor names/emails are replaced. This is basic redaction: users must avoid sensitive patient information in chat. No clinical review or privacy compliance is claimed.

Six Markdown knowledge files cover groups, compatibility, donation screening, emergencies, application navigation and FAQs. Retrieval uses token overlap with stable ordering and returns three sources. Educational compatibility is distinct from clinical transfusion advice; urgent situations are referred to hospitals/emergency services.

## Verification and troubleshooting

Adapters and orchestration are tested with HTTP mocks, including Gemini thought-signature preservation, tool round trips, permission denial and provider failure. Live provider calls require account credentials and are not claimed as verified without them. If fallback appears unexpectedly, check provider name, model, key, account access and network connectivity. Logs deliberately omit provider bodies and secrets.
