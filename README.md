# AI-Powered LinkedIn Post Generator

Generate a professional LinkedIn draft from a topic and a preferred language. The app explains its choice of writer, reviews the draft, and presents approved text for copying or downloading.

## Assignment objectives

- Use an LLM to classify topics by meaning.
- Build two specialized LangChain agents with reusable prompts.
- Route and hand over requests conditionally with LangGraph.
- Parse model responses with Pydantic and validate multilingual drafts.
- Share a single workflow between a command line and a Streamlit interface.

## Features and technology stack

The Streamlit app supports English, Bengali, Spanish, French, German, Hindi, Arabic, and custom language names. It shows the classification reason, selected route, validation result, elapsed time, and draft metrics. It also includes two sample inputs, regeneration, copy, and UTF-8 text download.

The project uses Python 3.11+, LangChain, LangGraph, OpenAI, Pydantic, python-dotenv, Streamlit, Pytest, and Git.

## Agents and architecture

| Component | Responsibility |
| --- | --- |
| Router Agent | Classifies the topic as Tech or General and explains the decision. |
| Tech Writer Agent | Explains technology accessibly and highlights practical uses or implications. |
| General Writer Agent | Shares practical, relatable insights for non-technology topics. |
| Output Validator | Counts paragraphs locally and reviews the draft against the requested language and editorial criteria. |

LangChain provides the model integration, prompt templates, and `create_agent` for the writers. The Router Agent is a structured classification component. LangGraph's `StateGraph` controls execution order and stores request and result fields in a typed state.

```mermaid
flowchart TD
    A["Streamlit or CLI"] --> I["Validate topic and language"]
    I --> R["Router Agent"]
    R -->|Tech| T["Tech Writer Agent"]
    R -->|General| G["General Writer Agent"]
    T --> V["Output Validator"]
    G --> V
    V -->|Pass| P["Final post"]
    V -->|Fail, retries remain, Tech| T
    V -->|Fail, retries remain, General| G
    V -->|Fail, limit reached| E["Show validation failure"]
```

## Project structure

```text
linkedin-post-generator/
├── app.py                     Streamlit interface
├── main.py                    Interactive and argument-based CLI
├── agents/                    Router, base writer, Tech and General writers
├── prompts/                   Classification, writer and review prompts
├── workflows/                 LangGraph StateGraph and typed state
├── schemas/                   Pydantic request and response models
├── services/                  OpenAI model setup and output validator
├── config/                    Environment loading and validation
├── tests/                     Offline Pytest suite
├── examples/demo_examples.md  Demonstration topics and illustrative posts
├── docs/                      Architecture, script, checklist and viva
├── .env.example               Configuration template
├── .gitignore                 Local secrets and generated files
└── requirements.txt           Python dependencies
```

## Installation on Windows PowerShell

Run these commands from the project folder.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python` in the install and run commands.

Open `.env` locally and set `OPENAI_API_KEY` to your OpenAI API key. Your API project needs access to the configured model and API billing is separate from a ChatGPT subscription. [OpenAI API keys](https://platform.openai.com/api-keys) · [OpenAI billing help](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform)

| Setting | Default | Purpose |
| --- | --- | --- |
| `OPENAI_MODEL` | `gpt-4.1-mini` | Model used by the router, writers and reviewer. |
| `ROUTER_TEMPERATURE` | `0` | Sampling temperature for classification. |
| `WRITER_TEMPERATURE` | `0.7` | Sampling temperature for drafting. |
| `MAX_RETRIES` | `2` | Maximum regenerations after the initial draft. Accepts 0, 1 or 2. |

The assignment's default model supports structured outputs and function calling. OpenAI lists its snapshot for retirement on January 14, 2027. For an override, choose a model that accepts temperature and supports native JSON Schema structured output with Chat Completions. [GPT-4.1 mini model capabilities](https://developers.openai.com/api/docs/models/gpt-4.1-mini) · [OpenAI deprecation schedule](https://developers.openai.com/api/docs/deprecations)

### Optional FreeLLMAPI desktop gateway

With the FreeLLMAPI desktop app running, set `OPENAI_BASE_URL=http://127.0.0.1:31415/v1` and `OPENAI_MODEL=auto` in `.env`. Set `OPENAI_API_KEY` to the unified key shown by the desktop app. The gateway selects from its configured upstream providers. [FreeLLMAPI client configuration](https://github.com/tashfeenahmed/freellmapi/blob/main/docs/en/clients/01-agent-clients.md)

