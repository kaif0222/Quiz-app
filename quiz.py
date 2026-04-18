"""
Smart Quiz & Performance Analyzer System
=========================================
Author  : Kaif
Features: MCQs, Menu-Driven, Score Tracking, Performance Analysis,
          Negative Marking, Difficulty Levels, Attempt History, Leaderboard
"""

import random
import time

# ─────────────────────────────────────────────
# QUESTION BANK  (difficulty: easy / medium / hard)
# ─────────────────────────────────────────────
ALL_QUESTIONS = [
    {
        "id": 1,
        "difficulty": "easy",
        "question": "What does 'AI' stand for?",
        "options": ["A) Automated Intelligence", "B) Artificial Intelligence",
                    "C) Applied Information", "D) Assisted Integration"],
        "answer": "B",
        "topic": "AI Basics"
    },
    {
        "id": 2,
        "difficulty": "easy",
        "question": "Which of the following is a Python data type?",
        "options": ["A) Integer", "B) Pointer", "C) Char", "D) Boolean Array"],
        "answer": "A",
        "topic": "Python"
    },
    {
        "id": 3,
        "difficulty": "easy",
        "question": "What symbol is used for single-line comments in Python?",
        "options": ["A) //", "B) /*", "C) #", "D) --"],
        "answer": "C",
        "topic": "Python"
    },
    {
        "id": 4,
        "difficulty": "medium",
        "question": "What is a 'loop' in programming?",
        "options": ["A) A variable that repeats",
                    "B) A block of code that runs repeatedly",
                    "C) A function that calls itself",
                    "D) A type of error"],
        "answer": "B",
        "topic": "Programming Concepts"
    },
    {
        "id": 5,
        "difficulty": "medium",
        "question": "Which Python keyword is used to define a function?",
        "options": ["A) function", "B) define", "C) def", "D) fun"],
        "answer": "C",
        "topic": "Python"
    },
    {
        "id": 6,
        "difficulty": "medium",
        "question": "What does LLM stand for in AI?",
        "options": ["A) Large Language Model", "B) Local Learning Module",
                    "C) Logical Learning Machine", "D) Linear Language Map"],
        "answer": "A",
        "topic": "AI Basics"
    },
    {
        "id": 7,
        "difficulty": "medium",
        "question": "Which data structure stores key-value pairs in Python?",
        "options": ["A) List", "B) Tuple", "C) Set", "D) Dictionary"],
        "answer": "D",
        "topic": "Python"
    },
    {
        "id": 8,
        "difficulty": "hard",
        "question": "What is the time complexity of binary search?",
        "options": ["A) O(n)", "B) O(n²)", "C) O(log n)", "D) O(1)"],
        "answer": "C",
        "topic": "Algorithms"
    },
    {
        "id": 9,
        "difficulty": "hard",
        "question": "In agentic AI, what does 'RAG' stand for?",
        "options": ["A) Retrieval-Augmented Generation",
                    "B) Rapid Agent Generation",
                    "C) Random Action Graph",
                    "D) Recursive AI Generator"],
        "answer": "A",
        "topic": "Agentic AI"
    },
    {
        "id": 10,
        "difficulty": "hard",
        "question": "What is 'prompt engineering'?",
        "options": ["A) Building prompts using HTML",
                    "B) Designing input text to guide AI model outputs",
                    "C) Engineering a new AI model from scratch",
                    "D) Compiling code for AI hardware"],
        "answer": "B",
        "topic": "Agentic AI"
    },
]

# ─────────────────────────────────────────────
# GLOBAL STATE
# ─────────────────────────────────────────────
attempt_history = []   # stores result dicts from each attempt
leaderboard     = []   # stores {name, score, percentage} for all attempts


# ─────────────────────────────────────────────
# HELPER UTILITIES
# ─────────────────────────────────────────────

def print_line(char="─", width=55):
    """Print a decorative separator line."""
    print(char * width)


def get_valid_input(prompt, valid_options):
    """
    Keep asking until the user enters one of the valid options.
    Returns the answer in UPPERCASE.
    """
    while True:
        answer = input(prompt).strip().upper()
        if answer in valid_options:
            return answer
        print(f"  ⚠  Invalid input. Please choose from: {', '.join(valid_options)}")


def get_valid_int(prompt, low, high):
    """Keep asking until the user enters an integer in [low, high]."""
    while True:
        try:
            value = int(input(prompt).strip())
            if low <= value <= high:
                return value
            print(f"  ⚠  Please enter a number between {low} and {high}.")
        except ValueError:
            print("  ⚠  That's not a valid number. Try again.")


