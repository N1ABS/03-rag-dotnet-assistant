from rag_enhanced_v2 import ask

print(".NET RAG Assistant (Enhanced V2)")
print("\nType 'exit' to quit\n")

while True:
    question = input("\n> ")
    if question.lower() == "exit":
        break

    answer = ask(question)
    print("\n" + answer + "\n")
