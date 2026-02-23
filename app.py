from __future__ import annotations

import html
import json
import random
from pathlib import Path

import streamlit as st

MAX_WRONG_GUESSES = 6
WORDS_FILE = Path(__file__).with_name("words.txt")
SAUSAGE_FILE = Path(__file__).with_name("sausage")

HANGMAN_STAGES = [
    r"""
  +---+
  |   |
      |
      |
      |
      |
=========
""",
    r"""
  +---+
  |   |
  O   |
      |
      |
      |
=========
""",
    r"""
  +---+
  |   |
  O   |
  |   |
      |
      |
=========
""",
    r"""
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========
""",
    r"""
  +---+
  |   |
  O   |
 /|\  |
      |
      |
=========
""",
    r"""
  +---+
  |   |
  O   |
 /|\  |
 /    |
      |
=========
""",
    r"""
  +---+
  |   |
  O   |
 /|\  |
 / \  |
      |
=========
""",
]


def load_words(file_path: Path) -> list[str]:
    if not file_path.exists():
        return []

    words: list[str] = []
    for line in file_path.read_text(encoding="utf-8").splitlines():
        cleaned = line.strip().lower()
        if cleaned.isalpha():
            words.append(cleaned)
    return words


def start_new_game(words: list[str]) -> None:
    st.session_state.secret_word = random.choice(words)
    st.session_state.guessed_letters = set()
    st.session_state.wrong_guesses = 0
    st.session_state.message = "Type a letter and press Enter."


def masked_word(secret_word: str, guessed_letters: set[str]) -> str:
    return " ".join(letter if letter in guessed_letters else "_" for letter in secret_word)


def game_status(secret_word: str, guessed_letters: set[str], wrong_guesses: int) -> str:
    if all(letter in guessed_letters for letter in secret_word):
        return "win"
    if wrong_guesses >= MAX_WRONG_GUESSES:
        return "lose"
    return "playing"


