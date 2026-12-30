from __future__ import annotations

import copy
import json
import queue
import time
from typing import Any, Callable

from chairman_interactions import (
    GeminiInteractionError,
    delete_gemini_interactions,
    extract_json_string_field,
    stream_gemini_interaction,
)
from council_chairman import (
    build_council_chairman_prompt,
    build_council_chairman_response_format,
    parse_council_chairman_output,
    split_council_prompt,
)
from providers import (
    GEMINI_CHAIRMAN_MAX_OUTPUT_TOKENS if False else GEMINI_CHAIRMAN_ATTEMPT_TIMEOUT_SECONDS,
)
