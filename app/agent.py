import os, requests
from langchain.agents import initialize_agent, Tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.memory import ConversationBufferMemory
from langchain.chains import RetrievalQA

os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.7)
memory = ConversationBufferMemory(memory_key="chat_history")
vectorstore = None
qa_chain = None

def init_vectorstore(docs):
    global vectorstore, qa_chain
    from .utils import build_vectorstore
    vectorstore = build_vectorstore(docs)
    if vectorstore:
        retriever = vectorstore.as_retriever()
        qa_chain = RetrievalQA.from_chain_type(llm=llm, retriever=retriever)

def faq_tool(query: str) -> str:
    if qa_chain:
        return qa_chain.run(query)
    return "No documents found. Please upload files first."

def get_weather(query: str) -> str:
    city = query.split("in")[-1].strip()
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&appid={os.getenv('OPENWEATHER_API_KEY')}"
    r = requests.get(url).json()
    return f"{city}: {r['weather'][0]['description']}, {r['main']['temp']}°C" if r.get("cod")==200 else "Weather not found."

tools = [
    Tool(name="FAQ Search", func=faq_tool, description="Answer based on uploaded files"),
    Tool(name="Weather", func=get_weather, description="Get real-time weather info")
]

agent = initialize_agent(tools=tools, llm=llm, agent="conversational-react-description", memory=memory, verbose=True)
