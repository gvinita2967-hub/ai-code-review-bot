

from reviewer import review_code

print("=" * 50)
print("       AI POWERED CODE REVIEW BOT")
print("=" * 50)

print("\nPaste your Python code below.")
print("Type END on a separate line when finished.\n")

code_lines = []

while True:
    line = input()

    if line.strip() == "END":
        break

    code_lines.append(line)

code = "\n".join(code_lines)

if not code.strip():
    print("Please provide some code to review.")
else:
    print("\nAI is reviewing your code...\n")

    try:
        result = review_code(code)
        print(result)

    except Exception as error:
        print("Review failed:", error)

# Temporary AI review test
def divide_numbers(a, b):
    return a / b

print(divide_numbers(10, 0))