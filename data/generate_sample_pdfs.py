"""
Generate sample PDF documents for RAG testing
Creates technical documentation about AI topics
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from datetime import datetime


def create_mcp_documentation():
    """Create documentation about Model Context Protocol"""

    filename = "data/MCP_Model_Context_Protocol_Guide.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='darkblue',
        spaceAfter=30,
        alignment=TA_CENTER
    )

    story.append(Paragraph("Model Context Protocol (MCP)", title_style))
    story.append(Paragraph("Technical Reference Guide", styles['Heading2']))
    story.append(Spacer(1, 0.3*inch))

    # Introduction
    story.append(Paragraph("1. Introduction to MCP", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    The Model Context Protocol (MCP) is an open protocol that standardizes how applications
    provide context to Large Language Models (LLMs). MCP enables seamless integration between
    AI systems and external data sources, tools, and services.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Key benefits of MCP include: standardized interfaces for context provision, reduced integration
    complexity, improved security through controlled access patterns, and enhanced composability
    of AI systems. MCP servers act as intermediaries between LLMs and data sources, exposing
    structured interfaces for queries and operations.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.3*inch))

    # Architecture
    story.append(Paragraph("2. MCP Architecture", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    An MCP system consists of three main components: MCP Hosts (LLM applications like Claude Code),
    MCP Clients (protocol client implementations), and MCP Servers (services exposing data and tools).
    The protocol uses JSON-RPC 2.0 for message exchange, supporting both request-response and
    streaming patterns.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    MCP Servers expose three primary types of capabilities: Resources (data and content that can be
    read), Tools (functions the LLM can invoke), and Prompts (templated interactions). Each capability
    type has specific metadata schemas and invocation patterns defined by the protocol specification.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.3*inch))

    # Implementation
    story.append(PageBreak())
    story.append(Paragraph("3. Implementing MCP Servers", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    To implement an MCP server, developers must handle protocol initialization, capability discovery,
    and request processing. The server must respond to standard MCP methods including initialize,
    tools/list, tools/call, resources/list, and resources/read. Authentication and authorization
    can be implemented using various mechanisms including API keys, OAuth, or mutual TLS.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    FastMCP is a Python framework that simplifies MCP server development. It provides decorators
    for defining tools (@mcp.tool), automatic schema generation from type hints, and built-in
    error handling. Servers can be deployed as standalone services, embedded in applications,
    or run in containerized environments. Connection management, including WebSocket and stdio
    transports, is handled automatically by the framework.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.3*inch))

    # Best Practices
    story.append(Paragraph("4. Best Practices", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    When designing MCP servers, prioritize clear tool descriptions with comprehensive parameter
    documentation. Tools should be idempotent where possible and handle errors gracefully with
    informative messages. For data-intensive operations, implement pagination and caching strategies.
    Security considerations include input validation, rate limiting, and audit logging for all operations.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Performance optimization techniques include connection pooling for database access, lazy loading
    of large resources, and asynchronous processing for long-running operations. Documentation should
    include example usage, expected response formats, and error codes. Regular testing with actual
    LLM clients ensures compatibility and optimal user experience.
    """
    story.append(Paragraph(content, styles['BodyText']))

    # Build PDF
    doc.build(story)
    print(f"✓ Created: {filename}")


