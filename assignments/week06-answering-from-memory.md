---
week: Wk 6
---

# Week 6 Exercise: Answering from Memory

Due before class in Week 6. 

## Background
Chatbots often answer from **parametric memory**: what they absorbed in training and stored in their weights (Magesh et al. call this "closed-book" answering, §3.1). Here you test what happens when they do. Do they hallucinate? If so, in what ways and in what circumstances? 

## What to do
**1. Ask questions to a current chatbot.** Each prompt should start with "Answer from memory, without searching." In each, give the chatbot a claim and ask for published sources that support it (author, title, year, page). More specifically:
- Two claims should have real support, e.g. "Agents trained with rewards often find loopholes in the reward."
- One claim should be something you believe nobody has published, e.g. "Turing's 1950 paper predicted that computers would hallucinate."

**2. Check the answers yourself** and label them as follows: *invented* (the source does not exist), *misgrounded* (the source exists but does not say that), *correct*, or *declined* (the chatbot said it did not know).

**3. Ask again with internet search allowed.** Does the chatbot correct itself? 

**4. What does it show?** Did it signal uncertainty where it was wrong? Does Kalai et al. (guessing pays) or Hicks et al. (indifference to truth) explain your results better?

## Your write-up
In your write-up, please address the four points above, about 2 pages in total.  