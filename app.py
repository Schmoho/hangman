from __future__ import annotations

import html
import json
import random
from pathlib import Path

import streamlit as st

MAX_WRONG_GUESSES = 6
WORDS_FILE = Path(__file__).with_name("words.txt")
SAUSAGE_FILE = Path(__file__).with_name("sausage")
FIRST_SECRET_WORD = "Alles Liebe zum Geburtstag Mama"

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

UI_TEXT: dict[str, dict[str, str]] = {
    "de": {
        "msg_type_letter": "Gib einen Buchstaben ein und druecke Enter.",
        "nav": "NAVIGATION",
        "theme": "DESIGN",
        "language": "SPRACHE",
        "view_story": "wie das gemacht wurde",
        "view_game": "zurueck zum galgenmaennchen",
        "switch_to_msdos": "zu ms-dos wechseln",
        "switch_to_matrix": "zu matrix wechseln",
        "switch_to_english": "switch to english",
        "switch_to_german": "auf deutsch umschalten",
        "story_title": "# C:\\> WIE_DAS_GEMACHT_WURDE.TXT",
        "story_subtitle": "#### Sitzungsverlauf (aus `sausage`)",
        "story_missing_log": "Keine `sausage`-Sitzungsdatei gefunden.",
        "system_unavailable": "Systemvorgaben waren in der Sitzung vorhanden, aber in diesem Log nicht verfuegbar.",
        "no_user_messages": "Es wurden keine Nutzernachrichten aus dem Log geparst.",
        "no_boilerplate": "Kein AGENTS/SKILLS-Boilerplate-Block erkannt.",
        "story_system": "SYSTEM-PROMPT",
        "story_boilerplate": "SITZUNGS-BOILERPLATE (AGENTS / SKILLS)",
        "story_user_input": "NUTZER-EINGABEN",
        "story_timeline": "INTERLEAVED TIMELINE (NUTZER LINKS, MODELL RECHTS)",
        "story_tools_preview": "TOOL-AKTIVITAET (VORSCHAU)",
        "story_trace_meta": "TRACE-METADATEN",
        "expander_full_timeline": "Vollstaendige interleaved Timeline anzeigen",
        "expander_timeline_preview": "Timeline-Vorschau als Klartext anzeigen",
        "expander_full_tools": "Vollstaendige Tool-Trace anzeigen",
        "timeline_note": "Hinweis: Die Reihenfolge entspricht exakt der Log-Reihenfolge nach dem initialen Setup-Block.",
        "timeline_empty": "Es wurden keine chronologischen Ereignisse aus dem Log geparst.",
        "tools_empty": "Es wurden keine Tool-Aufrufe/-Ausgaben aus dem Log geparst.",
        "no_words": "Keine gueltigen Woerter in words.txt gefunden. Fuege pro Zeile ein Wort oder eine Phrase aus Buchstaben ein.",
        "game_title": "# C:\\> GALGENMAENNCHEN.EXE",
        "game_subtitle": "#### MS-DOS Galgenmaennchen v1.0",
        "guess_prompt": "C:\\> Buchstaben eingeben:",
        "guess_submit": "Eingabe",
        "input_error": "FEHLER: Gib genau einen Buchstaben A-Z ein.",
        "already_guessed": "Du hast '{letter}' bereits geraten. Versuche einen anderen.",
        "correct_guess": "Richtig: '{letter}' ist enthalten.",
        "wrong_guess": "Daneben: '{letter}' ist nicht enthalten.",
        "you_win": "### GEWONNEN. WORT = {word}",
        "game_over": "### VERLOREN. WORT = {word}",
        "play_again": "C:\\> Nochmal spielen",
        "label_word": "WORT",
        "label_misses": "FEHLER",
        "label_used": "GENUTZT",
        "label_none": "(keine)",
        "tl_user": "NUTZER",
        "tl_model": "MODELL",
        "tl_reasoning": "DENKEN",
        "tl_tool_call": "TOOL CALL",
        "tl_tool_output": "TOOL OUT",
        "tl_meta": "META",
        "meta_parsed_records": "- Geparste Log-Eintraege: {count}",
        "meta_events": "- Chronologische Ereignisse: {count}",
        "meta_tool_events": "- Tool-Trace-Ereignisse: {count}",
        "meta_token_events": "- Token-Snapshot-Ereignisse: {count}",
        "empty_placeholder": "(leer)",
    },
    "en": {
        "msg_type_letter": "Type a letter and press Enter.",
        "nav": "NAV",
        "theme": "THEME",
        "language": "LANGUAGE",
        "view_story": "how this was made",
        "view_game": "back to hangman",
        "switch_to_msdos": "switch to ms-dos",
        "switch_to_matrix": "switch to matrix",
        "switch_to_english": "switch to english",
        "switch_to_german": "switch to german",
        "story_title": "# C:\\> HOW_THIS_WAS_MADE.TXT",
        "story_subtitle": "#### Session Narrative (from `sausage`)",
        "story_missing_log": "No `sausage` session log found.",
        "system_unavailable": "System constraints were present in the session but not available in this log.",
        "no_user_messages": "No user messages were parsed from the log.",
        "no_boilerplate": "No AGENTS/SKILLS boilerplate block detected.",
        "story_system": "SYSTEM PROMPT",
        "story_boilerplate": "SESSION BOILERPLATE (AGENTS / SKILLS)",
        "story_user_input": "USER INPUT",
        "story_timeline": "INTERLEAVED TIMELINE (USER LEFT, MODEL RIGHT)",
        "story_tools_preview": "TOOL ACTIVITY (PREVIEW)",
        "story_trace_meta": "TRACE METADATA",
        "expander_full_timeline": "Show full interleaved timeline",
        "expander_timeline_preview": "Show timeline preview as plain text",
        "expander_full_tools": "Show full tool call/output trace",
        "timeline_note": "Note: timeline ordering is exactly the log order after initial setup boilerplate.",
        "timeline_empty": "No chronological events were parsed from the log.",
        "tools_empty": "No tool calls/outputs were parsed from the log.",
        "no_words": "No valid words found in words.txt. Add one alphabetic word or phrase per line.",
        "game_title": "# C:\\> ASCII HANGMAN.EXE",
        "game_subtitle": "#### MS-DOS Hangman v1.0",
        "guess_prompt": "C:\\> Enter a letter:",
        "guess_submit": "Submit",
        "input_error": "ERROR: Enter a single letter A-Z.",
        "already_guessed": "You already guessed '{letter}'. Try another.",
        "correct_guess": "Correct: '{letter}' is in the word.",
        "wrong_guess": "Miss: '{letter}' is not in the word.",
        "you_win": "### YOU WIN. WORD = {word}",
        "game_over": "### GAME OVER. WORD = {word}",
        "play_again": "C:\\> Play again",
        "label_word": "WORD",
        "label_misses": "MISSES",
        "label_used": "USED",
        "label_none": "(none)",
        "tl_user": "USER",
        "tl_model": "MODEL",
        "tl_reasoning": "THINK",
        "tl_tool_call": "TOOL CALL",
        "tl_tool_output": "TOOL OUT",
        "tl_meta": "META",
        "meta_parsed_records": "- Parsed log records: {count}",
        "meta_events": "- Chronological events: {count}",
        "meta_tool_events": "- Tool trace events: {count}",
        "meta_token_events": "- Token snapshot events: {count}",
        "empty_placeholder": "(empty)",
    },
}


