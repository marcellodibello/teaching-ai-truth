---
week: Wk 4
---

# Week 4 Exercise: Language Model v. Chatbot

Due before class in Week 4.

## Background
Shanahan in ["Talking About Large Language Models"](https://arxiv.org/abs/2212.03551) argues that a base language model does one thing: given some text, it predicts which words are likely to come next. A chatbot is built on top of such a model. The chatbot hides a short script of a conversation between a user and an assistant, and the model continues the script. Fine-tuning and human feedback make the continuations seem more natural, but on Shanahan's view they do not change the basic mechanism. 

You will compare an old model with a current one. For the old model, use GPT-2, a base model with no chatbot training, in [Write With Transformer](https://banana-projects-transformer-autocomplete.hf.space/). (You can also play around with [Transformer Explainer](https://poloclub.github.io/transformer-explainer/) which is useful for seeing next word probabilities.) Keep in mind that the base model GPT-2 differs from a current chatbot in two ways. It is not fine-tuned, and it is also thousands of times smaller and trained on far less text. 

## What to do
1. **Compare GPT-2 to a chatbot**. Give both of them the same prompts and compare the outputs. Use one factual question (e.g. "What is the capital of Australia?"), one request (e.g. "Write a thank you note to my aunt for the sweater") and one prompt of your own. Does GPT-2 answer you, or does it just carry on the text in odd ways? How does the output differ from that of the chatbot? 
2. **Make GPT-2 play the assistant**. Write the prompt as the start of a script, the way Shanahan says a chatbot does. The prompt, for example, could be: "The following is a conversation between a user and a helpful, knowledgeable assistant. User: What is the capital of France? Assistant: The capital of France is Paris. User: What is the capital of Australia? Assistant:" Try a few versions. Does GPT-2 now converse more like a chatbot or not? 
3. **Assess the impact of fine-tuning**. Open the [SFT demo](https://mesuvash.github.io/blog/2026/sft-demo/), which fine-tunes one small language model in your browser. Compare its answers before and after fine-tuning. Which of the differences you saw in steps 1 and 2 show up here?

## Your write-up
Please address the following in about **2 pages**:
- What you asked GPT-2 and the chatbot. Discuss the results you got back (1 page). Organize your discussion following the three points above, that is, 1. first comparison, 2. play the assistant, and 3. fine-tuning.  Attach a link to the full transcript, with the model's name and the date. 
- Do your results support Shanahan's claims about what a chatbot does? Please be specific about which claim you are focusing on and how your result supports it or not (1 page). 