def apply_terminal_style() -> None:
    st.markdown(
        """
        <style>
            .stApp {
                background: #000000;
                color: #33ff33;
                font-family: "Courier New", Courier, monospace;
            }

            .block-container {
                max-width: 900px;
                padding-top: 2rem;
            }

            section[data-testid="stSidebar"] {
                background: #020a02;
                border-right: 1px solid #1f4f1f;
            }

            h1, h2, h3, p, label, div {
                color: #33ff33 !important;
                font-family: "Courier New", Courier, monospace !important;
            }

            .stTextInput input {
                background-color: #000000;
                color: #33ff33;
                border: 1px solid #33ff33;
                font-family: "Courier New", Courier, monospace;
            }

            .stButton button {
                background-color: #000000;
                color: #33ff33;
                border: 1px solid #33ff33;
                font-family: "Courier New", Courier, monospace;
            }

            .stButton button:hover {
                border-color: #99ff99;
                color: #99ff99;
            }

            section[data-testid="stSidebar"] .stButton button {
                font-size: 0.8rem;
                padding: 0.25rem 0.5rem;
                opacity: 0.9;
            }

            .terminal-box {
                border: 1px solid #33ff33;
                padding: 1rem;
                white-space: pre-wrap;
            }

            .story-card {
                border: 1px solid #2b6f2b;
                border-left: 4px solid #2b6f2b;
                background: #041004;
                padding: 0.9rem 1rem;
                margin: 0.7rem 0;
                white-space: pre-wrap;
            }

            .story-system { border-left-color: #55dd55; }
            .story-user { border-left-color: #66aaff; background: #07111a; }
            .story-reasoning { border-left-color: #f0c674; background: #1a1306; }
            .story-tools { border-left-color: #ff8fab; background: #1a0a12; }
            .story-meta { border-left-color: #7dd3fc; background: #07131a; }

            .story-title {
                font-weight: bold;
                letter-spacing: 0.05em;
                margin-bottom: 0.35rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def clipped(text: str, limit: int = 260) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= limit:
        return normalized
    return f"{normalized[:limit].rstrip()}..."


def read_sausage_jsonl(file_path: Path) -> list[dict]:
    if not file_path.exists():
        return []

    rows: list[dict] = []
    for line in file_path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not text:
            continue
        try:
            rows.append(json.loads(text))
        except json.JSONDecodeError:
            continue
    return rows


def extract_story_sections(
    rows: list[dict],
) -> tuple[str, list[str], list[str], list[str], int]:
    system_prompt = ""
    user_inputs: list[str] = []
    internal_trace: list[str] = []
    tool_trace: list[str] = []
    token_count_events = 0

    for index, row in enumerate(rows, start=1):
        timestamp = row.get("timestamp")
        stamp = f"[{timestamp}]" if timestamp else f"[line {index}]"
        row_type = row.get("type")
        payload = row.get("payload", {})

        if row_type == "session_meta":
            base_instructions = payload.get("base_instructions", {})
            if isinstance(base_instructions, dict):
                system_prompt = base_instructions.get("text", "") or system_prompt
            cwd = payload.get("cwd", "")
            model_provider = payload.get("model_provider", "")
            meta_line = f"{stamp} Session initialized"
            if cwd:
                meta_line += f" in {cwd}"
            if model_provider:
                meta_line += f" ({model_provider})"
            internal_trace.append(meta_line + ".")

        if row_type == "response_item":
            payload_type = payload.get("type")

            if payload_type == "message" and payload.get("role") == "user":
                for block in payload.get("content", []):
                    if block.get("type") == "input_text":
                        text = (block.get("text") or "").strip()
                        if text and text not in user_inputs:
                            user_inputs.append(text)

            if payload_type == "function_call":
                name = payload.get("name", "")
                args = payload.get("arguments", "")
                internal_trace.append(f"{stamp} Action planned: invoke `{name}`.")
                tool_trace.append(
                    f"{stamp} CALL `{name}` with args: {clipped(args, limit=220)}"
                )

            if payload_type == "reasoning":
                for summary in payload.get("summary", []):
                    summary_text = (summary.get("text") or "").strip()
                    if summary_text:
                        internal_trace.append(
                            f"{stamp} Reasoning summary: {clipped(summary_text)}"
                        )

            if payload_type == "function_call_output":
                call_id = payload.get("call_id", "")
                output = payload.get("output", "")
                tool_trace.append(
                    f"{stamp} OUTPUT `{call_id}`: {clipped(output, limit=320)}"
                )

            if payload_type == "custom_tool_call":
                name = payload.get("name", "")
                internal_trace.append(f"{stamp} Action planned: custom tool `{name}`.")

            if payload_type == "custom_tool_call_output":
                call_id = payload.get("call_id", "")
                output = payload.get("output", "")
                tool_trace.append(
                    f"{stamp} CUSTOM OUTPUT `{call_id}`: {clipped(output, limit=320)}"
                )

        if row_type == "event_msg":
            msg_type = payload.get("type")
            if msg_type == "agent_reasoning":
                text = (payload.get("text") or "").strip()
                if text:
                    internal_trace.append(
                        f"{stamp} Agent reasoning marker: {clipped(text)}"
                    )

            if msg_type == "user_message":
                text = (payload.get("message") or "").strip()
                if text and text not in user_inputs:
                    user_inputs.append(text)
                if text:
                    internal_trace.append(f"{stamp} User request observed.")

            if msg_type == "agent_message":
                text = (payload.get("message") or "").strip()
                if text:
                    internal_trace.append(
                        f"{stamp} Progress note: {clipped(text, limit=280)}"
                    )

            if msg_type == "task_started":
                internal_trace.append(f"{stamp} Task started.")

            if msg_type == "task_complete":
                internal_trace.append(f"{stamp} Task completed.")

            if msg_type == "turn_aborted":
                reason = payload.get("reason", "")
                if reason:
                    internal_trace.append(
                        f"{stamp} Turn aborted and retried ({clipped(reason)})."
                    )
                else:
                    internal_trace.append(f"{stamp} Turn aborted and retried.")

            if msg_type == "token_count":
                token_count_events += 1

    return system_prompt, user_inputs, internal_trace, tool_trace, token_count_events


def render_how_it_was_made() -> None:
    st.markdown("# C:\\> HOW_THIS_WAS_MADE.TXT")
    st.markdown("#### Session Narrative (from `sausage`)")

    rows = read_sausage_jsonl(SAUSAGE_FILE)
    if not rows:
        st.markdown(
            "<div class='story-card story-system'>"
            "<div class='story-title'>SYSTEM PROMPT</div>"
            "No `sausage` session log found."
            "</div>",
            unsafe_allow_html=True,
        )
        return

    (
        system_prompt,
        user_inputs,
        internal_trace,
        tool_trace,
        token_count_events,
    ) = extract_story_sections(rows)

    system_preview = system_prompt.strip()
    if len(system_preview) > 1400:
        system_preview = f"{system_preview[:1400].rstrip()}..."

    if not system_preview:
        system_preview = "System constraints were present in the session but not available in this log."

    user_preview = "\n\n".join(f"{idx + 1}. {text}" for idx, text in enumerate(user_inputs[:8]))
    if not user_preview:
        user_preview = "No user messages were parsed from the log."

    trace_preview = internal_trace[:18]
    if not trace_preview:
        trace_preview = ["No internal-workings events were parsed from the log."]

    tools_preview = tool_trace[:16]
    if not tools_preview:
        tools_preview = ["No tool calls/outputs were parsed from the log."]

    meta_body = (
        f"- Parsed log records: {len(rows)}\n"
        f"- Internal-workings events: {len(internal_trace)}\n"
        f"- Tool trace events: {len(tool_trace)}\n"
        f"- Token snapshot events: {token_count_events}\n\n"
        "Note: this view shows only logged, high-level summaries and tool traces."
    )

    st.markdown(
        "<div class='story-card story-system'>"
        "<div class='story-title'>SYSTEM PROMPT</div>"
        f"{html.escape(system_preview)}"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-user'>"
        "<div class='story-title'>USER INPUT</div>"
        f"{html.escape(user_preview)}"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-reasoning'>"
        "<div class='story-title'>INTERNAL WORKINGS (TIMELINE PREVIEW)</div>"
        f"{html.escape(chr(10).join(trace_preview))}"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-tools'>"
        "<div class='story-title'>TOOL ACTIVITY (PREVIEW)</div>"
        f"{html.escape(chr(10).join(tools_preview))}"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-meta'>"
        "<div class='story-title'>TRACE METADATA</div>"
        f"{html.escape(meta_body)}"
        "</div>",
        unsafe_allow_html=True,
    )

    with st.expander("Show full internal-workings trace"):
        st.code("\n".join(internal_trace) or "(empty)", language="text")

    with st.expander("Show full tool call/output trace"):
        st.code("\n".join(tool_trace) or "(empty)", language="text")


def render_game(words: list[str]) -> None:
    if not words:
        st.error("No valid words found in words.txt. Add one alphabetic word per line.")
        return

    if "secret_word" not in st.session_state:
        start_new_game(words)

    secret_word: str = st.session_state.secret_word
    guessed_letters: set[str] = st.session_state.guessed_letters
    wrong_guesses: int = st.session_state.wrong_guesses

    st.markdown("# C:\\> ASCII HANGMAN.EXE")
    st.markdown("#### MS-DOS Hangman v1.0")

    status = game_status(secret_word, guessed_letters, wrong_guesses)

    display = (
        f"{HANGMAN_STAGES[wrong_guesses]}\n"
        f"WORD:   {masked_word(secret_word, guessed_letters)}\n"
        f"MISSES: {wrong_guesses}/{MAX_WRONG_GUESSES}\n"
        f"USED:   {' '.join(sorted(guessed_letters)) if guessed_letters else '(none)'}\n\n"
        f"{st.session_state.message}"
    )

    st.markdown(f"<div class='terminal-box'>{display}</div>", unsafe_allow_html=True)

    if status == "playing":
        with st.form("guess_form", clear_on_submit=True):
            guess = st.text_input("C:\\> Enter a letter:", max_chars=1)
            submitted = st.form_submit_button("Submit")

        if submitted:
            letter = guess.strip().lower()

            if len(letter) != 1 or not letter.isalpha():
                st.session_state.message = "ERROR: Enter a single letter A-Z."
            elif letter in guessed_letters:
                st.session_state.message = f"You already guessed '{letter}'. Try another."
            else:
                guessed_letters.add(letter)
                if letter in secret_word:
                    st.session_state.message = f"Correct: '{letter}' is in the word."
                else:
                    st.session_state.wrong_guesses += 1
                    st.session_state.message = f"Miss: '{letter}' is not in the word."
            st.rerun()

    else:
        if status == "win":
            st.markdown(f"### YOU WIN. WORD = {secret_word.upper()}")
        else:
            st.markdown(f"### GAME OVER. WORD = {secret_word.upper()}")

        if st.button("C:\\> Play again"):
            start_new_game(words)
            st.rerun()


def main() -> None:
    st.set_page_config(page_title="ASCII Hangman", page_icon=":computer:")
    apply_terminal_style()

    if "view" not in st.session_state:
        st.session_state.view = "game"

    with st.sidebar:
        st.markdown("`NAV`")
        if st.session_state.view == "game":
            if st.button("how this was made", use_container_width=True):
                st.session_state.view = "how_it_was_made"
                st.rerun()
        else:
            if st.button("back to hangman", use_container_width=True):
                st.session_state.view = "game"
                st.rerun()

    words = load_words(WORDS_FILE)
    if st.session_state.view == "how_it_was_made":
        render_how_it_was_made()
    else:
        render_game(words)


if __name__ == "__main__":
    main()