If the gateway needs longer to try its providers, set `OPENAI_TIMEOUT_SECONDS=90` in `.env`. The default is 45 seconds for each model request. `OPENAI_MODEL=auto:reliable` asks the gateway to favor providers with a higher recent success rate. If requests still time out or hit rate limits, check provider availability in the FreeLLMAPI dashboard. [FreeLLMAPI routing strategies](https://github.com/tashfeenahmed/freellmapi/blob/main/docs/en/api/01-rest-api.md#routing-strategies-auto)

## Run the CLI

```powershell
python main.py
python main.py --topic "AI in Healthcare" --language English
python main.py --topic "Remote Work Productivity" --language Bengali
```

The CLI prompts for any missing argument and prints the routing information, validation result and approved post.

## Run Streamlit

```powershell
python -m streamlit run app.py
```

Open the local URL from the terminal. Choose an example or fill in the topic and language, then select **Generate LinkedIn Post**. **Regenerate** starts a fresh run for the displayed request. Use the copy control above the post or **Download post as TXT** once validation passes.

## Conditional routing and handover

The router uses topic meaning. Mixed topics go to Tech when technology is the primary focus and to General when the primary focus is something else. One conditional edge selects one writer. The graph hands over the original topic and language and retains the classification reason for display. Validation can return to that same writer without classifying the topic again.

## Structured output and prompts

`TopicClassification` restricts the router's `category` to `Tech` or `General` and requires a non-blank reason. `PostReview` defines typed review flags and feedback. `ChatOpenAI.with_structured_output` requests these Pydantic schemas as native JSON Schema responses. `PostRequest` validates inputs before a workflow starts.

Reusable chat templates insert the topic, language and draft into classification, writing and review messages as appropriate. Each writer supplies its own system prompt through `create_agent`. On a retry the writer gets the reviewer’s feedback in a fresh invocation.

## Output validation

1. Count paragraphs separated by blank lines. Accept two to four, including the closing CTA.
2. Ask the review model to check language, relevance, professional tone, closing CTA, and publish readiness. Publish readiness covers short paragraphs, clean text, and apparent unsupported claims.
3. End on approval. On rejection, use feedback to regenerate through the same writer if the budget remains. After the initial draft and at most two regenerations, report any remaining failure.

## Demonstration examples

| Topic | Language | Expected category | Expected writer |
| --- | --- | --- | --- |
| AI in Healthcare | English | Tech | Tech Writer Agent |
| Remote Work Productivity | Bengali | General | General Writer Agent |

See the [illustrative posts and live commands](examples/demo_examples.md) and the [recording plan](docs/demo_video_script.md).

### Demo video

The 2-minute 29-second demo shows both live Streamlit runs, including the inputs, highlighted writer paths, validation results, and final English and Bengali posts. [Watch or download the MP4](docs/demo.mp4).

## Testing

```powershell
python -m pytest -v
```

The tests mock external calls and need no API key. They cover routing, branch exclusivity, language propagation, schema and paragraph validation, retry limits, and API errors. For a live check, configure OpenAI and run the two CLI examples or generate both in Streamlit.

## Object-oriented design

Constructors set instance variables and accept injected collaborators. For example, `LinkedInWorkflow` composes the router, two writers and validator, so tests can provide substitutes. `BaseWriterAgent` abstracts common invocation. Its subclasses inherit the same writing method and supply their own prompts polymorphically. Each component encapsulates its own model or workflow and has one primary responsibility.

## Error handling and security

Blank fields and missing or malformed configuration produce clear messages. An invalid classification ends the run before a writer executes. Connection, access and rate-limit errors are translated into short messages. Failed validation produces revision feedback and withholds the draft from the copy and download controls.

Keep keys in `.env` or the environment. `.env` is ignored by Git. Provider error details stay out of the interfaces. The topic, language and draft are sent to OpenAI as needed to process the request.

## Limitations and future improvements

Routing and editorial review depend on model judgment. The reviewer can identify apparent unsupported claims but does not independently verify them. Word counts use whitespace separation and can be approximate for some languages. Live generation depends on the network, API access and available quota. Future work could evaluate routing on a multilingual dataset and measure review agreement with human editors.

## Conclusion

The two interfaces demonstrate one shared workflow from validated input through semantic classification, conditional handover, specialized writing, and bounded output review.

[Architecture notes](docs/architecture.md) · [Assignment checklist](docs/assignment_checklist.md) · [Viva questions](docs/viva_questions.md)
