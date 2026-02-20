"""Quick test to verify semantic chunker works."""

from app.ml.nlp.bert.chunker import SemanticChunker
import logging

logging.basicConfig(level=logging.INFO)


def test_basic_chunking():
    """Test basic chunking functionality."""
    print("\n" + "=" * 60)
    print("Testing SemanticChunker initialization and basic chunking")
    print("=" * 60 + "\n")

    # Sample text
    text = """
    Artificial intelligence (AI) is intelligence demonstrated by machines, as opposed to
    natural intelligence displayed by animals including humans. AI research has been defined
    as the field of study of intelligent agents, which refers to any system that perceives
    its environment and takes actions that maximize its chance of achieving its goals.
    Machine learning is a subset of AI that provides systems the ability to automatically
    learn and improve from experience without being explicitly programmed.
    """

    try:
        # Initialize chunker
        print("Initializing SemanticChunker...")
        chunker = SemanticChunker(capacity=200, overlap=20)
        print(f"✓ Chunker initialized: {chunker}\n")

        # Test chunking
        print("Chunking text...")
        chunks: list = chunker.chunk_text(text)  # type: ignore
        print(f"✓ Created {len(chunks)} chunks\n")

        # Display chunks
        for i, chunk in enumerate(chunks, 1):
            chunk_str = str(chunk)
            print(f"Chunk {i} ({len(chunk_str)} chars):")
            print(f"  {chunk_str.strip()[:100]}...")
            print()

        # Test with metadata
        print("\nTesting with metadata...")
        chunks_meta: list = chunker.chunk_text(text, return_metadata=True)  # type: ignore
        print(f"✓ Created {len(chunks_meta)} chunks with metadata\n")

        for chunk_data in chunks_meta:
            chunk_dict = dict(chunk_data)  # type: ignore
            print(
                f"Chunk #{chunk_dict.get('chunk_id')}: "
                f"{chunk_dict.get('length')} chars, "
                f"{chunk_dict.get('token_count')} tokens"
            )

        # Test stats
        print("\nGetting chunk statistics...")
        stats = chunker.get_chunk_stats(text)
        print("✓ Statistics:")
        print(f"  Total chars: {stats['total_chars']}")
        print(f"  Num chunks: {stats['num_chunks']}")
        print(f"  Avg chunk length: {stats['avg_chunk_length']:.1f}")
        print(f"  Total tokens: {stats['total_tokens']}")

        print("\n" + "=" * 60)
        print("✓ All tests passed!")
        print("=" * 60 + "\n")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback

        traceback.print_exc()
        return False

    return True


if __name__ == "__main__":
    success = test_basic_chunking()
    exit(0 if success else 1)
