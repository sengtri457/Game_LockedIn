import json
import os
import random

QUESTIONS_FILE = os.path.join(os.path.dirname(__file__), "questions.json")

_FALLBACK_QUESTIONS = {
    0: [
        {"question": "What does 'print()' do in Python?", "options": ["A. Saves a file", "B. Displays output", "C. Deletes data", "D. Creates a loop"], "answer": "B"},
        {"question": "Which symbol is used for comments in Python?", "options": ["A. //", "B. /*", "C. #", "D. --"], "answer": "C"},
    ],
    1: [
        {"question": "What type is the value: x = 3.14", "options": ["A. int", "B. string", "C. bool", "D. float"], "answer": "D"},
        {"question": "Which stores text in Python?", "options": ["A. int", "B. str", "C. float", "D. list"], "answer": "B"},
    ],
    2: [
        {"question": "How many times does 'for i in range(5)' loop?", "options": ["A. 4", "B. 6", "C. 5", "D. 1"], "answer": "C"},
        {"question": "Which loop runs 'while a condition is True'?", "options": ["A. for loop", "B. if loop", "C. while loop", "D. do loop"], "answer": "C"},
    ],
    3: [
        {"question": "What keyword defines a function in Python?", "options": ["A. func", "B. define", "C. def", "D. function"], "answer": "C"},
        {"question": "What does 'return' do in a function?", "options": ["A. Prints a value", "B. Deletes function", "C. Sends back a value", "D. Loops again"], "answer": "C"},
    ],
    4: [
        {"question": "What is an algorithm?", "options": ["A. A type of bug", "B. A step-by-step solution", "C. A Python keyword", "D. A data type"], "answer": "B"},
        {"question": "What does 'if x == 5' check?", "options": ["A. Sets x to 5", "B. Adds 5 to x", "C. Checks if x equals 5", "D. Deletes x"], "answer": "C"},
    ],
    5: [
        {"question": "What is the output of: len([1, 2, 3, 4])", "options": ["A. 3", "B. 5", "C. 4", "D. 1"], "answer": "C"},
        {"question": "Which method adds an item to the END of a list?", "options": ["A. insert()", "B. add()", "C. push()", "D. append()"], "answer": "D"},
    ],
    6: [
        {"question": "How do you access value 'age' in: d = {'age': 20}?", "options": ["A. d.age", "B. d['age']", "C. d->age", "D. d.get_age()"], "answer": "B"},
        {"question": "What does a Python set guarantee about its elements?", "options": ["A. They are sorted", "B. They are indexed", "C. They are unique", "D. They are immutable"], "answer": "C"},
    ],
    7: [
        {"question": "What is 'self' in a Python class method?", "options": ["A. A global variable", "B. The class itself", "C. The current instance", "D. A built-in keyword"], "answer": "C"},
        {"question": "Which OOP concept allows a subclass to reuse parent methods?", "options": ["A. Encapsulation", "B. Polymorphism", "C. Abstraction", "D. Inheritance"], "answer": "D"},
    ],
    8: [
        {"question": "Which block always runs after try/except, even on error?", "options": ["A. else", "B. final", "C. finally", "D. catch"], "answer": "C"},
        {"question": "What mode opens a file for writing, overwriting existing content?", "options": ["A. 'r'", "B. 'a'", "C. 'x'", "D. 'w'"], "answer": "D"},
    ],
    9: [
        {"question": "What is the time complexity of binary search?", "options": ["A. O(n)", "B. O(log n)", "C. O(n^2)", "D. O(1)"], "answer": "B"},
        {"question": "Which data structure uses LIFO (Last-In, First-Out) order?", "options": ["A. Queue", "B. Linked List", "C. Stack", "D. Binary Tree"], "answer": "C"},
    ],
}


def load_all_questions():
    """Load question pool from JSON file, falling back to embedded data."""
    if os.path.exists(QUESTIONS_FILE):
        try:
            with open(QUESTIONS_FILE, "r") as f:
                data = json.load(f)
            if isinstance(data, dict) and len(data) > 0:
                return {int(k): v for k, v in data.items()}
        except Exception as e:
            print(f"Warning: Could not load questions.json: {e}")
    return _FALLBACK_QUESTIONS


def pick_questions_for_room(room_id, count=2):
    """Randomly pick `count` questions from the pool for a given room."""
    pool = load_all_questions().get(room_id, [])
    if len(pool) <= count:
        return list(pool)
    return random.sample(pool, count)


def get_label_for_letter(letter, options):
    """Get the full option text for the correct answer letter."""
    for opt in options:
        if opt.startswith(letter + "."):
            return opt
    return letter


ROOM_NAMES = [
    "Computer Lab",
    "Science Wing",
    "Library",
    "Admin Office",
    "Server Room",
    "Network Hub",
    "Data Center",
    "Research Lab",
    "Security Vault",
    "NOVA Core",
]


def room_name(index):
    return ROOM_NAMES[index] if 0 <= index < len(ROOM_NAMES) else "Unknown"
