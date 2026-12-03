# Demonstration examples

The first two posts are hand-written illustrations. The live results below were captured separately through the configured FreeLLMAPI desktop gateway.

## AI in Healthcare

| Input | Expected routing |
| --- | --- |
| Topic **AI in Healthcare**, language **English** | **Tech → Tech Writer Agent**. Artificial intelligence is the central subject. |

### Illustrative post

In healthcare, a useful starting point for AI is a well-defined task. For example, a tool could help a care team organize information from a long patient record before a clinician reviews it.

Before putting such a tool into practice, decide who verifies its output, how errors will be reported, and what patient information the tool actually needs. Test it against the cases clinicians see in their own setting.

If you were choosing one workflow to pilot, what would you measure to decide whether the tool was genuinely helping?

## Remote Work Productivity

| Input | Expected routing |
| --- | --- |
| Topic **Remote Work Productivity**, language **Bengali** | **General → General Writer Agent**. The focus is team habits and productivity. |

### Illustrative post

দূর থেকে কাজের ক্ষেত্রে দিনের শুরুতেই ঠিক করুন কোন কাজটি আজ শেষ করা সবচেয়ে জরুরি। মনোযোগ দিয়ে কাজ করার জন্য ক্যালেন্ডারে সময় রাখুন এবং কখন বার্তার উত্তর দিতে পারবেন, তা দলকে জানান।

সপ্তাহে একবার সবাই সংক্ষেপে লিখতে পারেন কী শেষ হয়েছে, কোথায় কাজ আটকে আছে এবং কার সহায়তা দরকার। এতে সহকর্মীরা নিজেদের সুবিধামতো সময়ে হালনাগাদ তথ্য দেখতে পারেন এবং প্রয়োজনমতো সাড়া দিতে পারেন।

দূর থেকে কাজ করার সময় মনোযোগ ধরে রাখতে আপনার দলের কোন অভ্যাসটি সবচেয়ে কাজে আসে?

## Live execution

With a configured key, run both commands in PowerShell or use the corresponding Streamlit example buttons.

```powershell
python main.py --topic "AI in Healthcare" --language English
python main.py --topic "Remote Work Productivity" --language Bengali
```

Check the category, selected writer, validation result and final post against the expectations above. Label any captured results with the model and run date.

## Live results recorded December 3, 2026

Both CLI runs used FreeLLMAPI with the requested model set to `auto`. The CLI did not capture the specific upstream model. The posts below are the original model output.

### AI in Healthcare — English

**Tech → Tech Writer Agent.** Both the paragraph check and model review passed on the first draft. Router reason “The topic centers on AI technology applied to healthcare.”

> Artificial Intelligence (AI) is revolutionizing healthcare, bringing unprecedented efficiency and accuracy to diagnosis, treatment, and patient care. AI algorithms can analyze vast amounts of medical data, from imaging scans to electronic health records, to identify patterns and make predictions that even the most skilled clinicians might miss. This isn't about replacing human expertise but augmenting it, allowing healthcare professionals to make more informed decisions and focus on what they do best: caring for patients.
>
> The practical benefits are immense. AI can streamline administrative tasks, reducing the burden of paperwork and freeing up time for direct patient interaction. It can also predict disease outbreaks, personalize treatment plans, and even assist in drug discovery, potentially accelerating the development of life-saving medications. Moreover, AI-powered tools can make healthcare more accessible, especially in underserved areas, by providing remote diagnostics and virtual health assistants.
>
> However, challenges remain. Data privacy and security are paramount, as AI systems rely on sensitive patient information. There's also the issue of bias in AI algorithms, which can lead to disparities in care if not properly addressed. Additionally, integrating AI into existing healthcare systems requires significant investment and training, which can be a barrier for some institutions.
>
> As AI continues to evolve, its potential to transform healthcare is immense. The question is, how can we ensure that these advancements are equitable, ethical, and accessible to all? What steps can your organization take to harness the power of AI in healthcare while addressing these challenges?

The model reviewer approved this draft. Some broad claims about accuracy and impact still warrant editorial review before publication.

### Remote Work Productivity — Bengali

**General → General Writer Agent.** Both checks passed on the first draft. Router reason “The topic focuses on productivity and workplace habits rather than digital technology.”

> রিমোট ওয়ার্ক বা বাড়ি থেকে কাজ করার ধারণাটি এখন আমাদের পেশাগত জীবনের একটি পরিচিত অংশ। কিন্তু অনেক সময় অফিস ও ঘরের সীমানা মিশে যাওয়ায় সারাদিন কাজ করেও কাঙ্ক্ষিত ফল পাওয়া যায় না। এতে একদিকে যেমন কাজের মান কমে, অন্যদিকে মানসিক ক্লান্তিও বাড়তে থাকে।
>
> প্রোডাক্টিভিটি বাড়ানোর আসল চাবিকাঠি হলো নির্দিষ্ট রুটিন তৈরি করা এবং কাজের জন্য একটি আলাদা স্থান নির্ধারণ করা। যখন আপনি প্রতিদিন নির্দিষ্ট সময়ে কাজ শুরু করবেন এবং কাজের মাঝে ছোট বিরতি নেবেন, তখন ফোকাস বজায় রাখা সহজ হয়। এছাড়া, অপ্রয়োজনীয় নোটিফিকেশন বন্ধ রাখা এবং কাজের একটি পরিষ্কার টু-ডু লিস্ট তৈরি করাও দারুণ কার্যকরী।
>
> মনে রাখবেন, রিমোট ওয়ার্কে দীর্ঘ সময় কাজ করাই সফলতার প্রমাণ নয়, বরং নির্ধারিত সময়ে স্মার্টলি কাজ শেষ করাই আসল কথা। আপনার রিমোট ওয়ার্কের দিনে প্রোডাক্টিভিটি বাড়ানোর সবচেয়ে কার্যকর উপায় কোনটি বলে আপনার মনে হয়?