# ─────────────────────────────────────────────
# DIFFICULTY SELECTOR
# ─────────────────────────────────────────────

def choose_difficulty():
    """Let the player pick Easy / Medium / Hard / Mixed."""
    print_line()
    print("  SELECT DIFFICULTY LEVEL")
    print_line()
    print("  1) Easy    – 5 simple questions  (+5 per correct, -0 penalty)")
    print("  2) Medium  – 5 balanced questions (+7 per correct, -2 penalty)")
    print("  3) Hard    – 5 tough questions    (+10 per correct, -3 penalty)")
    print("  4) Mixed   – 5 random questions   (varied marks)")
    print_line()

    choice = get_valid_input("  Enter choice (1-4): ", ["1", "2", "3", "4"])

    settings = {
        "1": ("easy",   5, 0,  "Easy"),
        "2": ("medium", 7, 2,  "Medium"),
        "3": ("hard",  10, 3,  "Hard"),
        "4": ("mixed",  0, 0,  "Mixed"),   # marks handled per-question in mixed
    }

    difficulty, marks_per_correct, penalty, label = settings[choice]
    return difficulty, marks_per_correct, penalty, label


def select_questions(difficulty):
    """Return 5 questions based on chosen difficulty."""
    if difficulty == "mixed":
        pool = ALL_QUESTIONS[:]
    else:
        pool = [q for q in ALL_QUESTIONS if q["difficulty"] == difficulty]

    random.shuffle(pool)
    return pool[:5]


def marks_for_question(question, base_marks):
    """In mixed mode the marks depend on question difficulty."""
    if base_marks != 0:          # fixed difficulty mode
        return base_marks
    mapping = {"easy": 5, "medium": 7, "hard": 10}
    return mapping[question["difficulty"]]


def penalty_for_question(question, base_penalty):
    """In mixed mode the penalty depends on question difficulty."""
    if base_penalty != 0:
        return base_penalty
    mapping = {"easy": 0, "medium": 2, "hard": 3}
    return mapping[question["difficulty"]]


# ─────────────────────────────────────────────
# QUIZ ENGINE  (Custom Feature 1: Timer per question)
# ─────────────────────────────────────────────

def run_quiz(player_name):
    """Conduct the quiz and return a result dictionary."""

    difficulty, base_marks, base_penalty, diff_label = choose_difficulty()
    questions = select_questions(difficulty)

    print_line()
    print(f"  Starting {diff_label} Quiz for {player_name}!")
    print("  ⏱  You have 20 seconds per question.")
    print("  ⚠  Negative marking is ON for Medium & Hard levels.")
    print_line()
    input("  Press ENTER when you're ready...")

    # ── per-question tracking ─────────────────
    total_score      = 0
    correct_count    = 0
    wrong_count      = 0
    skipped_count    = 0
    topic_results    = {}   # topic -> {"correct": int, "total": int}
    question_log     = []   # details for performance analysis

    for index, q in enumerate(questions, start=1):
        marks    = marks_for_question(q, base_marks)
        penalty  = penalty_for_question(q, base_penalty)

        print_line()
        print(f"  Q{index} of 5  [{q['difficulty'].upper()}]  "
              f"[Topic: {q['topic']}]  [+{marks} / -{penalty}]")
        print(f"\n  {q['question']}\n")
        for opt in q["options"]:
            print(f"    {opt}")
        print("\n  (Type A/B/C/D or S to skip)")
        print_line()

        # ── timer ────────────────────────────
        start_time = time.time()
        answer = get_valid_input("  Your answer: ", ["A", "B", "C", "D", "S"])
        elapsed = round(time.time() - start_time, 1)

        if elapsed > 20:
            print(f"  ⏰  Time's up! ({elapsed}s) Treated as skipped.")
            answer = "S"

        # ── scoring ──────────────────────────
        correct = q["answer"]
        topic   = q["topic"]

        if topic not in topic_results:
            topic_results[topic] = {"correct": 0, "total": 0}
        topic_results[topic]["total"] += 1

        if answer == "S":
            skipped_count += 1
            result_label   = "SKIPPED"
        elif answer == correct:
            total_score   += marks
            correct_count += 1
            topic_results[topic]["correct"] += 1
            result_label   = f"✅ CORRECT  (+{marks} pts)"
        else:
            total_score  -= penalty
            wrong_count  += 1
            result_label  = f"❌ WRONG    (-{penalty} pts)  |  Correct: {correct}"

        print(f"\n  {result_label}   ⏱ {elapsed}s")

        question_log.append({
            "question"  : q["question"],
            "your_ans"  : answer,
            "correct"   : correct,
            "topic"     : topic,
            "difficulty": q["difficulty"],
            "result"    : "correct" if answer == correct else
                          ("skipped" if answer == "S" else "wrong"),
        })

    # ── max possible score ────────────────────
    max_score = sum(marks_for_question(q, base_marks) for q in questions)

    result = {
        "player"        : player_name,
        "difficulty"    : diff_label,
        "score"         : total_score,
        "max_score"     : max_score,
        "correct"       : correct_count,
        "wrong"         : wrong_count,
        "skipped"       : skipped_count,
        "topic_results" : topic_results,
        "question_log"  : question_log,
    }

    attempt_history.append(result)
    leaderboard.append({
        "name"      : player_name,
        "score"     : total_score,
        "max_score" : max_score,
        "difficulty": diff_label,
    })

    print_line()
    print(f"  Quiz complete!  Score: {total_score} / {max_score}")
    print_line()

    return result


