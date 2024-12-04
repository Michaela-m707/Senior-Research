import openai

openai.api_key = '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'  

completion = openai.ChatCompletion.create(
    model="gpt-4",  # or "gpt-3.5-turbo" if you prefer
    messages=[
        {
            "role": "user",
            "content": "What is a sandhill crane?",
        },
    ],
)

# Print the response content
print(completion.choices[0].message['content'])
