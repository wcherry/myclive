"""Constants for the Clive integration."""

DOMAIN = "clive"

CONF_URL = "url"
CONF_TOKEN = "token"

# Clive's /api/ask waits up to web.api_wait_secs (60 by default) for an
# answer; allow a little more.
REQUEST_TIMEOUT = 75

# Clive conversation id: Assist requests share one history (like a chat).
CONVERSATION = "assist"

YES_WORDS = {
    "yes", "yeah", "yep", "yup", "sure", "ok", "okay", "allow", "approve",
    "confirm", "go ahead", "do it", "please do", "affirmative", "correct",
}
NO_WORDS = {
    "no", "nope", "nah", "don't", "do not", "cancel", "stop", "decline",
    "deny", "never mind", "nevermind", "negative",
}