# ─────────────────────────────────────────────
# PERFORMANCE ANALYSIS
# (Custom Feature 2: Personalised topic-wise feedback)
# ─────────────────────────────────────────────

def classify_performance(score, max_score):
    """Return (level, emoji) based on percentage."""
    if max_score == 0:
        return "Unrated", "❓"
    pct = (score / max_score) * 100

    if pct >= 85:
        return "Advanced",     "🏆"
    elif pct >= 60:
        return "Intermediate", "📈"
    elif pct >= 40:
        return "Beginner",     "🌱"
    else:
        return "Needs Work",   "💡"


def show_performance_analysis(result):
    """Pretty-print a detailed analysis for a quiz result."""
    score      = result["score"]
    max_score  = result["max_score"]
    pct        = round((score / max_score) * 100, 1) if max_score else 0
    level, emo = classify_performance(score, max_score)

    print_line("═")
    print("  📊  PERFORMANCE ANALYSIS")
    print_line("═")
    print(f"  Player     : {result['player']}")
    print(f"  Difficulty : {result['difficulty']}")
    print(f"  Score      : {score} / {max_score}  ({pct}%)")
    print(f"  Correct    : {result['correct']}   "
          f"Wrong: {result['wrong']}   "
          f"Skipped: {result['skipped']}")
    print(f"  Level      : {emo} {level}")
    print_line()

    # ── topic breakdown ───────────────────────
    print("  TOPIC BREAKDOWN")
    print_line("─", 40)
    for topic, data in result["topic_results"].items():
        c, t = data["correct"], data["total"]
        bar  = "█" * c + "░" * (t - c)
        print(f"  {topic:<25} {bar}  {c}/{t}")

    # ── personalised feedback ─────────────────
    print_line()
    print("  PERSONALISED FEEDBACK")
    print_line("─", 40)

    feedback_map = {
        "Advanced": [
            "  🌟 Outstanding! You have a strong grasp of the material.",
            "  💡 Try the hard difficulty if you haven't already.",
            "  🚀 Start building real projects — you're ready.",
        ],
        "Intermediate": [
            "  👍 Good work! You know the basics well.",
            "  📚 Review topics where you scored below 50%.",
            "  🔁 Retake the quiz after revising weak areas.",
        ],
        "Beginner": [
            "  🌱 You're just starting — that's perfectly fine!",
            "  📖 Focus on understanding concepts, not memorising.",
            "  🔄 Retake the Easy level to build confidence.",
        ],
        "Needs Work": [
            "  💡 Don't worry — every expert started at zero.",
            "  📝 Read through the topics one by one.",
            "  🤝 Ask for help or revisit the course materials.",
        ],
    }

    for line in feedback_map.get(level, []):
        print(line)

    # ── weak topic suggestion ─────────────────
    weak_topics = [
        t for t, d in result["topic_results"].items()
        if d["total"] > 0 and (d["correct"] / d["total"]) < 0.5
    ]
    if weak_topics:
        print_line("─", 40)
        print("  ⚠  Topics to revise:")
        for t in weak_topics:
            print(f"     → {t}")

    print_line("═")


# ─────────────────────────────────────────────
# VIEW LAST SCORE
# ─────────────────────────────────────────────

def view_last_score():
    """Show a quick summary of the most recent attempt."""
    if not attempt_history:
        print("\n  No attempts yet. Take the quiz first!\n")
        return

    r   = attempt_history[-1]
    pct = round((r["score"] / r["max_score"]) * 100, 1) if r["max_score"] else 0
    lv, em = classify_performance(r["score"], r["max_score"])

    print_line()
    print("  📋  LAST ATTEMPT SUMMARY")
    print_line()
    print(f"  Player    : {r['player']}")
    print(f"  Difficulty: {r['difficulty']}")
    print(f"  Score     : {r['score']} / {r['max_score']}  ({pct}%)")
    print(f"  Result    : {em} {lv}")
    print_line()


