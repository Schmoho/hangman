from __future__ import annotations

import random
from pathlib import Path

import streamlit as st

MAX_WRONG_GUESSES = 6
WORDS_FILE = Path(__file__).with_name("words.txt")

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

            .terminal-box {
                border: 1px solid #33ff33;
                padding: 1rem;
                white-space: pre-wrap;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title="ASCII Hangman", page_icon=":computer:")
    apply_terminal_style()

    words = load_words(WORDS_FILE)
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


if __name__ == "__main__":
    main()
