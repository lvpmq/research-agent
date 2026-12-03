from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Reads GOOGLE_API_KEY from your .env file
load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
print(llm.invoke("Say hello in one short sentence.").content)