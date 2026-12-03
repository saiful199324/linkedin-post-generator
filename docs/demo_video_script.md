# Demo video script

The [completed demonstration](demo.mp4) runs **2 minutes 29 seconds**. Use the plan below if you want to record another take. The suggested timeline runs **2 minutes 50 seconds**.

## Before recording

1. Install the project and configure `.env` off-screen. Close the file and any terminal or browser tab that displays credentials or billing details.
2. Start Streamlit with `python -m streamlit run app.py`. Open the local app, the README graph, and `workflows/linkedin_workflow.py` for quick switching.
3. Rehearse both requests. If API latency pushes the recording beyond three minutes, trim waiting time while keeping the clicks and real results visible. With no working key, label sample posts as illustrative and record the live run once API access is available.

## Recording plan and English voice-over

| Time | Screen and action | Voice-over |
| --- | --- | --- |
| 00:00–00:20 | Show the app title, topic input and language selector. | “This is the AI-Powered LinkedIn Post Generator. It takes a topic and a preferred language, chooses a specialized writer, and reviews the result before making it available to copy or download.” |
| 00:20–00:45 | Show the Mermaid diagram in the README and the prompts and agents folders in the editor. | “The Router Agent asks the model to classify the topic by meaning. Pydantic gives that response a fixed shape with a category and an explanation. The two writers are LangChain agents with different system prompts. The Tech writer explains practical applications, and the General writer focuses on insights that readers can use.” |
| 00:45–01:10 | Show the conditional edges in `workflows/linkedin_workflow.py` and the fields in `workflows/state.py`. | “LangGraph manages execution. After classification, the graph passes the topic and language to exactly one writer. It then counts paragraphs and asks the model to review the language, relevance, tone and ending. If a draft fails, the graph sends feedback back to the same writer and allows at most two regenerations.” |
| 01:10–01:50 | Click **AI in Healthcare — English**, then **Generate LinkedIn Post**. Show the category, reason, Tech branch, validation status and ending. | “For AI in Healthcare, I select English and generate the post. The router chooses Tech because the topic focuses on applying artificial intelligence in healthcare. The diagram highlights the Tech Writer Agent. The validator reports the result, and the output shows the paragraph and word counts. The post ends with a question that invites comments.” |
| 01:50–02:30 | Click **Remote Work Productivity — Bengali**, then **Generate LinkedIn Post**. Show the routing details, General branch, Bengali output and download control. | “For Remote Work Productivity, I request Bengali. The router selects General because the subject is how people organize their work. The General Writer Agent keeps the requested language and writes about practical work habits. The post appears in Bengali, including the closing question or action. I can copy it or download it as UTF-8 text.” |
| 02:30–02:50 | Show the two CLI commands from the README, then return to the app. | “Both the Streamlit app and the command line call the same workflow. The offline Pytest suite checks the routing, language propagation, validation and retry limits. That completes the demonstration.” |

Adjust the example narration to match the actual classification reason, paragraph count and ending on screen.

## Optional Bengali narration

| Time | Voice-over |
| --- | --- |
| 00:00–00:20 | “এই অ্যাপে একটি বিষয় এবং পছন্দের ভাষা দিলে লিংকডইন পোস্টের খসড়া তৈরি হয়। অ্যাপটি দেখায় কোন লেখক কাজটি করেছে এবং খসড়াটি যাচাইয়ে উত্তীর্ণ হয়েছে কি না।” |
| 00:20–00:45 | “রাউটার বিষয়ের অর্থ দেখে টেক অথবা জেনারেল বিভাগ বেছে নেয়। Pydantic বিভাগ ও কারণ যাচাই করে। দুই লেখকের কাজের জন্য আলাদা নির্দেশনা আছে।” |
| 00:45–01:10 | “LangGraph বিষয় ও ভাষা নির্বাচিত লেখকের কাছে পাঠায়। এরপর অনুচ্ছেদ গোনা হয় এবং মডেল ভাষা, প্রাসঙ্গিকতা, লেখার ভঙ্গি ও শেষের প্রশ্ন যাচাই করে। খসড়া গ্রহণযোগ্য না হলে একই লেখক সর্বোচ্চ দুইবার আবার লিখতে পারে।” |
| 01:10–01:50 | “প্রথম উদাহরণে স্বাস্থ্যসেবায় কৃত্রিম বুদ্ধিমত্তা নিয়ে ইংরেজিতে পোস্ট তৈরি করছি। এখানে কৃত্রিম বুদ্ধিমত্তাই মূল বিষয়। তাই রাউটার টেক বিভাগ বেছে নিয়েছে এবং চিত্রে টেক লেখককে দেখানো হচ্ছে।” |
| 01:50–02:30 | “দ্বিতীয় উদাহরণে দূর থেকে কাজের উৎপাদনশীলতা নিয়ে বাংলায় পোস্ট তৈরি করছি। কাজের অভ্যাস এখানে মূল বিষয়, তাই জেনারেল লেখক নির্বাচিত হয়েছে। পোস্টের শেষে পাঠকের জন্য একটি প্রশ্ন বা করণীয় আছে।” |
| 02:30–02:50 | “ওয়েব ইন্টারফেস ও কমান্ড লাইন একই ওয়ার্কফ্লো ব্যবহার করে। পরীক্ষাগুলো দিয়ে রাউটিং, ভাষা ও পুনরায় লেখার সীমা যাচাই করা যায়।” |

## Record on Windows

On Windows 11, open **Snipping Tool → Record → New** or press **Win + Shift + R**. Select an area containing the app and editor, enable the microphone, start recording, and follow the plan. Stop and save the recording as an MP4. Play it back to verify legibility and narration. [Microsoft recording instructions](https://support.microsoft.com/en-us/windows/apps/use-snipping-tool-to-capture-screenshots)

## Submission checklist

- [ ] The recording lasts two to three minutes and the audio is clear.
- [ ] The architecture and conditional edge are visible.
- [ ] The English Tech and Bengali General results both show the category, reason, selected writer and validation status.
- [ ] The final post and closing CTA are readable for both examples.
- [ ] The recording contains no API keys, private account details, or notifications.
- [ ] The saved video plays successfully and is ready to submit.
