from __future__ import annotations
import random
from typing import List, Tuple
from pathlib import Path

#  ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ 
ROOT = Path(__file__).parent
WORDS_PATH = ROOT / "data" / "words.csv"      
STAGES_DIR = ROOT / "stages"                  
MASK = "■"
YES = {"д", "да", "y", "yes", "ага"}
REPLACE_E = str.maketrans({"Ё": "Е", "ё": "е"})

#  УТИЛИТЫ 
def _norm(s: str) -> str:
    return s.strip().translate(REPLACE_E).lower()

def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")

def _print_line(s: str) -> None:  
    print(s)

# ДАННЫЕ 
def load_words() -> List[Tuple[str, str]]:
        lines = _read_text(WORDS_PATH).splitlines()
    pairs: List[Tuple[str, str]] = []
    for ln in lines:
        if ";" in ln:
            w, h = ln.split(";", 1)
            w, h = w.strip(), h.strip()
            if w and h:
                pairs.append((w, h))
    random.shuffle(pairs)
    return pairs

def count_stages() -> int:
  
    files = sorted(p for p in STAGES_DIR.glob("*.txt") if p.stem.isdigit())
    return max((-1, *(int(p.stem) for p in files))) + 1  
def stage_path(idx: int) -> Path:
    return STAGES_DIR / f"{idx}.txt"

#  ПОДГОТОВКА РАУНДА 
def create_table(word: str) -> List[str]:
    return [MASK for _ in word]

def show_status(table: List[str], hint: str, mistakes: int) -> None:
    _print_line(" ".join(table))
    _print_line(hint)
    draw_stage(mistakes)

def draw_stage(mistakes: int) -> None:
    """Читаем соответствующий файл стадии и выводим."""
    path = stage_path(mistakes) if stage_path(mistakes).exists() else stage_path(0)
    _print_line(_read_text(path))

def prompt_guess() -> str:
    return input("Назовите букву или слово целиком: ")

def ask_play_again(remaining: int) -> bool:
    if remaining <= 0:
        return False
    ans = input(f"Сыграть ещё? Осталось слов: {remaining}. [д/н]: ")
    return _norm(ans) in YES

#  ПРЕДИКАТЫ 
def is_alive(mistakes: int, total_stages: int) -> bool:
    """Жив, пока не достигнут последний файл-стадия (последняя — проигрыш)."""
    return mistakes < total_stages - 1

def is_won(table: List[str]) -> bool:
    return MASK not in table

def is_word_correct(secret: str, guess: str) -> bool:
    return _norm(secret) == _norm(guess)

#  ИЗМЕНЕНИЕ СОСТОЯНИЯ 
def apply_letter(secret: str, table: List[str], guess: str) -> tuple[bool, List[str]]:
    g = _norm(guess)
    found = False
    new_table = table[:]
    for i, ch in enumerate(secret):
        if _norm(ch) == g and new_table[i] == MASK:
            new_table[i] = ch
            found = True
    return found, new_table

def inc_mistake(m: int) -> int:
    return m + 1

#  РАУНД 
def play_round(secret: str, hint: str, total_stages: int) -> bool:
    table = create_table(secret)
    mistakes = 0
    while is_alive(mistakes, total_stages):
        show_status(table, hint, mistakes)
        answer = prompt_guess()

        if is_word_correct(secret, answer):
            table = list(secret)
            _print_line("Вы угадали слово целиком!")
            break

        if len(answer.strip()) == 1:
            ok, table = apply_letter(secret, table, answer)
            if ok and is_won(table):
                _print_line("Это была последняя буква!")
                break
            if not ok:
                mistakes = inc_mistake(mistakes)
                _print_line("Нет такой буквы. +1 часть виселицы.")
        else:
            mistakes = inc_mistake(mistakes)
            _print_line("Слово неверно. +1 часть виселицы.")

    if is_won(table):
        show_status(table, hint, mistakes)
        _print_line("Раунд выигран!")
        return True
    else:
        draw_stage(total_stages - 1)  
        _print_line(f'Раунд проигран. Было слово: "{secret}"')
        return False

#  ИГРА 
def run_game() -> None:
    words = load_words()           
    total = count_stages()         
    while words:
        secret, hint = words.pop()  
        play_round(secret, hint, total)
        if not ask_play_again(len(words)):
            break
    _print_line("Игра завершена. Спасибо!")
