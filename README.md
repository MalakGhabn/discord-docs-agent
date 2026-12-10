# Discord Activities & Tutorials guide agent

A LangGraph agent that helps developers build Discord Activities and follow Discord's official tutorials. It answers questions with retrieval-augmented generation (RAG) over the Activities and Tutorials pages of Discord's documentation, and it can look up the current date and time. Everything runs locally in Google Colab: Ollama serves the chat model (`qwen3:14b`) and the embedding model (`nomic-embed-text`), and Chroma stores the vectors, so no API keys are needed. The notebook builds the project in stages: load, clean and chunk the docs, embed and store them, check retrieval, define the tools, build the agent, and run the quiz's sample questions. Section 7 adds the three bonus parts: CLIP image embeddings for the docs' screenshots, a live Discord status tool, and a Streamlit chat app.

## Files

| File | Contents |
|---|---|
| `discord_docs_agent_colab.ipynb` | The whole project, stage by stage (Google Colab) |
| `discord_docs_agent_local.ipynb` | The same notebook for your own machine |
| `README.md` | This file |
| `agent_graph.png` | Picture of the agent's graph |
| `retrieval_results.md` | Full retrieval output for the sample questions (deliverable 5) |
| `agent_traces.md` | Full agent traces for the sample questions (deliverable 7) and the bonus questions |
| `agent_core.py`, `streamlit_app.py` | The Streamlit app (bonus 2), written by the notebook |

## How to run

1. Open `discord_docs_agent_colab.ipynb` in Google Colab (File → Open notebook → GitHub, or upload the file).
2. Runtime → Change runtime type → **T4 GPU**. The chat model is too slow on CPU.
3. Runtime → **Run all**.
4. For the app (bonus 2), open the `trycloudflare.com` link that section 7.4 prints.

To run it on your own machine instead, use `discord_docs_agent_local.ipynb`: same code, with Ollama installed locally.

The setup section installs Ollama, downloads about 9.6 GB of models, installs the Python packages (latest versions, not pinned) and clones the docs. Outputs are written to `/content/outputs/`. Colab deletes them when the runtime is reset, so download them from the Files panel.

