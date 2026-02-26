import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize the Groq client with your API key from .env file
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Read the knowledge base from the text file
def read_knowledge_file():
    """Read and return the contents of knowledge.txt"""
    try:
        with open("knowledge.txt", "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        print("Error: knowledge.txt not found. Please create it first.")
        exit(1)

# Get the user's question
def get_user_question():
    """Prompt the user for their question"""
    question = input("\nWhat would you like to know? ")
    return question

# Send the question to Groq with the knowledge context
def ask_groq(knowledge, question):
    """Send the question and knowledge to Groq API and return the response"""
    # Create the prompt combining knowledge and question
    prompt = f"""Here is some reference information:

{knowledge}

Based on the information above, please answer this question: {question}"""
    
    # Call the Groq API
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "user", "content": prompt}
        ],
        max_tokens=1024
    )
    
    # Extract and return the text response
    return response.choices[0].message.content

# Main program flow
def main():
    print("=== LLM Knowledge Assistant ===")
    
    # Step 1: Read the knowledge base
    print("Loading knowledge base...")
    knowledge = read_knowledge_file()
    print(f"Loaded {len(knowledge)} characters from knowledge.txt")
    
    # Step 2: Get the user's question
    question = get_user_question()
    
    # Step 3: Ask Groq
    print("\nThinking...")
    answer = ask_groq(knowledge, question)
    
    # Step 4: Display the answer
    print("\n=== Answer ===")
    print(answer)
    print("\n")

if __name__ == "__main__":
    main()
