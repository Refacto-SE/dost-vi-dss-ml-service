"""Example usage of SemanticChunker for intelligent text splitting."""

import logging
from app.ml.nlp.bert.chunker import SemanticChunker

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Demonstrate semantic chunking capabilities."""

    # Sample long text for chunking
    sample_text = """
    Artificial intelligence (AI) is intelligence demonstrated by machines, as opposed to
    natural intelligence displayed by animals including humans. AI research has been defined
    as the field of study of intelligent agents, which refers to any system that perceives
    its environment and takes actions that maximize its chance of achieving its goals.

    The term "artificial intelligence" had previously been used to describe machines that
    mimic and display "human" cognitive skills that are associated with the human mind,
    such as "learning" and "problem-solving". This definition has since been rejected by
    major AI researchers who now describe AI in terms of rationality and acting rationally,
    which does not limit how intelligence can be articulated.

    Machine learning is a subset of AI that provides systems the ability to automatically
    learn and improve from experience without being explicitly programmed. Machine learning
    focuses on the development of computer programs that can access data and use it to learn
    for themselves. The process of learning begins with observations or data, such as examples,
    direct experience, or instruction, in order to look for patterns in data and make better
    decisions in the future based on the examples that we provide.

    Deep learning is part of a broader family of machine learning methods based on artificial
    neural networks with representation learning. Learning can be supervised, semi-supervised
    or unsupervised. Deep learning architectures such as deep neural networks, deep belief
    networks, recurrent neural networks and convolutional neural networks have been applied
    to fields including computer vision, speech recognition, natural language processing,
    machine translation, bioinformatics, drug design, medical image analysis, climate science,
    material inspection and board game programs.
    """

    # Initialize chunker
    logger.info("Initializing SemanticChunker...")
    chunker = SemanticChunker(
        capacity=100,  # Max characters per chunk
        overlap=50,  # Characters to overlap between chunks
    )

    # Example 1: Basic chunking
    logger.info("\n" + "=" * 60)
    logger.info("Example 1: Basic Text Chunking")
    logger.info("=" * 60)

    chunks: list[str] = chunker.chunk_text(sample_text)  # type: ignore
    logger.info(f"\nTotal chunks created: {len(chunks)}")

    for idx, chunk in enumerate(chunks, 1):
        chunk_str = str(chunk)
        logger.info(f"\n--- Chunk {idx} ({len(chunk_str)} chars) ---")
        logger.info(
            chunk_str.strip()[:200] + "..."
            if len(chunk_str) > 200
            else chunk_str.strip()
        )

    # Example 2: Chunking with metadata
    logger.info("\n" + "=" * 60)
    logger.info("Example 2: Chunking with Metadata")
    logger.info("=" * 60)

    chunks_with_metadata: list[dict[str, int | str]] = chunker.chunk_text(  # type: ignore
        sample_text, return_metadata=True
    )

    for chunk_data in chunks_with_metadata:
        logger.info(
            f"\nChunk #{chunk_data.get('chunk_id')}: "
            f"{chunk_data.get('length')} chars, "
            f"{chunk_data.get('token_count')} tokens, "
            f"position {chunk_data.get('char_start')}-{chunk_data.get('char_end')}"
        )

    # Example 3: Get chunking statistics
    logger.info("\n" + "=" * 60)
    logger.info("Example 3: Chunking Statistics")
    logger.info("=" * 60)

    stats = chunker.get_chunk_stats(sample_text)
    logger.info("\nChunking Statistics:")
    logger.info(f"  Total characters: {stats['total_chars']}")
    logger.info(f"  Number of chunks: {stats['num_chunks']}")
    logger.info(f"  Average chunk length: {stats['avg_chunk_length']:.1f} chars")
    logger.info(f"  Min chunk length: {stats['min_chunk_length']} chars")
    logger.info(f"  Max chunk length: {stats['max_chunk_length']} chars")
    logger.info(f"  Total tokens: {stats['total_tokens']}")
    logger.info(f"  Average tokens per chunk: {stats['avg_tokens_per_chunk']:.1f}")

    # Example 4: Using with NLP Pipeline
    logger.info("\n" + "=" * 60)
    logger.info("Example 4: Integration with NLP Pipeline")
    logger.info("=" * 60)

    from app.ml.nlp.nlp_pipeline import NLPPipeline

    # Initialize pipeline with chunking enabled
    pipeline = NLPPipeline(enable_chunking=True, enable_bert=False)

    # Access the chunker through the pipeline
    chunks_from_pipeline = pipeline.semantic_chunker.chunk_text(sample_text)
    logger.info(
        f"\nChunked via NLPPipeline: {len(chunks_from_pipeline)} chunks created"
    )
    print("abra \n \n", chunks_from_pipeline)
    # Example 5: Batch chunking multiple texts
    logger.info("\n" + "=" * 60)
    logger.info("Example 5: Batch Chunking Multiple Texts")
    logger.info("=" * 60)

    texts = [
        "This is a short document about machine learning.",
        "A longer document with more content that will be split into multiple chunks. "
        * 20,
        "Another document with moderate length discussing AI applications.",
    ]

    batch_chunks = chunker.chunk_texts(texts)
    for idx, text_chunks in enumerate(batch_chunks, 1):
        logger.info(f"\nText {idx}: {len(text_chunks)} chunks")

    logger.info("\n" + "=" * 60)
    logger.info("Examples completed successfully!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
