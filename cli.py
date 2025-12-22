from rag import ask

print(".NET RAG Assistant")
print("Type 'exit' to quit\n")

while True:
    question = input("> ")
    if question.lower() == "exit":
        break

    answer = ask(question)
    print("\n" + answer + "\n")