# ─────────────────────────────────────────────
# ATTEMPT HISTORY  (Bonus Feature)
# ─────────────────────────────────────────────

def view_attempt_history():
    """Show all past attempts in a table."""
    if not attempt_history:
        print("\n  No attempts recorded yet.\n")
        return

    print_line("═")
    print("  📂  ALL ATTEMPTS")
    print_line("═")
    print(f"  {'#':<4}{'Player':<15}{'Difficulty':<12}{'Score':<10}{'%':<8}Level")
    print_line("─", 55)

    for i, r in enumerate(attempt_history, 1):
        pct    = round((r["score"] / r["max_score"]) * 100, 1) if r["max_score"] else 0
        lv, em = classify_performance(r["score"], r["max_score"])
        print(f"  {i:<4}{r['player']:<15}{r['difficulty']:<12}"
              f"{r['score']}/{r['max_score']:<7}{pct:<8}{em} {lv}")

    print_line("═")


# ─────────────────────────────────────────────
# LEADERBOARD  (Bonus Feature)
# ─────────────────────────────────────────────

def view_leaderboard():
    """Display top scores across all sessions, sorted by percentage."""
    if not leaderboard:
        print("\n  Leaderboard is empty. Play some rounds!\n")
        return

    sorted_lb = sorted(
        leaderboard,
        key=lambda x: (x["score"] / x["max_score"]) if x["max_score"] else 0,
        reverse=True
    )

    print_line("═")
    print("  🏅  LEADERBOARD  (All Attempts)")
    print_line("═")
    print(f"  {'Rank':<6}{'Name':<15}{'Difficulty':<12}{'Score':<10}{'%'}")
    print_line("─", 55)

    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    for rank, entry in enumerate(sorted_lb, 1):
        pct   = round((entry["score"] / entry["max_score"]) * 100, 1) \
                if entry["max_score"] else 0
        medal = medals.get(rank, "  ")
        print(f"  {medal} {rank:<4}{entry['name']:<15}"
              f"{entry['difficulty']:<12}"
              f"{entry['score']}/{entry['max_score']:<6}{pct}%")

    print_line("═")


# ─────────────────────────────────────────────
# MAIN MENU
# ─────────────────────────────────────────────

def main_menu(player_name):
    """Show the main menu and route to features."""
    while True:
        print_line("═")
        print(f"  🤖  SMART QUIZ SYSTEM  |  Player: {player_name}")
        print_line("═")
        print("  1) Start Quiz")
        print("  2) View Last Score")
        print("  3) Performance Analysis (last attempt)")
        print("  4) Attempt History")
        print("  5) Leaderboard")
        print("  6) Change Player Name")
        print("  7) Exit")
        print_line()

        choice = get_valid_input("  Choose an option (1-7): ",
                                 ["1", "2", "3", "4", "5", "6", "7"])

        if choice == "1":
            result = run_quiz(player_name)
            show_performance_analysis(result)

        elif choice == "2":
            view_last_score()

        elif choice == "3":
            if attempt_history:
                show_performance_analysis(attempt_history[-1])
            else:
                print("\n  No attempts yet. Take the quiz first!\n")

        elif choice == "4":
            view_attempt_history()

        elif choice == "5":
            view_leaderboard()

        elif choice == "6":
            player_name = get_player_name()
            print(f"\n  Name updated to: {player_name}\n")

        elif choice == "7":
            print_line()
            print("  Thanks for playing! Keep learning. 🚀")
            print_line()
            break

    return


# ─────────────────────────────────────────────
# GET PLAYER NAME
# ─────────────────────────────────────────────

def get_player_name():
    """Ask for and validate the player's name."""
    while True:
        name = input("  Enter your name: ").strip()
        if len(name) >= 2:
            return name
        print("  ⚠  Name must be at least 2 characters.")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

def main():
    print_line("═")
    print("  🤖  WELCOME TO SMART QUIZ & PERFORMANCE ANALYZER")
    print_line("═")
    print("  Features:")
    print("   ✅ Multiple difficulty levels (Easy / Medium / Hard / Mixed)")
    print("   ✅ Negative marking on Medium & Hard")
    print("   ✅ 20-second timer per question")
    print("   ✅ Topic-wise performance breakdown")
    print("   ✅ Personalised feedback")
    print("   ✅ Attempt history & leaderboard")
    print_line("═")

    player_name = get_player_name()
    print(f"\n  Welcome, {player_name}! Let's get started.\n")

    main_menu(player_name)


if __name__ == "__main__":
    main()