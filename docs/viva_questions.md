# Viva questions and answers

1. **What is LangChain?**  
   A Python framework for building model-powered applications. This project uses its prompt templates, OpenAI integration and agent API.

2. **What is LangGraph?**  
   A library that runs workflows and agents using nodes, edges and shared state.

3. **What is an AI agent?**  
   A model-driven component with task instructions and, when needed, tools it can call. A writer in this project can finish its task directly from the prompt.

4. **What is the Router Agent?**  
   A model-backed classifier that reads the topic and returns a category with an explanation.

5. **What is conditional routing?**  
   Choosing the next workflow step based on data available during execution.

6. **What is conditional handover?**  
   Passing responsibility and context to a selected component. The Router Agent classifies and the graph hands the original topic and language to one writer.

7. **What is a StateGraph?**  
   A LangGraph builder that defines nodes, edges and the schema for shared state.

8. **What are conditional edges?**  
   Edges that call a Python function to decide which node is scheduled next.

9. **What is a prompt template?**  
   A reusable message structure with placeholders that receive request values.

10. **What is structured output?**  
    A model response requested in a predefined format. The router returns a Pydantic object with a category and reason.

11. **Why is Pydantic used?**  
    It enforces constraints on user inputs and turns model responses into typed Python objects.

12. **What is an LLM?**  
    A large language model that can process and generate language from instructions and context.

13. **Why use two writers?**  
    Each writer can focus on its own editorial task, such as explaining technology accessibly or giving practical workplace advice.

14. **What is temperature?**  
    An API sampling setting that controls variation. The router uses a low temperature and the writer uses a higher one to vary phrasing.

15. **What is dependency injection?**  
    Passing collaborators into a class. The graph constructor receives its router, writers and validator, so tests can substitute mocks.

16. **How does the project use OOP?**  
    Constructors initialize instances, components encapsulate model calls, and the workflow composes them. Two subclasses share one base writing interface and supply different system prompts.

17. **What is output validation?**  
    Checking a candidate post against the required structure and editorial criteria before it is shown as approved.

18. **How do retries work?**  
    The graph can return validation feedback to the same writer up to twice. The counter stops the cycle after the configured number of regenerations.

19. **Why is conversation memory unnecessary?**  
    Each request has the topic and language it needs. Retry feedback stays in that request's graph state and Streamlit retains the latest result for display.

20. **How does multilingual generation work?**  
    The chosen language is passed to the writer as a prompt input. The review model checks the resulting post against that language.

21. **How is branch exclusivity enforced?**  
    The category is a single literal value. A conditional edge maps that value to one node, and the retry edge uses the same mapping.

22. **How does the app handle API failures?**  
    It catches provider exceptions, converts them to short error messages and preserves routing information already produced.

23. **How are paragraphs counted?**  
    The validator normalizes line endings and splits the trimmed text on blank lines. A line wrap within a paragraph stays in the same block.

24. **What is the difference between local and model-based validation?**  
    The paragraph rule is deterministic. Language, relevance, tone and the closing CTA require editorial judgment, which this project asks an LLM to provide.

25. **What happens to a mixed topic?**  
    The model checks what the post is primarily about. Infrastructure design for a rollout belongs in Tech, while team morale during that rollout belongs in General.
