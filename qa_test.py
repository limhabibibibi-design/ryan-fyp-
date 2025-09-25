from app.alba_adapter import AlbaAdapter

adapter = AlbaAdapter()

tests = [
    ("hi, how are you?", "casual"),
    ("hello Alba!", "casual"),
    ("good morning!", "casual"),
    ("what are the entry requirements for DADE?", "facts"),
    ("what's the cut off points for DADE?", "facts"),
    ("how long is the diploma?", "facts"),
    ("who do I contact for admissions?", "facts"),
    ("what jobs can I do after graduating?", "facts"),
    ("which universities can I go to after this diploma?", "facts"),
    ("are there internships?", "facts"),
    ("does DADE offer overseas exchange?", "facts"),
    ("what is diploma plus?", "facts"),
    ("who are the industry partners?", "facts"),
    ("what facilities does NYP have for AI?", "facts"),
    ("who runs the robotics club?", "unknown"),
    ("where is the student lounge?", "unknown"),
    ("when is basketball training?", "unknown"),
    ("hi Alba, how are you? also, what�s the cut off for DADE?", "combined"),
    ("hello, how long is the diploma and how are you?", "combined"),
]

def run_test():
    for i, (user_input, expected) in enumerate(tests, 1):
        print("="*80)
        print(f"TEST {i}/{len(tests)}")
        print("USER:", user_input)
        print("EXPECTED:", expected)

        answer = adapter.reply(user_input)
        print("ALBA:", answer)

if __name__ == "__main__":
    run_test()