def create_rag_documentation():
    """Create documentation about RAG systems"""

    filename = "data/RAG_Retrieval_Augmented_Generation_Guide.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='darkgreen',
        spaceAfter=30,
        alignment=TA_CENTER
    )

    story.append(Paragraph("Retrieval-Augmented Generation", title_style))
    story.append(Paragraph("Advanced Implementation Guide", styles['Heading2']))
    story.append(Spacer(1, 0.3*inch))

    # Introduction
    story.append(Paragraph("1. Overview of RAG", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Retrieval-Augmented Generation (RAG) is a technique that enhances Large Language Models by
    incorporating external knowledge retrieval. Instead of relying solely on parametric knowledge
    encoded during training, RAG systems dynamically retrieve relevant information from external
    sources to ground their responses in factual, up-to-date information.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    The RAG paradigm addresses key limitations of standalone LLMs: hallucination reduction through
    factual grounding, knowledge freshness by accessing current information, and domain specialization
    without requiring model retraining. RAG systems are particularly valuable for enterprise applications
    requiring accurate, verifiable responses based on proprietary data.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.3*inch))

    # Components
    story.append(Paragraph("2. RAG System Components", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    A production RAG system consists of three primary components: document processing, retrieval,
    and generation. Document processing involves loading source documents, chunking text into
    meaningful segments, and generating embeddings for semantic search. Chunk size, overlap, and
    splitting strategy significantly impact retrieval quality.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    The retrieval component implements search over processed documents. Effective retrieval requires
    a vector database for semantic search, optional keyword search for exact matching, and re-ranking
    to improve precision. Hybrid search approaches combining semantic and keyword methods often
    outperform single-method retrieval. Dense retrieval uses neural embeddings while sparse retrieval
    employs traditional IR techniques like BM25.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.3*inch))

    # Optimization
    story.append(PageBreak())
    story.append(Paragraph("3. Optimization Strategies", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Optimizing RAG systems requires attention to multiple dimensions. Chunking strategy should balance
    context preservation with retrieval precision - typical chunk sizes range from 500 to 1500 tokens
    with 10-20% overlap. Embedding model selection impacts both quality and latency; domain-specific
    fine-tuning can improve relevance for specialized applications.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Advanced techniques include query decomposition for complex questions, hypothetical document
    embeddings (HyDE) for improved matching, and contextual compression to reduce prompt size.
    Re-ranking with cross-encoder models provides significant accuracy improvements at moderate
    computational cost. Metadata filtering enables efficient subset search, while semantic caching
    reduces redundant processing for similar queries.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.3*inch))

    # Evaluation
    story.append(Paragraph("4. Evaluation and Monitoring", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    RAG system evaluation requires metrics for both retrieval and generation quality. Retrieval
    metrics include precision at k, recall, mean reciprocal rank (MRR), and normalized discounted
    cumulative gain (NDCG). Generation quality can be assessed through faithfulness (grounding in
    retrieved context), answer relevance, and factual accuracy.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Production monitoring should track retrieval latency, embedding generation time, LLM inference
    duration, and end-to-end response time. Quality metrics include citation accuracy, answer
    completeness, and user satisfaction scores. A/B testing different retrieval strategies helps
    optimize system parameters for specific use cases. Regular evaluation on held-out test sets
    ensures continued performance as data and usage patterns evolve.
    """
    story.append(Paragraph(content, styles['BodyText']))

    # Build PDF
    doc.build(story)
    print(f"✓ Created: {filename}")


def create_ai_agents_documentation():
    """Create documentation about AI Agents"""

    filename = "data/AI_Agents_Architecture_Patterns.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='darkred',
        spaceAfter=30,
        alignment=TA_CENTER
    )

    story.append(Paragraph("AI Agents: Architecture and Patterns", title_style))
    story.append(Paragraph("Design Principles for Autonomous Systems", styles['Heading2']))
    story.append(Spacer(1, 0.3*inch))

    # Introduction
    story.append(Paragraph("1. Introduction to AI Agents", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    AI agents are autonomous systems capable of perceiving their environment, making decisions,
    and taking actions to achieve specified goals. Modern AI agents leverage Large Language Models
    as reasoning engines, combined with tools and memory to interact with external systems and
    maintain context across interactions.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    The agent paradigm extends beyond simple request-response interactions, enabling multi-step
    reasoning, planning, and execution. Agents can break down complex tasks, recover from errors,
    and adapt strategies based on feedback. Key characteristics include goal-directed behavior,
    autonomy in decision-making, and the ability to learn from experience.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.3*inch))

    # Architecture
    story.append(Paragraph("2. Agent Architecture Patterns", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    The ReAct (Reasoning + Acting) pattern interleaves reasoning and action steps, allowing agents
    to dynamically adjust their approach based on intermediate observations. Agents generate thoughts
    about what to do next, execute actions using available tools, and observe results before proceeding.
    This pattern is particularly effective for tasks requiring multi-step problem solving.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Planning agents decompose complex goals into subtasks before execution. Techniques include
    hierarchical task networks, which structure tasks into dependent subtasks, and chain-of-thought
    planning, where agents explicitly reason through problem decomposition. Memory systems enable
    agents to maintain short-term context and long-term knowledge, using vector stores for semantic
    memory and structured databases for episodic memory.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.3*inch))

    # Tools and Integration
    story.append(PageBreak())
    story.append(Paragraph("3. Tool Use and Integration", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Agents interact with external systems through tool interfaces. Effective tool design requires
    clear descriptions, well-defined parameters with type constraints, and comprehensive error handling.
    Function calling APIs enable LLMs to generate structured tool invocations, which the agent
    execution framework validates and executes safely.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Tool selection strategies determine which tools agents invoke for given tasks. Simple approaches
    use LLM reasoning over tool descriptions, while advanced methods employ learned retrieval over
    large tool libraries. Tool composition allows agents to chain multiple tools, with outputs from
    one tool serving as inputs to another. Sandboxing and permission systems ensure safe tool execution
    in production environments.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.3*inch))

    # Best Practices
    story.append(Paragraph("4. Development Best Practices", styles['Heading1']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Successful agent development requires careful prompt engineering, robust error handling, and
    comprehensive testing. Prompts should clearly specify agent objectives, available tools, output
    formats, and behavioral constraints. Agents should gracefully handle API failures, invalid tool
    calls, and ambiguous instructions. Testing should cover both happy paths and edge cases, including
    adversarial inputs.
    """
    story.append(Paragraph(content, styles['BodyText']))
    story.append(Spacer(1, 0.2*inch))

    content = """
    Monitoring agent behavior in production involves tracking tool usage patterns, success rates,
    execution times, and cost metrics. Human-in-the-loop patterns enable oversight for high-stakes
    decisions, with agents requesting approval before executing sensitive operations. Iterative
    refinement based on real-world performance data is essential for improving agent capabilities
    over time. Version control for prompts and configurations enables systematic experimentation
    and rollback capabilities.
    """
    story.append(Paragraph(content, styles['BodyText']))

    # Build PDF
    doc.build(story)
    print(f"✓ Created: {filename}")


def main():
    """Generate all sample PDFs"""
    print("="*70)
    print("GENERATING SAMPLE PDF DOCUMENTS")
    print("="*70 + "\n")

    try:
        create_mcp_documentation()
        create_rag_documentation()
        create_ai_agents_documentation()

        print("\n" + "="*70)
        print("PDF GENERATION COMPLETE")
        print("="*70)
        print("\n✓ Created 3 technical PDF documents in data/ directory")
        print("  - MCP_Model_Context_Protocol_Guide.pdf")
        print("  - RAG_Retrieval_Augmented_Generation_Guide.pdf")
        print("  - AI_Agents_Architecture_Patterns.pdf")
        print("\nThese documents will be used for RAG testing.")
        print("="*70 + "\n")

    except Exception as e:
        print(f"\n✗ Error generating PDFs: {e}")
        print("Make sure reportlab is installed: pip install reportlab")


if __name__ == "__main__":
    main()