def txt(key: str, **kwargs) -> str:
    language = st.session_state.get("lang", "de")
    template = UI_TEXT.get(language, UI_TEXT["de"]).get(key, key)
    return template.format(**kwargs)


def load_words(file_path: Path) -> list[str]:
    if not file_path.exists():
        return []

    words: list[str] = []
    for line in file_path.read_text(encoding="utf-8").splitlines():
        cleaned = " ".join(line.strip().split())
        if cleaned and any(ch.isalpha() for ch in cleaned) and all(
            ch.isalpha() or ch == " " for ch in cleaned
        ):
            words.append(cleaned)
    return words


def start_new_game(words: list[str], forced_word: str | None = None) -> None:
    st.session_state.secret_word = forced_word if forced_word else random.choice(words)
    st.session_state.guessed_letters = set()
    st.session_state.wrong_guesses = 0
    st.session_state.message = txt("msg_type_letter")


def masked_word(secret_word: str, guessed_letters: set[str]) -> str:
    return " ".join(
        letter if (not letter.isalpha() or letter.lower() in guessed_letters) else "_"
        for letter in secret_word
    )


def game_status(secret_word: str, guessed_letters: set[str], wrong_guesses: int) -> str:
    if all((not letter.isalpha()) or letter.lower() in guessed_letters for letter in secret_word):
        return "win"
    if wrong_guesses >= MAX_WRONG_GUESSES:
        return "lose"
    return "playing"


