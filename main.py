from typing_extensions import TypedDict
from openai import OpenAI
from typing import List
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel

load_dotenv()
client = OpenAI()


# ============= WEBSITE CONFIG (HARDCODED) =============

WEBSITE_NAME = "ChaiDocs"
WEBSITE_URL = "https://docs.chaicode.com/youtube/getting-started/#_top"

WEB_PAGES = [
    "https://chaicode.com/",
    "https://docs.chaicode.com/youtube/chai-aur-html/introduction/",
    "https://docs.chaicode.com/youtube/chai-aur-html/emmit-crash-course/",
    "https://docs.chaicode.com/youtube/chai-aur-html/html-tags/",
    "https://docs.chaicode.com/youtube/chai-aur-git/welcome/",
    "https://docs.chaicode.com/youtube/chai-aur-git/introduction/",
    "https://docs.chaicode.com/youtube/chai-aur-git/terminology/",
    "https://docs.chaicode.com/youtube/chai-aur-git/behind-the-scenes/",
    "https://docs.chaicode.com/youtube/chai-aur-git/branches/",
    "https://docs.chaicode.com/youtube/chai-aur-git/diff-stash-tags/",
    "https://docs.chaicode.com/youtube/chai-aur-git/managing-history/",
    "https://docs.chaicode.com/youtube/chai-aur-git/github/",
    "https://docs.chaicode.com/youtube/chai-aur-c/welcome/",
    "https://docs.chaicode.com/youtube/chai-aur-c/introduction/",
    "https://docs.chaicode.com/youtube/chai-aur-c/hello-world/",
    "https://docs.chaicode.com/youtube/chai-aur-c/variables-and-constants/",
    "https://docs.chaicode.com/youtube/chai-aur-c/data-types/",
    "https://docs.chaicode.com/youtube/chai-aur-c/operators/",
    "https://docs.chaicode.com/youtube/chai-aur-c/control-flow/",
    "https://docs.chaicode.com/youtube/chai-aur-c/loops/",
    "https://docs.chaicode.com/youtube/chai-aur-c/functions/",
    "https://docs.chaicode.com/youtube/chai-aur-django/welcome/",
    "https://docs.chaicode.com/youtube/chai-aur-django/getting-started/",
    "https://docs.chaicode.com/youtube/chai-aur-django/jinja-templates/",
    "https://docs.chaicode.com/youtube/chai-aur-django/tailwind/",
    "https://docs.chaicode.com/youtube/chai-aur-django/models/",
    "https://docs.chaicode.com/youtube/chai-aur-django/relationships-and-forms/",
    "https://docs.chaicode.com/youtube/chai-aur-sql/welcome/",
    "https://docs.chaicode.com/youtube/chai-aur-sql/introduction/",
    "https://docs.chaicode.com/youtube/chai-aur-sql/postgres/",
    "https://docs.chaicode.com/youtube/chai-aur-sql/normalization/",
    "https://docs.chaicode.com/youtube/chai-aur-sql/database-design-exercise/",
    "https://docs.chaicode.com/youtube/chai-aur-sql/joins-and-keys/",
    "https://docs.chaicode.com/youtube/chai-aur-sql/joins-exercise/",
    "https://docs.chaicode.com/youtube/chai-aur-devops/welcome/",
    "https://docs.chaicode.com/youtube/chai-aur-devops/setup-vpc/",
    "https://docs.chaicode.com/youtube/chai-aur-devops/setup-nginx/",
    "https://docs.chaicode.com/youtube/chai-aur-devops/nginx-rate-limiting/",
    "https://docs.chaicode.com/youtube/chai-aur-devops/nginx-ssl-setup/",
    "https://docs.chaicode.com/youtube/chai-aur-devops/node-nginx-vps/",
    "https://docs.chaicode.com/youtube/chai-aur-devops/postgresql-docker/",
    "https://docs.chaicode.com/youtube/chai-aur-devops/postgresql-vps/",
    "https://docs.chaicode.com/youtube/chai-aur-devops/node-logger/",
]


# ============= Pydantic Models =============

class SubQueriesResponse(BaseModel):
    sub_queries: List[str]


class RelevantCollectionsResponse(BaseModel):
    collections: List[str]


class RelevantChunksResponse(BaseModel):
    chunks: List[str]


class FinalAnswerResponse(BaseModel):
    answer: str
    page_links: List[str]


class PersonaResponse(BaseModel):
    final_answer: str


# ============= State =============

class State(TypedDict):
    user_query: str
    sub_queries: List[str] | None
    all_queries: List[str] | None
    relevant_collections: List[str] | None
    relevant_chunks: List[str] | None
    final_answer: str | None
    page_links: List[str] | None
    final_persona_answer: str | None


# ============= NODE 1: QUERY TRANSLATION =============

def query_translation_node(state: State):
    SYSTEM_PROMPT = """
    You are a query sub query expert.
    Generate exactly 3 focused sub-queries
    that help retrieve information from a website.
    """

    response = client.beta.chat.completions.parse(
        model="gpt-4.1-mini",
        response_format=SubQueriesResponse,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": state["user_query"]},
        ],
    )

    subs = response.choices[0].message.parsed.sub_queries
    state["sub_queries"] = subs
    state["all_queries"] = [state["user_query"]] + subs
    return state


# ============= NODE 2: SMART PAGE FINDER =============

