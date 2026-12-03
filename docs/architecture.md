# Architecture

## Request lifecycle

1. `main.py` or `app.py` creates a `PostRequest`. Pydantic strips surrounding whitespace and rejects blank fields.
2. `build_workflow()` creates OpenAI models with task-specific temperatures and injects them into the router, two writers and validator.
3. `LinkedInWorkflow.run()` starts a LangGraph `StateGraph` with the topic, language and a retry count of zero.
4. The router calls the model with the `TopicClassification` schema. It writes `category`, `classification_reason` and `selected_agent` to state.
5. A conditional edge reads `category` and sends the state to the corresponding writer node. The chosen LangChain agent receives its own system prompt plus topic, language and any review feedback.
6. The validator counts paragraphs. Valid counts proceed to a second structured model call, which returns `PostReview`. The graph saves the pass flag and feedback.
7. The graph ends after approval or when the retry budget is exhausted. While retries remain it returns to the same writer, increments the retry count for the new draft, and validates again.

## State fields

| Field | Role |
| --- | --- |
| `topic`, `language` | Validated user input carried through every node. |
| `category`, `classification_reason`, `selected_agent` | Router result and writer selection. |
| `generated_post` | Latest candidate draft. Interfaces publish it only after approval. |
| `validation_passed`, `validation_feedback` | Latest draft decision and instructions for any regeneration. |
| `retry_count` | Regenerations after the first draft, up to two. |
| `error` | Safe failure message for the user, set when a run cannot complete successfully. |

LangGraph merges node updates into a shared `TypedDict`. Each run starts with fresh state. Streamlit preserves the last run in the browser session for display. The CLI prints it and exits.

## How the frameworks fit

LangChain provides `ChatOpenAI`, `ChatPromptTemplate` and `create_agent`. The specialized writers can complete a draft directly using the model. LangGraph controls which writer runs and when to return to it. The graph counts generation attempts explicitly. OpenAI transport retries are disabled so a connection or provider failure surfaces immediately.

The graph streams complete state snapshots internally. This lets the interfaces display routing information completed before a later model call fails.

## Model boundary

Pydantic enforces the input and model response shapes. Python owns the paragraph count and branch rules. The model owns semantic classification, writing, and editorial judgment. Mocked tests exercise graph behavior without network traffic. Live evaluation checks the quality of actual model responses. [LangChain agents](https://docs.langchain.com/oss/python/langchain/agents) · [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
