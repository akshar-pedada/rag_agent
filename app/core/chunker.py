import tiktoken

async def chunk_markdown(md_text: str, max_tokens: int = 512):
    enc = tiktoken.get_encoding("cl100k_base")
    tokens = enc.encode(md_text)
    return [
        enc.decode(tokens[i:i+max_tokens])
        for i in range(0, len(tokens), max_tokens)
    ]

#checkout individual components for more details