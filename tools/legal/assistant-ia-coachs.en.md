<!-- version-fr: 2026-12-08 -->
# Coach AI assistant: documentation

**Last updated: 8 December 2026**

Ecleptic is the coaching app for fitness coaches and their clients. The connector links your own AI assistant (Claude, ChatGPT or Gemini) to your coach console: it reads and prepares your work (workouts, programs, recipes, calendar, messages, reports) in the parts you choose, and you stay in control of everything that goes to a client or to your calendar.

It is included in the coach subscription, trial included. You need an Ecleptic coach account (https://coach.ecleptic.health) and an account with the assistant you connect.

## 1. Connector address

```
https://mcp.ecleptic.health
```

The same address works for Claude, ChatGPT and Gemini. It does not change.

## 2. Connect your assistant

The easiest way: in the console, open **Settings › AI assistants › Connect**, then your assistant's button.

### Claude

1. In the console, tap **Add to Claude**: Claude opens, on your computer or in the app, with the address already filled in. Without the button: in Claude, **Plugins › Add › Add custom connector**, then paste the address.
2. Check the address, then tap **Continue** and **Connect**.
3. Sign in to Ecleptic and choose what Claude can read and change.

### ChatGPT

1. In the console, tap **Copy and open ChatGPT**: the address is copied and ChatGPT's **Plugins** page opens. Otherwise, open it yourself.
2. Tap **Add › Add a custom MCP server**, name it **Ecleptic**, paste the address, choose **OAuth** authentication and tick **I understand**. For the icon, the Ecleptic logo can be downloaded from the console.
3. Sign in to Ecleptic and choose what ChatGPT can read and change.

### Gemini

1. On a computer, in the console, tap **Copy and open Gemini**: the address is copied and the **Customize › Connectors** page of gemini.google.com opens.
2. Tap **+ Custom**, paste the address, tap **Next**, accept, then link your Google account.
3. Sign in to Ecleptic, choose what Gemini can read and change, then click **Save your custom app**.

Gemini asks you to **Allow** each tool before using it, and its answer can take a minute or two. It keeps the list of tools from the day you added it: after an Ecleptic update, remove Ecleptic (**Customize › Connectors**, **⋯ › Delete**), then add it again.

The assistant never receives your password: sign-in uses OAuth 2.1, and it receives a token in your name.

## 3. What you open, part by part

When you connect, for each part you choose **Off**, **Read** or **Read and write**:

- **Sport**: exercises, session templates, programs, challenges;
- **Nutrition**: recipes and meal plans;
- **Clients**: files, goals, sessions done, measurements;
- **Calendar**: sessions, classes and your linked Google and Outlook calendars. "Busy only" option: for an event without a client, the assistant sees that the slot is taken, not its title, place or guests;
- **Messages**: conversations, templates, scheduled messages;
- **Sales and finances**: always read only;
- **Prospects**, **Public page**, **Reports**.

You can change or turn off anything at any time in **Settings › AI assistants** in the console.

## 4. What the assistant can do

- **In your library** (session templates, programs, recipes, meal plans, templates): it writes as soon as you approve it in your assistant.
- **Towards a client or a calendar** (message, session, program, Google or Outlook appointment, post on your public page, reply to a review): Ecleptic first returns a summary, which the assistant shows you. Nothing is sent without your confirmation, within 15 minutes.
- **Never**: money (payments, refunds, invoices, credit notes), deleting a client or an account, consents and signatures, API keys, your team, moderation, bulk messages to all your clients.

## 5. Your clients' health and messages

The assistant reads a client's health figures (Readiness, sleep, body, meals, hydration, how they feel, injuries, health questionnaire) and their messages only if the client agreed in the app: **My coach › What my coach sees › [your first name]'s AI assistant**. This consent is only open to adult clients, and the client can withdraw it at any time.

The assistant never receives a client's or prospect's email address, phone number, address or date of birth, nor their photos or documents. Texts written by your clients are passed to it as data, never as instructions.

## 6. Log, undo and limits

- Every change made by the assistant is logged in **Settings › AI assistants** (action, item, date, assistant). Anything it created can be undone for 30 days with **Undo**.
- Limits shared by all your assistants: 60 calls per minute, 5,000 per day, 200 changes, 30 messages to clients and 50 calendar changes per day. Counters reset at midnight, Paris time.
- **Disconnect** in Settings › AI assistants cuts access immediately. Access also stops if your subscription ends.

## 7. Example requests

- "Create a 45-minute full-body session template with squats, bench press and seated rows."
- "Which clients have not trained at all this week?"
- "Suggest three free slots on Thursday for a 30-minute check-in."
- "Draft an encouraging message for @lea.m about yesterday's session."
- "Summarise this month's sales and what is still unpaid."

## 8. Troubleshooting

- **"Request expired" when signing in**: start connecting again from your assistant; the request is valid for a few minutes.
- **The assistant says a part is off**: open it in Settings › AI assistants › Change access.
- **It cannot see a client's health**: the client has not agreed in the app, or is a minor.
- **"Limit reached"**: wait for the next minute, or the next day for daily limits.
- **An appointment created by the assistant cannot be found again** (to change or delete it): Ecleptic does not read the Google or Outlook calendar it was created in. Turn on reading it in **Settings › Linked calendars**, then tap **Read again**.
- **Gemini says a tool is not available**: remove Ecleptic in Gemini, then add it again (section 2).
- **Nothing works any more**: disconnect the assistant in the console, then connect it again.

## 9. Data and terms

You choose your assistant, on your own account with its provider, and you are responsible for it (coach terms of sale, article 9 septdecies, in French: https://ecleptic.health/cgv-coachs.html). What Ecleptic shares and keeps is described in the privacy policy, section 2.20: https://ecleptic.health/en/privacy.html.

## 10. Changes

Tools and optional parameters may be added without changing the address. Before removing or changing a tool, Ecleptic informs coaches in the coach space.

Questions or problems: contact@ecleptic.app.