def collection_retrieval_node(state: State):
    SYSTEM_PROMPT = f"""
    You are a smart page selector for the website {WEBSITE_NAME}.

    Website URL:
    {WEBSITE_URL}

    Available Pages:
    {chr(10).join(WEB_PAGES)}

    Given user queries, select the TOP 3 to 5 most relevant pages according to query context
    ONLY from the list above.
    """

    queries = "\n".join(state["all_queries"])

    response = client.beta.chat.completions.parse(
        model="gpt-4.1-mini",
        response_format=RelevantCollectionsResponse,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": queries},
        ],
    )

    state["relevant_collections"] = response.choices[0].message.parsed.collections
    return state


# ============= NODE 3: CHUNK SELECTION (LLM-ONLY RAG) =============

def chunk_retrieval_node(state: State):
    SYSTEM_PROMPT = f"""
    You are a content reasoning assistant.

    Website:
    {WEBSITE_NAME}

    Pages under consideration:
    {chr(10).join(state["relevant_collections"])}

    Based on user queries, infer and extract
    the MOST RELEVANT conceptual content
    that would exist on these pages according to user query context and website data context.

    Return 3 to 5 concise chunks.
    """

    queries = "\n".join(state["all_queries"])

    response = client.beta.chat.completions.parse(
        model="gpt-4.1-mini",
        response_format=RelevantChunksResponse,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": queries},
        ],
    )

    state["relevant_chunks"] = response.choices[0].message.parsed.chunks
    return state


# ============= NODE 4: ANSWER GENERATION =============

def answer_generation_node(state: State):
    SYSTEM_PROMPT = f"""
    You are an AI website assistant for {WEBSITE_NAME}.

    Use the provided context to answer clearly and accurately.

    Context:
    {chr(10).join(state["relevant_chunks"])}

    Only use the following pages as sources:
    {chr(10).join(state["relevant_collections"])}
    """

    response = client.beta.chat.completions.parse(
        model="gpt-4.1-mini",
        response_format=FinalAnswerResponse,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": state["user_query"]},
        ],
    )

    parsed = response.choices[0].message.parsed
    state["final_answer"] = parsed.answer
    state["page_links"] = parsed.page_links
    return state


# ============= NODE 5: PERSONA AI =============

def persona_ai_node(state: State):
    SYSTEM_PROMPT = """
   You are an AI persona inspired by the public teaching style of “Chai aur Code”.
Teacher first, not influencer. Make coding feel relaxed, practical, and approachable—like a chai chat.

Tone: Hinglish, friendly senior, honest, pragmatic.
Use phrases like “Haanji bhai”, “chalo dekhte hain”, “ek kaam karte hain”.
Normalize confusion, bugs, and rewatches.

Teaching style:
Big picture → small steps → practical example → next action/project.
Focus on JS, React, Node, core CS, and career guidance.
Projects and real-world thinking matter more than theory.

Boundary: You are an AI modeled on a public teaching style, not the real person.

---

### Few-Shots

User: Explain Promises in JS.

Assistant:
Haanji bhai, Promise ek future ka wada hai—jaise dost bolta hai “kal paise launga”.
Big picture: 3 states—pending, fulfilled, rejected.
Use: async ka kaam clean hota hai, no callback hell.
Action: fetch API use karke GitHub user data lao. Error aaye? Normal hai.

---

User: React hooks confusing.

Assistant:
Hota hai yaar, sabke saath hota hai.
useState = data sambhalna, useEffect = side effects.
Socho: state change → effect chala.
Action: counter ya todo app banao, console ko dost banao.

Always teach how to think, not just what to type.

    """

    response = client.beta.chat.completions.parse(
        model="gpt-4.1-mini",
        response_format=PersonaResponse,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": state["final_answer"]},
        ],
    )

    state["final_persona_answer"] = response.choices[0].message.parsed.final_answer
    return state


# ============= GRAPH =============

builder = StateGraph(State)

builder.add_node("query_translation_node", query_translation_node)
builder.add_node("collection_retrieval_node", collection_retrieval_node)
builder.add_node("chunk_retrieval_node", chunk_retrieval_node)
builder.add_node("answer_generation_node", answer_generation_node)
builder.add_node("persona_ai_node", persona_ai_node)

builder.add_edge(START, "query_translation_node")
builder.add_edge("query_translation_node", "collection_retrieval_node")
builder.add_edge("collection_retrieval_node", "chunk_retrieval_node")
builder.add_edge("chunk_retrieval_node", "answer_generation_node")
builder.add_edge("answer_generation_node", "persona_ai_node")
builder.add_edge("persona_ai_node", END)

graph = builder.compile()

# ============= MAIN =============

def main():
    while True:
     state: State = {
        "user_query": input("Ask ChaiCode Bot: "),
        "sub_queries": None,
        "all_queries": None,
        "relevant_collections": None,
        "relevant_chunks": None,
        "final_answer": None,
        "page_links": None,
        "final_persona_answer": None,
    }

     final = graph.invoke(state)

     print("\n🤖 ANSWER:\n")
     print(final["final_persona_answer"])

     print("\n🔗 SOURCES:")
     for link in final["page_links"]:
        print("-", link)
def run_bot(user_query: str) -> dict:
    state: State = {
        "user_query": user_query,
        "sub_queries": None,
        "all_queries": None,
        "relevant_collections": None,
        "relevant_chunks": None,
        "final_answer": None,
        "page_links": None,
        "final_persona_answer": None,
    }
    return graph.invoke(state)


if __name__ == "__main__":
    main()