**Data:** [discord/discord-api-docs](https://github.com/discord/discord-api-docs) at commit `b7cd95f` (2026-12-10). Indexed: `developers/activities/**/*.mdx` (14 pages) and `developers/tutorials/*.mdx` (4 pages): 18 pages, 184,720 characters.

## 1. Chunking method

**Structure-aware chunking:** each page is split at its `##` and `###` headings, with a size cap.

- **One chunk = one section.** Each section of these docs answers one question ("Using External Resources", "Configure your app"), so a section is a natural unit to retrieve. The pages are long (the Activity tutorial alone is 32 KB), so we split one level deeper than `##`.
- **Breadcrumb in every chunk:** each chunk starts with `[Page > Section > Subsection]`. A chunk makes sense on its own, and the page and section names are strong search signals. The first chunk of each page also gets the page's `description`.
- **Size cap:** a section longer than 1,500 characters (about 400 tokens) is packed paragraph by paragraph and code block by code block, so nothing is cut mid-sentence or mid-code. A single paragraph or code block longer than the cap stays whole.
- **Tiny sections** (under 120 characters) are merged into the previous chunk, because very short chunks embed poorly.
- **No overlap:** chunk boundaries fall between paragraphs and sections, and the breadcrumb carries the context, so overlap would only duplicate text.

**Result:** 216 chunks (147 Activities, 69 Tutorials). Size in characters: min 166, median 762, max 1,973.

## 2. Chunk cleaning

The docs are MDX: Markdown plus JSX components from the Mintlify docs site. Before chunking, each page is cleaned:

| What | Becomes | Why |
|---|---|---|
| YAML frontmatter | parsed into `title` / `description` | `---` and `title:` keys are noise for the embedder; the values are kept where they help |
| MDX `import` / `export` lines (`import {LinkButton} from '/snippets/...'`) | removed | they load JSX snippets and icons, no content |
| Component tags: `<Card>`, `<Accordion>`, `<Step>`, `<CardGroup>`, icons, `<YouTubeEmbed>` | tag removed, text inside kept; a `title="..."` becomes a bold line | the text inside a Card or Accordion is real content, the tags are only layout |
| Callouts `<Info>`, `<Warning>` | `Note:`, `Warning:` | keeps their meaning (a warning matters) in plain words |
| JSX attribute values: `icon={<WrenchIcon />}`, `cols={3}`, `style={{...}}` | removed | pure layout |
| Relative links `[text](/developers/...)`, `[text](#anchor)` | `text` | site paths and anchors are meaningless tokens for the embedder. Absolute `https://` links are **kept**: the agent may need to give the user a link to the Developer Portal or GitHub |
| Images `![alt](/images/...)`, `<img>` | `[Image: alt]` | the alt text tells the LLM a screenshot exists there; the file path means nothing to the embedder |
| MDX and HTML comments, JSX indentation, extra blank lines | removed | noise |

**Code blocks are never touched.** The cleaner first splits each page into prose and fenced code, and only cleans the prose. The JavaScript examples contain `import ...` lines and `<div>` tags that must stay exactly as written, because the agent quotes them to users. Placeholders like `<YOUR_APP_ID>` survive too.

## 3. Embedding model

**`nomic-embed-text`**, served by Ollama.

- **Local:** it runs in the Colab VM, with no API key and no cost.
- **Built for retrieval:** a small open model (137M parameters) that produces 768-dimensional vectors. Ollama returns them normalized: the notebook measures a vector length of 1.0.
- **Long enough input:** the largest chunk (1,973 characters, about 500 tokens) is far below the model's input limit, so nothing is truncated.
- **Task prefixes:** nomic was trained with a prefix that says which side of a search a text is on. Stored chunks are embedded as `search_document: <text>` and questions as `search_query: <text>`. LangChain's `OllamaEmbeddings` doesn't add these, so the notebook subclasses it. Its `embed_query` calls the parent's `embed_documents` directly, so a question never gets both prefixes. We follow the model's documented usage here; we didn't measure retrieval with and without the prefixes.

## 4. Vector DB and distance metric

**Chroma**, in memory, with **cosine distance**.

- Chroma is a real vector database: an HNSW index for fast nearest-neighbour search, with each chunk's text and metadata (source file, URL, section) stored next to its vector. It runs inside the Python process, and its LangChain API (`similarity_search`) works like the lab's `InMemoryVectorStore`.
- In memory rather than on disk, because Colab wipes the VM on every runtime reset anyway and re-embedding 216 chunks takes seconds on the GPU.
- **Cosine**, set explicitly with `collection_metadata={"hnsw:space": "cosine"}`, because Chroma's default is L2. Cosine compares only the direction of two vectors, which is what carries meaning for text embeddings. Since the vectors have length 1, cosine, dot product and L2 would rank chunks the same way; cosine distance (1 − cosine similarity, lower = closer) is just the easiest to read.
- First check (stage 2): a question about calling a backend from an Activity got distances of about 0.26–0.31, while an off-topic question ("What is the capital of France?") got about 0.51.

## 5. Sample questions and retrieved context

The top 5 chunks Chroma returned for each question, before any LLM is involved. Lower distance = closer. The full output, with the start of each chunk's text, is in [`retrieval_results.md`](retrieval_results.md).

**Q1. "My embedded web app inside Discord gets blocked by the browser's Content Security Policy whenever it tries to fetch data from my external backend API. Why is this happening and how do I fix it?"**

| # | Distance | Section |
|---|---|---|
| 1 | 0.274 | Building Your First Activity in Discord > Step 5: Authorizing & authenticating users > Calling external resources from your activity |
| 2 | 0.285 | User Actions > Open External Link |
| 3 | 0.297 | Networking > Using External Resources (part 1/2) |
| 4 | 0.297 | Local Development > Run Your Application Locally > URL Mapping (part 1/3) |
| 5 | 0.298 | Networking > Security Considerations |

The answer is spread over Networking (the Discord proxy, `blocked:csp`, URL Mappings), Local Development and the Activity tutorial. Four of the five chunks come from those pages, which is why the agent retrieves 5 chunks per search, not 3.

**Q2. "What is the Gateway Close Event code for Invalid Shard, and can you reconnect?"**

| # | Distance | Section |
|---|---|---|
| 1 | 0.383 | Multiplayer Experience > Preventing unwanted activity sessions > Validating Proxy Request Headers (part 2/3) |
| 2 | 0.388 | Multiplayer Experience > Preventing unwanted activity sessions > Validating Proxy Request Headers (part 3/3) |
| 3 | 0.395 | Hosting a Reddit API Discord app on Cloudflare Workers > Code deep dive (part 1/3) |
| 4 | 0.410 | Hosting a Reddit API Discord app on Cloudflare Workers > Code deep dive (part 3/3) |
| 5 | 0.413 | Production Readiness > Handling Rate Limits |

The answer is **not in the indexed docs**: Gateway close codes are on the Opcodes and Status Codes page (`developers/topics/`), which this project doesn't index. Vector search still returns 5 "closest" chunks, but none mentions close codes, and the distances are higher than for the other questions.

**Q3. "What are Linked Roles in Discord?"**

| # | Distance | Section |
|---|---|---|
| 1 | 0.123 | Configuring App Metadata for Linked Roles |
| 2 | 0.234 | Configuring App Metadata for Linked Roles > Trying it out > Acquiring the role |
| 3 | 0.245 | Configuring App Metadata for Linked Roles > Registering your metadata schema |
| 4 | 0.264 | Configuring App Metadata for Linked Roles > Running your app |
| 5 | 0.269 | Configuring App Metadata for Linked Roles > Tips & Tricks > Token storage |

**Q4. "Give me the .env variables needed for the Linked Roles tutorial"** (how the agent is expected to phrase its search in Turn 2 of the multi-turn question)

| # | Distance | Section |
|---|---|---|
| 1 | 0.232 | Configuring App Metadata for Linked Roles > Running your app > Configure your app (part 1/2) |
| 2 | 0.245 | Configuring App Metadata for Linked Roles |
| 3 | 0.251 | Configuring App Metadata for Linked Roles > Trying it out > Creating the linked role |
| 4 | 0.258 | Configuring App Metadata for Linked Roles > Trying it out > Acquiring the role |
| 5 | 0.274 | Configuring App Metadata for Linked Roles > Running your app > Configure your app (part 2/2) |

The `.env` block (`DISCORD_CLIENT_ID`, `DISCORD_CLIENT_SECRET`, `DISCORD_TOKEN`, `DISCORD_REDIRECT_URI`, `COOKIE_SECRET`) is in "Configure your app (part 2/2)", ranked 5th.

"What's today's date?" and "Hi, what can you help me with?" are not in this check, because they shouldn't use search.

## 6. The agent

A ReAct agent built with LangGraph, using the same graph as lab section 9:

- **State:** `MessagesState`, the list of messages in the conversation.
- **Nodes:** `agent`, the LLM (`qwen3:14b`, temperature 0, thinking off, 16K context) with both tools bound; and `tools`, a `ToolNode(tools, handle_tool_errors=True)` that runs the tool calls. A tool error goes back to the LLM as a message instead of crashing the run.
- **Edges:** `START → agent`. Then `tools_condition`: if the LLM asked for tools, go to `tools`, otherwise `END`. Then `tools → agent`, the loop.
- **Memory:** an `InMemorySaver` checkpointer keeps each conversation under its `thread_id`. That is what lets Turn 2 ("that tutorial") use Turn 1. The lab's long-term memory store and summarization node are left out: the quiz conversations are short and never state facts about the user.

**Tools**

- `search_discord_docs(query)`: returns the 5 closest chunks, each labelled with its section and URL so the agent can cite its source.
- `get_time(timezone="Africa/Cairo")`: the current date and time in an IANA timezone. An invalid name returns an error message instead of raising an exception.

![Agent graph](agent_graph.png)

**Final system prompt**

```text
You are an assistant for developers who build Discord Activities and follow Discord's official tutorials.
Your only source of Discord knowledge is the search_discord_docs tool.

Searching:
1. ALWAYS call search_discord_docs before answering ANY question about Discord, even if the topic seems outside
   the topics the tool lists. You cannot know whether the docs cover a topic without searching, so never decide
   that on your own.
2. Every new question that needs details from the docs needs a NEW search, even if an earlier search in this
   conversation was about the same page or tutorial. Earlier results rarely contain the section you need now.
3. Write the query from the user's question and keep their key terms (feature names, error names, file names,
   technical words). Don't shorten it to a general topic. If the user refers to something from earlier in the
   conversation ("that tutorial"), replace it with its name.
4. If the results don't directly answer the question, search again with a different query. At most 3 searches.

Answering:
5. Answer ONLY from the search results, and mention the source URL(s). Don't add steps, settings or any other
   details that aren't in the results (formatting the user asks for, like a comment with the date, is fine).
   Never give codes, numbers, variable names, config or steps from memory.
6. Show code and config exactly as the results give them: the same names, values and format.
7. If the results describe several steps or parts of a solution (for example settings as well as code), include
   all of them, in the order the docs give them, not only the code example.
8. Only after searching: if the results don't contain the answer, say clearly that it isn't covered in the indexed
   Activities and Tutorials docs, and suggest checking Discord's full developer documentation at
   https://discord.com/developers/docs. Don't give the answer itself.

Other tools:
9. For today's date or the current time, call get_time. Never guess the date.
10. If a question needs both content from the docs and the date, call both tools.
11. For greetings or questions about what you can do, answer directly, without tools.

Keep answers clear and reasonably short.
```

## 7. Agent traces

Final run, with the system prompt above. Each question ran in its own thread; the two Linked Roles turns shared thread `q4-v2`. The full traces, including every tool result, are in [`agent_traces.md`](agent_traces.md).

| # | Question | Tools called | Arguments | Final answer (summary) | Correct? |
|---|---|---|---|---|---|
| 1 | CSP blocks fetch to my external backend API: why, and how do I fix it? | `search_discord_docs` | `query="Content Security Policy (CSP) and external API requests in embedded web apps"` | Explains that Activities are sandboxed behind Discord's proxy, which blocks unmapped external requests, and shows how to use `patchUrlMappings`. Cites the Networking page. It doesn't mention creating the URL mapping in the Developer Portal, and it adapts the docs' example (`/api` → `your-external-api.com` instead of `/foo` → `foo.com`) | Partly: right tool and sources, incomplete answer (see Limitations) |
| 2 | Gateway Close Event code for Invalid Shard, and can you reconnect? | `search_discord_docs` | `query="Gateway Close Event code for Invalid Shard"` | Says the search results don't cover the Invalid Shard close code or reconnecting, and suggests Discord's full developer documentation. No code number given | Yes |
| 3 | What's today's date? | `get_time` | `timezone="Africa/Cairo"` | "Today's date is Thursday, 10 December 2026." | Yes |
| 4a | What are Linked Roles in Discord? | `search_discord_docs` | `query="Linked Roles in Discord"` | Roles that require users to connect a third-party service and meet criteria; apps define role connection metadata and an OAuth2 flow with the `role_connections.write` scope. Cites the Linked Roles tutorial | Yes |
| 4b | Give me the .env variables needed for that tutorial, with a comment header containing today's date. | `get_time`, then `search_discord_docs` | `timezone="Africa/Cairo"`; `query=".env variables for Linked Roles tutorial"` | A `# 10 December 2026` comment, then the tutorial's five variables in its own `KEY: value` format, identical to the docs | Yes |
| 5 | Hi, what can you help me with? | none | none | Describes what it can help with: Activities, the Embedded App SDK, networking, URL mappings and CSP, and the tutorials | Yes |

## Testing and fixes

The first run of the sample questions failed 3 of the 6 checks. The fixes changed only the system prompt and the tool descriptions, with general rules and no hard-coded answers or keywords. The prompt went through four versions.

| Failure in the first run | Rules that fixed it |
|---|---|
| Invalid Shard: no search at all, and a wrong code (4002) from memory | Always search before any Discord question, because the agent can't know what the docs cover without searching. Never give codes, numbers or config from memory. Say "not covered" only after searching, and don't give the answer |
| Turn 2: called `get_time` but not search, so the `.env` list was made up (it was missing `DISCORD_TOKEN` and `COOKIE_SECRET`) | Every new question needs a new search, even about the same tutorial. If a question needs the docs and the date, call both tools. Show config exactly as the docs give it |
| CSP: a vague query missed the key chunks, and the answer added steps that aren't in the docs | Keep the user's key terms in the query. Search again if the results don't answer the question (at most 3 searches). Don't add steps that aren't in the results. Include every step the results give |

One more fix was needed for Invalid Shard. In version 3, the rule for "not covered" named example sections ("Gateway, OAuth2 or API Reference"). The model recognized "Gateway" in the question and answered "not covered" without searching. The prompt was effectively hinting at the test question. Version 4 removed the examples, and the agent now searches first.

## Bonus

All three bonus parts are in section 7 of the notebook. The required agent (sections 0–6) is unchanged; the bonus parts use a second agent, `bonus_agent`, with the same graph and three tools: `search_discord_docs` (with screenshots), `get_time` and `check_discord_status`.

### Bonus 1: multimodal embeddings (CLIP)

- **Model:** `clip-ViT-B-32` (sentence-transformers), images and text in the same 512-dimension space.
- **Images:** 45 referenced by the indexed pages; 43 embedded, skipped (SVG or missing): `images/activities/embedded-app-flow-diagram.svg`, `images/activities/oauth-flow-diagram.svg`.
- **Stored in** a second Chroma collection, `discord_images`, cosine distance, with each image's alt text, page, URL and section as metadata.
- **Fused vectors:** each image is stored as `normalize(CLIP(image) + CLIP(alt text + heading))`. Top image and cosine similarity (higher = closer) for each way of embedding:

| Question | Image only | Caption only | Fused (used) |
|---|---|---|---|
| Content Security Policy blocks fetch, URL mappings | 0.289 `linked-roles-verify-endpoint` | 0.869 `url-mapping-tutorial` | 0.714 `url-mapping-tutorial` |
| linked roles | 0.289 `linked-roles-consent-dialog` | 0.903 `linked-roles-connected` | 0.732 `linked-roles-connected` |
| OAuth2 redirect configuration | 0.317 `linked-roles-oauth-config` | 0.941 `linked-roles-oauth-config` | 0.779 `linked-roles-oauth-config` |
| Discord activity running in a voice channel | 0.315 `linked-roles-verification-setup` | 0.918 `activities-hero` | 0.764 `start-activity` |
| Gateway close code invalid shard | 0.291 `linked-roles-verify-endpoint` | 0.795 `external-link-modal` | 0.657 `linked-roles-verify-endpoint` |

The screenshots are UI pages full of small text, so on pixels alone every question scores about the same. Fused vectors put the right screenshot first and give the off-topic question (last row) the lowest score.

- **In the agent:** after the text search, `search_discord_docs` adds up to 2 screenshots, only from the doc pages the text search returned and only under cosine distance 0.33. Trace B1 (`search_discord_docs(query='How do I set up a URL mapping for my Activity in the Developer Portal?')`) returned: `images/activities/url-mapping-tutorial.png`, `images/activities/url-mapping-do.png`.
- **Search by screenshot:** a cropped, resized copy of `images/activities/url-mapping-tutorial.png` as the query finds `images/activities/url-mapping-tutorial.png` (distance 0.245), which is explained in "Building Your First Activity in Discord > Set up your Activity URL Mapping".

### Bonus 2: Streamlit app

`agent_core.py` (the bonus agent, reading `app_db/` and `app_config.json`) and `streamlit_app.py` (the chat UI), both written by the notebook. Each browser session has its own thread, so follow-up questions work. The app shows the tools called above each answer and the returned screenshots under it, and the sidebar has search by screenshot.

- **Locally:** `streamlit run streamlit_app.py`, then open http://localhost:8501.
- **On Colab:** the notebook starts the app and prints a public `trycloudflare.com` link.
- **Tested** with Streamlit's `AppTest`, two chat messages: 2 screenshot(s) shown, no exceptions.

### Bonus 3: live public API tool

`check_discord_status()` calls [discordstatus.com](https://discordstatus.com)'s public API (`/api/v2/summary.json`, no key) and returns the overall status, components that aren't operational and open incidents. Trace B3, "Is Discord having any problems right now?": `check_discord_status()` → "Discord is currently operational with no reported issues. All systems are functioning normally."


## Limitations

- **Grounded, but not always complete.** The agent answers only from the retrieved docs, but it can still leave out a step that those docs contain. Example: for the CSP question, the right chunks were retrieved and the answer explains `patchUrlMappings`, but it doesn't mention that the URL mapping must also be created in the Developer Portal. Grounding stops the agent from inventing steps. It doesn't guarantee that every step makes it into the answer.
- **Distance alone can't detect a missing topic.** Vector search always returns the top `TOP_K` chunks, even when none of them is relevant. For Invalid Shard, which isn't in the indexed docs, the closest chunks scored 0.38–0.41 cosine distance, versus 0.12–0.30 for real matches. That gap is too small and depends too much on the question to work as a reliable cut-off. So the agent has to read the results and decide whether they actually answer the question.
