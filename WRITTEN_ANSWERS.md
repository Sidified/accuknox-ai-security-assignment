# Written answers

## 1. Self-rating

| Area          | Rating | What I have built                                                                                       |
| ------------- | ------ | ------------------------------------------------------------------------------------------------------- |
| LLM           | A      | RailSaathi, a deployed assistant for Indian Railways rules, with RAG, an agent and evaluation           |
| AI            | A      | The full app around it: API, tools, rate limits and cloud deployment                                    |
| ML            | A      | A loan default model on 307K applications (LightGBM, 0.776 test ROC-AUC)                                |
| Deep Learning | B      | A small GPT in PyTorch, with experiments on what each part contributes. I am still building depth here. |

## 2. Key components of an LLM chatbot

An LLM only predicts text. It does not know our private data, it does not remember past chats, and it can be tricked. Most of a chatbot's architecture exists to fix these three problems.

```mermaid
flowchart LR
    U[User] --> API[API: login, rate limits]
    API --> IN[Input checks]
    IN --> O[Orchestrator]
    O <--> M[(Chat memory)]
    O <--> R[(Retriever + vector DB)]
    O <--> T[Tools]
    O <--> L[LLM]
    O --> OUT[Output checks]
    OUT --> U
    O -.-> LOG[Logs and evals]
```

| Component               | Why it is needed                                                            |
| ----------------------- | --------------------------------------------------------------------------- |
| API layer               | Handles login, input size limits and rate limits, which also control cost   |
| Input checks            | Look for prompt injection, personal data and off-topic requests             |
| Orchestrator            | Decides the next step: search, call a tool, ask the user or answer          |
| Chat memory             | The LLM forgets everything between calls, so recent messages are sent again |
| Retriever and vector DB | Find the right documents, so answers come from real sources (RAG)           |
| Tools                   | Do exact work such as calculations or database lookups                      |
| LLM                     | Understands the question and writes the answer                              |
| Output checks           | Catch unsupported claims, leaked data and unsafe content                    |
| Logs and evals          | Show whether quality is improving or getting worse after a change           |

### How I would build it

1. Collect real user questions and write a small test set first.
2. Build the simplest version: retrieval, one LLM call and source links.
3. Measure retrieval and answer quality separately, so I know which part is failing.
4. Add tools only where the LLM is unreliable. In RailSaathi, the LLM sometimes picked the wrong refund rule, so I moved refund calculations into normal Python code.
5. Add security checks, monitoring and limits before opening it to users.

### Security

I would treat everything the LLM reads as untrusted, including retrieved documents, because a document can also hide instructions (indirect prompt injection). No single filter catches every attack, so I would use layers:

- Give each tool the least access it needs, and ask the user before risky actions.
- Check permissions in code, never in the prompt.
- Keep secrets out of the prompt.
- Check both input and output, and look at the whole conversation, since an attack can be spread over many messages.
- Attack the bot regularly with known jailbreaks and run those tests again after every change.

RailSaathi has some of these layers: it refuses off-topic questions, limits requests and checks every rupee amount against a source. It does not have a dedicated prompt injection detector yet. That is what I would add next.

## 3. Vector databases

### What they are

A normal database is good at exact matches, such as `email = 'a@example.com'`. It cannot easily find text that has the same meaning but uses different words.

An embedding model solves this by turning text into a list of numbers (a vector), so that similar meanings get vectors that are close together. A vector database stores these vectors and quickly finds the closest ones to a new vector.

Comparing against every stored vector becomes slow with millions of records. So most vector databases use an approximate index such as HNSW, a graph that jumps quickly towards the closest vectors. It is much faster, but it can sometimes miss a true match.

### My example problem

A company runs several LLM chatbots for different customers. I want to catch new prompts that mean the same as attacks we have already seen, even when the wording changes.

1. Store the embedding of each known attack, with its attack type, language and customer.
2. Turn each new prompt into an embedding and find the closest stored attacks.
3. If the similarity is above a tested limit, block the prompt or send it for review.

This needs fast search, strict filtering by customer, and control over where the data is stored, because prompts can contain private information.

### My choice: Qdrant

| Option     | Good for                          | Why I did or did not choose it                                                                                     |
| ---------- | --------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| **Qdrant** | Search with filters, self-hosting | **Chosen.** It is open source, can run on our own servers, and applies filters during the vector search            |
| pgvector   | Teams already using PostgreSQL    | A close second. With its approximate indexes, filters run after the index scan, so strict filters need more tuning |
| Chroma     | Prototypes and small projects     | I used it in RailSaathi, where 69 chunks was a perfect fit. This problem is much bigger                            |
| Pinecone   | Teams that want no server work    | Closed source and managed by the vendor, and I want full control of sensitive prompts                              |

If the company already used PostgreSQL and had a small number of attacks, I would start with pgvector, because one less system to run is a real benefit.

### Limits

- Similarity is not proof. A security student asking about jailbreaks can look like an attacker, so I would tune the limit on real safe and unsafe prompts, and track wrong blocks as well as missed attacks.
- It only finds attacks similar to known ones. It should be one layer, next to rules, a classifier and strict tool permissions.
- The database is also a target. If an attacker can add records, they can poison it, so write access must be limited.

References: [Qdrant filtering](https://qdrant.tech/documentation/search-design/vector-search-filtering/), [pgvector 0.8.0 release](https://www.postgresql.org/about/news/pgvector-080-released-2952)

## 4. My most complex code

- **Python:** [RailSaathi agent, `graph.py`](https://github.com/Sidified/railsaathi/blob/main/src/agent/graph.py). A LangGraph agent that understands the question, picks the right path, runs exact tools, writes an answer and checks it before replying.
- **Database:** [RailSaathi search, `search.py`](https://github.com/Sidified/railsaathi/blob/main/src/retrieval/search.py) and [`index.py`](https://github.com/Sidified/railsaathi/blob/main/src/ingestion/index.py). This uses a vector database (Chroma), not SQL. It combines meaning-based and keyword search, and puts current rules ahead of outdated ones. My SQL work is in this repo, in problems 1 and 3.

## 5. A project I am proud of

**RailSaathi**, an unofficial assistant that answers Indian Railways refund, TDR and Tatkal questions in English and Hinglish, with sources.

[Live demo](https://railsaathi-413499689645.asia-south1.run.app) | [Code](https://github.com/Sidified/railsaathi)

Why it was hard:

1. Railway rules keep changing, and old and new documents contradict each other, so the search had to know which rule is current.
2. A wrong refund amount can cost someone real money, so I moved the calculations out of the LLM and check every rupee amount against a source.
3. It picked the right path for 97% of the questions I had drafted but only 55% of real ones from Reddit and Quora. Fixing that took it to about 93%, and taught me to test with real users' words.