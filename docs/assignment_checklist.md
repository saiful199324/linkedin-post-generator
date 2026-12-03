# Assignment checklist

- [x] CLI and Streamlit accept a topic and language and reject blanks.
- [x] The router requests a structured Tech or General classification with a reason.
- [x] LangGraph conditionally hands over the original topic and language to one writer.
- [x] Both writer agents use LangChain's supported `create_agent` API and separate prompts.
- [x] The validator counts paragraphs locally and reviews writing criteria with structured model output.
- [x] A failed draft can return to its writer up to twice. The app reports a final failure.
- [x] Streamlit displays routing, highlighted path, metrics, regeneration, copy and TXT download.
- [x] The two example buttons prefill the English Tech and Bengali General inputs.
- [x] The CLI accepts flags or interactive input and writes UTF-8 text.
- [x] API keys are read from the environment or an ignored `.env` file.
- [x] Offline tests cover branch exclusivity, language, validation, retries and error handling.
- [x] Verified the Streamlit server starts and its local health endpoint responds.
- [x] README, architecture notes, example posts, video script and viva questions are included.
- [x] Ran and saved both live examples through the FreeLLMAPI desktop gateway.
- [x] Record both live runs and export the [2-minute 29-second demonstration video](demo.mp4).
