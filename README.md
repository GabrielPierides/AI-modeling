# AI-modeling

An AI model answers price questions by calling one function, `get_price`,
which reads `products.json`.

## How to run
1. `pip install -U google-genai`

2. Set the `GEMINI_API_KEY` environment variable to your API key.

3. `python main.py`


## The tool-use loop
1. **Describe the tool.** The program tells the model the function's name,
   what it does and what input it needs.
2. **Ask.** The user's question is sent to the model with that description.
3. **Model decides.** It either answers directly or requests a function call,
   such as `get_price(product_name="apple")`.
4. **Code runs the function.** The model cannot read the file itself.
   Our program does the lookup.
5. **Return the result.** The program sends it back, with the call ID so the
   model knows which request it answers.
6. **Repeat or finish.** The model may request another call. When it
   requests none, its text is the final answer.