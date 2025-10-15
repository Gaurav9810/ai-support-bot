#  AI Customer Support Bot 

Hey everyone! This is a cool little AI Customer Support Bot I built. The main idea was to create a chatbot that can handle basic questions on its own but is smart enough to know when to pass the conversation to a human.

It first tries to answer questions from a simple FAQ list. If it gets a question it doesn't know (like "hi" or something random), it uses the Google Gemini AI to figure out what's going on and tells the user to wait for a real person. Pretty neat, right?

This was built for a project assignment, and honestly, figuring out the API stuff was a journey, but we got it working perfectly!

##  What It Can Do

* **Answers FAQs Instantly**: If you ask something from the `faqs.json` file, it'll give you the answer right away.
* **Knows When It's Stumped**: For questions it doesn't know, it won't just say "I don't understand." Instead, it escalates to the Gemini LLM.
* **Handles Greetings**: It knows how to say hello back! No need to call a massive AI just for a simple "hi".
* **Keeps Track of the Convo**: It remembers what you've talked about in a session. The AI uses this to give a helpful summary to the human agent.
* **Keeps API Keys Safe**: I learned how to use a `.env` file so my secret API key isn't just sitting in the code for anyone to see. Super important!
* **"Bot is typing..." Animation**: A little feature to make the wait for AI responses feel less like a bug and more like it's actually thinking.

## Tech I Used

* **Backend**: Python & Flask
* **The Brains**: Google Gemini Pro API
* **Frontend**: Plain old HTML, CSS, and JavaScript
* **Security**: `python-dotenv` to hide my API key

##  How to Get it Running

Wanna try it out yourself? Here's how:

### You'll Need:

* Python (pretty much any version 3.7 or newer)
* A Gemini API Key. You can get a free one from [Google AI Studio](https://aistudio.google.com/app/apikey).

### Steps:

1.  **Clone this project**
    ```bash
    git clone [https://github.com/your-username/ai-support-bot.git](https://github.com/your-username/ai-support-bot.git)
    cd ai-support-bot
    ```

2.  **Make a `.env` file**
    Create a new file in the main folder called `.env`. Inside it, put your API key like this:
    ```
    GEMINI_API_KEY=YOUR_API_KEY_GOES_HERE
    ```

3.  **Install the stuff it needs**
    Open your terminal in the project folder and run:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run it!**
    ```bash
    python app.py
    ```

5.  **Check it out in your browser**
    Open your favorite browser and go to `http://127.0.0.1:5000`. You should see the chat window!

## The "Magic" Prompt

As required by the project, here's the instruction I give to the Gemini AI when the bot gets stuck. I basically tell it to act like a helpful assistant who is handing off the chat to a human.

```python
system_prompt = (
    "You are a helpful customer support assistant. A user's query could not be answered by our FAQ bot. "
    "Politely inform the user that you are connecting them to a human agent and that they should wait. "
    "Then, provide a brief summary of the user's conversation so far for the human agent."
)