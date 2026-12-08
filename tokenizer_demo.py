from tokenizers import Tokenizer

tokenizer = Tokenizer.from_pretrained("gpt2")

text = "I love programming!"

encoded = tokenizer.encode(text)

print("encoded tokens: ", encoded.tokens)
print("encoded ids: ", encoded.ids)
print(tokenizer.decode(encoded.ids))
