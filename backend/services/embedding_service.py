from sentence_transformers import SentenceTransformer

# Initially, no model is loaded
model = None


def get_model():
    global model

    if model is None:
        print("Loading embedding model...")
        model = SentenceTransformer("all-mpnet-base-v2")

    return model


def create_embedding(text: str):
    """Single-text embedding - used for one-off calls like embedding a
    user's question in /ask, where there's only ever one string."""

    embedding_model = get_model()
    embedding = embedding_model.encode(text)

    return embedding.tolist()


def create_embeddings_batch(texts: list):
    """
    Embeds many texts in one call instead of one .encode() call per text.
    This is the actual fix for slow indexing - .encode() internally
    batches inputs through the model together (batch_size=32 by default),
    which is far faster than paying per-call overhead hundreds of times
    in a Python loop.
    """
    embedding_model = get_model()

    embeddings = embedding_model.encode(
        texts,
        batch_size=64,
        show_progress_bar=False,
        convert_to_numpy=True
    )

    return embeddings.tolist()
