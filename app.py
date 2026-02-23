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

            .timeline-stream {
                display: flex;
                flex-direction: column;
                gap: 0.45rem;
                margin-top: 0.4rem;
            }

            .timeline-row {
                display: flex;
                width: 100%;
            }

            .timeline-left {
                justify-content: flex-start;
            }

            .timeline-right {
                justify-content: flex-end;
            }

            .timeline-card {
                width: min(76%, 740px);
                border: 1px solid #236423;
                background: #051105;
                border-left: 4px solid #236423;
                padding: 0.55rem 0.7rem;
                white-space: pre-wrap;
            }

            .timeline-card.user {
                border-left-color: #66aaff;
                background: #06111b;
            }

            .timeline-card.model {
                border-left-color: #55dd55;
            }

            .timeline-card.reasoning {
                border-left-color: #f0c674;
                background: #191204;
            }

            .timeline-card.tool {
                border-left-color: #ff8fab;
                background: #1a0a12;
            }

            .timeline-card.meta {
                border-left-color: #7dd3fc;
                background: #07131a;
            }

            .timeline-label {
                font-weight: bold;
                margin-bottom: 0.2rem;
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


def is_user_boilerplate(text: str) -> bool:
    lowered = text.lower()
    markers = (
        "# agents.md instructions",
        "## skills",
        "<instructions>",
        "<environment_context>",
    )
    return any(marker in lowered for marker in markers)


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
) -> tuple[str, list[str], list[str], list[dict], int]:
    system_prompt = ""
    user_inputs: list[str] = []
    boilerplate_inputs: list[str] = []
    timeline: list[dict] = []
    token_count_events = 0
    saw_first_substantive_user = False

    for index, row in enumerate(rows, start=1):
        timestamp = row.get("timestamp")
        stamp = f"[{timestamp}]" if timestamp else f"[line {index}]"
        row_type = row.get("type")
        payload = row.get("payload", {})

        if row_type == "session_meta":
            base_instructions = payload.get("base_instructions", {})
            if isinstance(base_instructions, dict):
                system_prompt = base_instructions.get("text", "") or system_prompt
            timeline.append(
                {
                    "kind": "meta",
                    "stamp": stamp,
                    "text": "Session metadata loaded.",
                }
            )

        if row_type == "response_item":
            payload_type = payload.get("type")

            if payload_type == "message":
                role = payload.get("role")
                blocks = payload.get("content", [])
                text_parts: list[str] = []
                for block in blocks:
                    if block.get("type") in ("input_text", "output_text"):
                        text_value = (block.get("text") or "").strip()
                        if text_value:
                            text_parts.append(text_value)
                text = "\n".join(text_parts).strip()

                if role == "user" and text:
                    if not saw_first_substantive_user and is_user_boilerplate(text):
                        boilerplate_inputs.append(text)
                    else:
                        saw_first_substantive_user = True
                        if text not in user_inputs:
                            user_inputs.append(text)
                        timeline.append({"kind": "user", "stamp": stamp, "text": text})

                if role == "assistant" and text and saw_first_substantive_user:
                    timeline.append({"kind": "model", "stamp": stamp, "text": text})

            if payload_type == "function_call":
                name = payload.get("name", "")
                args = payload.get("arguments", "")
                timeline.append(
                    {
                        "kind": "tool_call",
                        "stamp": stamp,
                        "text": f"CALL `{name}` args: {clipped(args, limit=220)}",
                    }
                )

            if payload_type == "reasoning":
                for summary in payload.get("summary", []):
                    summary_text = (summary.get("text") or "").strip()
                    if summary_text:
                        timeline.append(
                            {
                                "kind": "reasoning",
                                "stamp": stamp,
                                "text": f"Reasoning summary: {summary_text}",
                            }
                        )

            if payload_type == "function_call_output":
                call_id = payload.get("call_id", "")
                output = payload.get("output", "")
                timeline.append(
                    {
                        "kind": "tool_output",
                        "stamp": stamp,
                        "text": f"OUTPUT `{call_id}`: {clipped(output, limit=320)}",
                    }
                )

            if payload_type == "custom_tool_call":
                name = payload.get("name", "")
                timeline.append(
                    {
                        "kind": "tool_call",
                        "stamp": stamp,
                        "text": f"CUSTOM CALL `{name}`.",
                    }
                )

            if payload_type == "custom_tool_call_output":
                call_id = payload.get("call_id", "")
                output = payload.get("output", "")
                timeline.append(
                    {
                        "kind": "tool_output",
                        "stamp": stamp,
                        "text": f"CUSTOM OUTPUT `{call_id}`: {clipped(output, limit=320)}",
                    }
                )

        if row_type == "event_msg":
            msg_type = payload.get("type")
            if msg_type == "agent_reasoning":
                text = (payload.get("text") or "").strip()
                if text:
                    timeline.append(
                        {
                            "kind": "reasoning",
                            "stamp": stamp,
                            "text": f"Reasoning marker: {text}",
                        }
                    )

            if msg_type == "task_started":
                timeline.append({"kind": "meta", "stamp": stamp, "text": "Task started."})

            if msg_type == "task_complete":
                timeline.append({"kind": "meta", "stamp": stamp, "text": "Task completed."})

            if msg_type == "turn_aborted":
                reason = payload.get("reason", "")
                if reason:
                    timeline.append(
                        {
                            "kind": "meta",
                            "stamp": stamp,
                            "text": f"Turn aborted and retried ({clipped(reason)}).",
                        }
                    )
                else:
                    timeline.append(
                        {
                            "kind": "meta",
                            "stamp": stamp,
                            "text": "Turn aborted and retried.",
                        }
                    )

            if msg_type == "token_count":
                token_count_events += 1

    return system_prompt, user_inputs, boilerplate_inputs, timeline, token_count_events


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
        boilerplate_inputs,
        timeline,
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

    boilerplate_preview = "\n\n".join(
        f"{idx + 1}. {clipped(text, limit=450)}"
        for idx, text in enumerate(boilerplate_inputs[:3])
    )
    if not boilerplate_preview:
        boilerplate_preview = "No AGENTS/SKILLS boilerplate block detected."

    labels = {
        "user": "USER",
        "model": "MODEL",
        "reasoning": "THINK",
        "tool_call": "TOOL CALL",
        "tool_output": "TOOL OUT",
        "meta": "META",
    }
    timeline_lines = [
        f"{item['stamp']} {labels.get(item['kind'], item['kind'].upper())}: {clipped(item['text'], limit=260)}"
        for item in timeline
    ]
    timeline_preview = timeline_lines[:24]
    if not timeline_preview:
        timeline_preview = ["No chronological events were parsed from the log."]

    tool_lines = [line for line in timeline_lines if "TOOL " in line]
    if not tool_lines:
        tool_lines = ["No tool calls/outputs were parsed from the log."]

    meta_body = (
        f"- Parsed log records: {len(rows)}\n"
        f"- Chronological events: {len(timeline)}\n"
        f"- Tool trace events: {len([t for t in timeline if t['kind'] in ('tool_call', 'tool_output')])}\n"
        f"- Token snapshot events: {token_count_events}\n\n"
        "Note: timeline ordering is exactly the log order after initial setup boilerplate."
    )

    st.markdown(
        "<div class='story-card story-system'>"
        "<div class='story-title'>SYSTEM PROMPT</div>"
        f"{html.escape(system_preview)}"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-meta'>"
        "<div class='story-title'>SESSION BOILERPLATE (AGENTS / SKILLS)</div>"
        f"{html.escape(boilerplate_preview)}"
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

    timeline_html = ["<div class='timeline-stream'>"]
    for item in timeline:
        kind = item.get("kind", "meta")
        stamp = item.get("stamp", "")
        text = item.get("text", "")
        side = "timeline-left" if kind == "user" else "timeline-right"

        if kind == "model":
            klass = "model"
        elif kind == "reasoning":
            klass = "reasoning"
        elif kind in ("tool_call", "tool_output"):
            klass = "tool"
        elif kind == "user":
            klass = "user"
        else:
            klass = "meta"

        label = labels.get(kind, kind.upper())
        timeline_html.append(
            "<div class='timeline-row "
            + side
            + "'><div class='timeline-card "
            + klass
            + "'><div class='timeline-label'>"
            + html.escape(f"{stamp} {label}")
            + "</div>"
            + html.escape(clipped(text, limit=520))
            + "</div></div>"
        )
    timeline_html.append("</div>")

    st.markdown(
        "<div class='story-card story-reasoning'>"
        "<div class='story-title'>INTERLEAVED TIMELINE (USER LEFT, MODEL RIGHT)</div>"
        + "".join(timeline_html)
        + "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-tools'>"
        "<div class='story-title'>TOOL ACTIVITY (PREVIEW)</div>"
        f"{html.escape(chr(10).join(tool_lines[:16]))}"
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

    with st.expander("Show full interleaved timeline"):
        st.code("\n".join(timeline_lines) or "(empty)", language="text")

    with st.expander("Show timeline preview as plain text"):
        st.code("\n".join(timeline_preview), language="text")

    with st.expander("Show full tool call/output trace"):
        st.code("\n".join(tool_lines) or "(empty)", language="text")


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
