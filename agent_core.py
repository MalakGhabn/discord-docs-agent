"""Agent core for streamlit_app.py: bonus_agent from discord_docs_agent.ipynb (section 7).
Written by the notebook; it reads app_config.json and app_db/, which the notebook builds."""
import json, os, re, ssl, urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

os.environ.pop("SSLKEYLOGFILE", None)
try:
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    pass

import torch
from sentence_transformers import SentenceTransformer
from langchain_chroma import Chroma
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

CFG = json.loads((Path(__file__).resolve().parent / "app_config.json").read_text(encoding="utf-8"))
REPO_DIR = Path(CFG["REPO_DIR"])


class NomicEmbeddings(OllamaEmbeddings):
    """nomic-embed-text with its task prefixes (notebook section 2a)."""
    def embed_documents(self, texts):
        return super().embed_documents([f"search_document: {t}" for t in texts])

    def embed_query(self, text):
        return super().embed_documents([f"search_query: {text}"])[0]


vectorstore = Chroma(collection_name=CFG["COLLECTION"], embedding_function=NomicEmbeddings(model=CFG["EMBED_MODEL"]),
                     persist_directory=CFG["DB_DIR"], collection_metadata={"hnsw:space": "cosine"})
image_collection = vectorstore._client.get_collection(CFG["IMAGE_COLLECTION"])
clip = SentenceTransformer(CFG["CLIP_MODEL"], device="cuda" if torch.cuda.is_available() else "cpu")


def clip_embed(items):
    return clip.encode(items, normalize_embeddings=True, show_progress_bar=False)


def search_images(query_vector, sources=None, k=CFG["IMAGE_TOP_K"], max_distance=CFG["IMAGE_MAX_DISTANCE"]):
    where = {"source": {"$in": sorted(sources)}} if sources else None
    res = image_collection.query(query_embeddings=[query_vector.tolist()], n_results=k, where=where)
    return [{**meta, "distance": d} for meta, d in zip(res["metadatas"][0], res["distances"][0]) if d <= max_distance]


def search_with_screenshots(query: str) -> str:
    docs = vectorstore.similarity_search(query, k=CFG["TOP_K"])
    text = "\n\n---\n\n".join(f"Section: {d.metadata['section']}\nURL: {d.metadata['url']}\n{d.page_content.split(chr(10), 1)[-1]}"
                              for d in docs)
    shots = search_images(clip_embed([query])[0], sources={d.metadata["source"] for d in docs})
    if shots:
        text += "\n\n---\n\nRelated screenshots:\n" + "\n".join(f"IMAGE: {s['path']} | {s['alt']} | {s['section']}" for s in shots)
    return text


search_with_screenshots.__doc__ = CFG["SEARCH_DESCRIPTION"]
search_discord_docs = tool("search_discord_docs")(search_with_screenshots)


@tool
def get_time(timezone: str = CFG["DEFAULT_TZ"]) -> str:
    """Get the current date and time. Use it whenever the answer depends on today's date or the current time,
    for example "what's today's date?" or a date to write into a file or a header.
    It only gives the date: if the request also needs content from the Discord docs, call search_discord_docs too.
    `timezone` is an IANA name like 'Asia/Tokyo' or 'Europe/London'. Default: 'Africa/Cairo' (the user's timezone)."""
    try:
        now = datetime.now(ZoneInfo(timezone))
    except (ZoneInfoNotFoundError, ValueError):
        return f"Error: '{timezone}' is not a valid IANA timezone name. Use a name like 'Africa/Cairo' or 'Asia/Tokyo'."
    return now.strftime("%A %d %B %Y, %H:%M:%S")


@tool
def check_discord_status() -> str:
    """Check the LIVE status of Discord's services from discordstatus.com. Use it when the user asks whether
    Discord, its API, the Gateway or voice is down, slow or having problems right now."""
    try:
        req = urllib.request.Request(CFG["DISCORD_STATUS_URL"], headers={"User-Agent": "discord-docs-agent"})
        with urllib.request.urlopen(req, timeout=15, context=ssl.create_default_context()) as r:
            data = json.loads(r.read())
    except (OSError, ValueError) as e:
        return f"Error: could not reach discordstatus.com ({e})"
    lines = [f"Overall: {data['status']['description']} (updated {data['page']['updated_at']})"]
    broken = [c for c in data.get("components", []) if c.get("status") != "operational"]
    lines += [f"- {c['name']}: {c['status']}" for c in broken] or ["All components are operational."]
    lines += [f"Open incident: {i['name']} ({i['status']})" for i in data.get("incidents", [])]
    return "\n".join(lines)


tools = [search_discord_docs, get_time, check_discord_status]
llm = ChatOllama(model=CFG["MODEL"], temperature=0, reasoning=False, num_ctx=CFG["NUM_CTX"]).bind_tools(tools)


def agent(state: MessagesState):
    return {"messages": [llm.invoke([SystemMessage(CFG["SYSTEM"])] + state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("agent", agent)
builder.add_node("tools", ToolNode(tools, handle_tool_errors=True))
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")
graph = builder.compile(checkpointer=InMemorySaver())


def ask(question: str, thread_id: str):
    """Send one message; return (tool calls of this turn with their outputs, final answer)."""
    config = {"configurable": {"thread_id": thread_id}}
    before = len(graph.get_state(config).values.get("messages", []))
    new = graph.invoke({"messages": [HumanMessage(question)]}, config)["messages"][before:]
    outputs = {m.tool_call_id: m.content for m in new if isinstance(m, ToolMessage)}
    calls = [{"tool": c["name"], "args": c["args"], "output": outputs.get(c["id"], "")}
             for m in new if isinstance(m, AIMessage) for c in m.tool_calls]
    return calls, new[-1].content