def theme_palette(theme: str) -> dict[str, str]:
    if theme == "msdos":
        return {
            "APP_BG": "#000000",
            "TEXT": "#c0c0c0",
            "SIDEBAR_BG": "#050505",
            "SIDEBAR_BORDER": "#5f5f5f",
            "INPUT_BG": "#000000",
            "INPUT_BORDER": "#9a9a9a",
            "BUTTON_HOVER": "#ffffff",
            "TERMINAL_BORDER": "#9a9a9a",
            "CARD_BORDER": "#707070",
            "CARD_BG": "#0a0a0a",
            "SYSTEM_BORDER": "#9a9a9a",
            "USER_BORDER": "#909090",
            "USER_BG": "#0f0f0f",
            "REASONING_BORDER": "#a0a0a0",
            "REASONING_BG": "#111111",
            "TOOLS_BORDER": "#b0b0b0",
            "TOOLS_BG": "#131313",
            "META_BORDER": "#7f7f7f",
            "META_BG": "#0d0d0d",
            "TIMELINE_BORDER": "#6f6f6f",
            "TIMELINE_BG": "#090909",
        }

    return {
        "APP_BG": "#000000",
        "TEXT": "#33ff33",
        "SIDEBAR_BG": "#020a02",
        "SIDEBAR_BORDER": "#1f4f1f",
        "INPUT_BG": "#000000",
        "INPUT_BORDER": "#33ff33",
        "BUTTON_HOVER": "#99ff99",
        "TERMINAL_BORDER": "#33ff33",
        "CARD_BORDER": "#2b6f2b",
        "CARD_BG": "#041004",
        "SYSTEM_BORDER": "#55dd55",
        "USER_BORDER": "#66aaff",
        "USER_BG": "#07111a",
        "REASONING_BORDER": "#f0c674",
        "REASONING_BG": "#1a1306",
        "TOOLS_BORDER": "#ff8fab",
        "TOOLS_BG": "#1a0a12",
        "META_BORDER": "#7dd3fc",
        "META_BG": "#07131a",
        "TIMELINE_BORDER": "#236423",
        "TIMELINE_BG": "#051105",
    }


def apply_terminal_style(theme: str) -> None:
    palette = theme_palette(theme)
    css = """
        <style>
            .stApp {
                background: __APP_BG__;
                color: __TEXT__;
                font-family: "Courier New", Courier, monospace;
            }

            .block-container {
                max-width: 900px;
                padding-top: 2rem;
            }

            section[data-testid="stSidebar"] {
                background: __SIDEBAR_BG__;
                border-right: 1px solid __SIDEBAR_BORDER__;
            }

            h1, h2, h3, p, label, div {
                color: __TEXT__ !important;
                font-family: "Courier New", Courier, monospace !important;
            }

            .stTextInput input {
                background-color: __INPUT_BG__;
                color: __TEXT__;
                border: 1px solid __INPUT_BORDER__;
                font-family: "Courier New", Courier, monospace;
            }

            .stButton button {
                background-color: __INPUT_BG__;
                color: __TEXT__;
                border: 1px solid __INPUT_BORDER__;
                font-family: "Courier New", Courier, monospace;
            }

            .stButton button:hover {
                border-color: __BUTTON_HOVER__;
                color: __BUTTON_HOVER__;
            }

            section[data-testid="stSidebar"] .stButton button {
                font-size: 0.8rem;
                padding: 0.25rem 0.5rem;
                opacity: 0.9;
            }

            .terminal-box {
                border: 1px solid __TERMINAL_BORDER__;
                padding: 1rem;
                white-space: pre-wrap;
            }

            .story-card {
                border: 1px solid __CARD_BORDER__;
                border-left: 4px solid __CARD_BORDER__;
                background: __CARD_BG__;
                padding: 0.9rem 1rem;
                margin: 0.7rem 0;
                white-space: pre-wrap;
            }

            .story-system { border-left-color: __SYSTEM_BORDER__; }
            .story-user { border-left-color: __USER_BORDER__; background: __USER_BG__; }
            .story-reasoning { border-left-color: __REASONING_BORDER__; background: __REASONING_BG__; }
            .story-tools { border-left-color: __TOOLS_BORDER__; background: __TOOLS_BG__; }
            .story-meta { border-left-color: __META_BORDER__; background: __META_BG__; }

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
                border: 1px solid __TIMELINE_BORDER__;
                background: __TIMELINE_BG__;
                border-left: 4px solid __TIMELINE_BORDER__;
                padding: 0.55rem 0.7rem;
                white-space: pre-wrap;
            }

            .timeline-card.user {
                border-left-color: __USER_BORDER__;
                background: __USER_BG__;
            }

            .timeline-card.model {
                border-left-color: __SYSTEM_BORDER__;
            }

            .timeline-card.reasoning {
                border-left-color: __REASONING_BORDER__;
                background: __REASONING_BG__;
            }

            .timeline-card.tool {
                border-left-color: __TOOLS_BORDER__;
                background: __TOOLS_BG__;
            }

            .timeline-card.meta {
                border-left-color: __META_BORDER__;
                background: __META_BG__;
            }

            .timeline-label {
                font-weight: bold;
                margin-bottom: 0.2rem;
            }
        </style>
    """
    for key, value in palette.items():
        css = css.replace(f"__{key}__", value)
    st.markdown(css, unsafe_allow_html=True)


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
    st.markdown(txt("story_title"))
    st.markdown(txt("story_subtitle"))

    rows = read_sausage_jsonl(SAUSAGE_FILE)
    if not rows:
        st.markdown(
            "<div class='story-card story-system'>"
            f"<div class='story-title'>{html.escape(txt('story_system'))}</div>"
            f"{html.escape(txt('story_missing_log'))}"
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
        system_preview = txt("system_unavailable")

    user_preview = "\n\n".join(f"{idx + 1}. {text}" for idx, text in enumerate(user_inputs[:8]))
    if not user_preview:
        user_preview = txt("no_user_messages")

    boilerplate_preview = "\n\n".join(
        f"{idx + 1}. {clipped(text, limit=450)}"
        for idx, text in enumerate(boilerplate_inputs[:3])
    )
    if not boilerplate_preview:
        boilerplate_preview = txt("no_boilerplate")

    labels = {
        "user": txt("tl_user"),
        "model": txt("tl_model"),
        "reasoning": txt("tl_reasoning"),
        "tool_call": txt("tl_tool_call"),
        "tool_output": txt("tl_tool_output"),
        "meta": txt("tl_meta"),
    }
    timeline_lines = [
        f"{item['stamp']} {labels.get(item['kind'], item['kind'].upper())}: {clipped(item['text'], limit=260)}"
        for item in timeline
    ]
    timeline_preview = timeline_lines[:24]
    if not timeline_preview:
        timeline_preview = [txt("timeline_empty")]

    tool_lines = [line for line in timeline_lines if "TOOL " in line]
    if not tool_lines:
        tool_lines = [txt("tools_empty")]

    meta_body = (
        f"{txt('meta_parsed_records', count=len(rows))}\n"
        f"{txt('meta_events', count=len(timeline))}\n"
        f"{txt('meta_tool_events', count=len([t for t in timeline if t['kind'] in ('tool_call', 'tool_output')]))}\n"
        f"{txt('meta_token_events', count=token_count_events)}\n\n"
        f"{txt('timeline_note')}"
    )

    st.markdown(
        "<div class='story-card story-system'>"
        f"<div class='story-title'>{html.escape(txt('story_system'))}</div>"
        f"{html.escape(system_preview)}"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-meta'>"
        f"<div class='story-title'>{html.escape(txt('story_boilerplate'))}</div>"
        f"{html.escape(boilerplate_preview)}"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-user'>"
        f"<div class='story-title'>{html.escape(txt('story_user_input'))}</div>"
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
        f"<div class='story-title'>{html.escape(txt('story_timeline'))}</div>"
        + "".join(timeline_html)
        + "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-tools'>"
        f"<div class='story-title'>{html.escape(txt('story_tools_preview'))}</div>"
        f"{html.escape(chr(10).join(tool_lines[:16]))}"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='story-card story-meta'>"
        f"<div class='story-title'>{html.escape(txt('story_trace_meta'))}</div>"
        f"{html.escape(meta_body)}"
        "</div>",
        unsafe_allow_html=True,
    )

    with st.expander(txt("expander_full_timeline")):
        st.code("\n".join(timeline_lines) or txt("empty_placeholder"), language="text")

    with st.expander(txt("expander_timeline_preview")):
        st.code("\n".join(timeline_preview), language="text")

    with st.expander(txt("expander_full_tools")):
        st.code("\n".join(tool_lines) or txt("empty_placeholder"), language="text")


def render_game(words: list[str]) -> None:
    if not words:
        st.error(txt("no_words"))
        return

    if "secret_word" not in st.session_state:
        start_new_game(words, forced_word=FIRST_SECRET_WORD)

    secret_word: str = st.session_state.secret_word
    guessed_letters: set[str] = st.session_state.guessed_letters
    wrong_guesses: int = st.session_state.wrong_guesses

    st.markdown(txt("game_title"))
    st.markdown(txt("game_subtitle"))

    status = game_status(secret_word, guessed_letters, wrong_guesses)

    display = (
        f"{HANGMAN_STAGES[wrong_guesses]}\n"
        f"{txt('label_word')}:   {masked_word(secret_word, guessed_letters)}\n"
        f"{txt('label_misses')}: {wrong_guesses}/{MAX_WRONG_GUESSES}\n"
        f"{txt('label_used')}:   {' '.join(sorted(guessed_letters)) if guessed_letters else txt('label_none')}\n\n"
        f"{st.session_state.message}"
    )

    st.markdown(f"<div class='terminal-box'>{display}</div>", unsafe_allow_html=True)

    if status == "playing":
        with st.form("guess_form", clear_on_submit=True):
            guess = st.text_input(txt("guess_prompt"), max_chars=1)
            submitted = st.form_submit_button(txt("guess_submit"))

        if submitted:
            letter = guess.strip().lower()

            if len(letter) != 1 or not letter.isalpha():
                st.session_state.message = txt("input_error")
            elif letter in guessed_letters:
                st.session_state.message = txt("already_guessed", letter=letter)
            else:
                guessed_letters.add(letter)
                if letter in secret_word.lower():
                    st.session_state.message = txt("correct_guess", letter=letter)
                else:
                    st.session_state.wrong_guesses += 1
                    st.session_state.message = txt("wrong_guess", letter=letter)
            st.rerun()

    else:
        if status == "win":
            st.markdown(txt("you_win", word=secret_word))
        else:
            st.markdown(txt("game_over", word=secret_word))

        if st.button(txt("play_again")):
            start_new_game(words)
            st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="Galgenmaennchen",
        page_icon=":computer:",
        initial_sidebar_state="collapsed",
    )

    if "view" not in st.session_state:
        st.session_state.view = "game"
    if "theme" not in st.session_state:
        st.session_state.theme = "msdos"
    if "lang" not in st.session_state:
        st.session_state.lang = "de"

    apply_terminal_style(st.session_state.theme)

    with st.sidebar:
        st.markdown(f"`{txt('nav')}`")
        if st.session_state.view == "game":
            if st.button(txt("view_story"), use_container_width=True):
                st.session_state.view = "how_it_was_made"
                st.rerun()
        else:
            if st.button(txt("view_game"), use_container_width=True):
                st.session_state.view = "game"
                st.rerun()

        st.markdown(f"`{txt('theme')}`")
        theme_button_label = (
            txt("switch_to_msdos")
            if st.session_state.theme == "matrix"
            else txt("switch_to_matrix")
        )
        if st.button(theme_button_label, use_container_width=True):
            st.session_state.theme = (
                "msdos" if st.session_state.theme == "matrix" else "matrix"
            )
            st.rerun()

        st.markdown(f"`{txt('language')}`")
        language_button_label = (
            txt("switch_to_english")
            if st.session_state.lang == "de"
            else txt("switch_to_german")
        )
        if st.button(language_button_label, use_container_width=True):
            st.session_state.lang = "en" if st.session_state.lang == "de" else "de"
            st.session_state.message = txt("msg_type_letter")
            st.rerun()

    words = load_words(WORDS_FILE)
    if st.session_state.view == "how_it_was_made":
        render_how_it_was_made()
    else:
        render_game(words)


if __name__ == "__main__":
    main()
