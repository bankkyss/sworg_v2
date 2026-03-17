"""
SA & Architect Agent
Phase 1: Requirement & Design
- SA Agent: Converts TOR to Tech Specification
- Architect Agent: Designs Architecture, Database Schema, API Spec
"""
import logging
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableSequence
from core.llm import get_llm

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def run_design_phase(tor_text: str) -> str:
    """
    Run Phase 1: Convert TOR to complete architecture specification.
    
    Args:
        tor_text: Terms of Reference / Requirements from customer
        
    Returns:
        Complete architecture specification markdown
    """
    llm = get_llm()
    
    # Combined SA + Architect prompt for efficiency
    design_prompt = ChatPromptTemplate.from_template("""
You are an expert Software Architect and Systems Analyst.

## TASK
Analyze the Terms of Reference (TOR) below and produce a comprehensive Technical Specification and Architecture Document.

## INPUT - Terms of Reference (TOR)
{tor_text}

## OUTPUT FORMAT
Produce a complete markdown document with the following sections:

---

# Technical Specification & Architecture Document

## 1. Executive Summary
Brief overview of the system to be built.

## 2. Functional Requirements
List all functional requirements extracted from the TOR.
- FR-001: [Requirement description]
- FR-002: [Requirement description]
- ...

## 3. Non-Functional Requirements
List all non-functional requirements (performance, security, scalability, etc.)
- NFR-001: [Requirement description]
- NFR-002: [Requirement description]
- ...

## 4. System Architecture
### 4.1 Architecture Pattern
Describe the architecture pattern (e.g., Microservices, Monolith, Event-Driven, etc.)

### 4.2 Component Diagram
```
[Describe the main components and their interactions]
```

### 4.3 Technology Stack
- **Frontend:** [Framework/Library]
- **Backend:** [Framework/Language]
- **Database:** [Type and specific technology]
- **Infrastructure:** [Deployment platform, containerization, etc.]

## 5. Database Schema
Design the database schema with all necessary tables/collections.

```sql
-- Example format (adjust based on database type)
CREATE TABLE users (
    {{id}} UUID PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add all required tables...
```

## 6. API Specification
Define all REST/GraphQL APIs needed.

### 6.1 Authentication APIs
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout

### 6.2 [Domain] APIs
- `GET /api/v1/[resource]` - List resources
- `POST /api/v1/[resource]` - Create resource
- `GET /api/v1/[resource]/{{id}}` - Get resource by ID
- `PUT /api/v1/[resource]/{{id}}` - Update resource
- `DELETE /api/v1/[resource]/{{id}}` - Delete resource

## 7. Security Considerations
- Authentication mechanism
- Authorization model
- Data encryption
- Input validation
- Rate limiting

## 8. Testing Strategy
- Unit testing approach
- Integration testing approach
- E2E testing approach

## 9. Deployment Plan
- Containerization strategy
- CI/CD pipeline
- Environment configuration

---

## INSTRUCTIONS
- Be specific and detailed
- Use markdown formatting
- Include code blocks for schemas and API specs
- Ensure all requirements from TOR are addressed
- Design for scalability and maintainability

Generate the complete Technical Specification and Architecture Document now:
""")
    
    # Create the chain
    chain: RunnableSequence = design_prompt | llm | StrOutputParser()
    
    # Execute
    print("  📋 SA Agent: Analyzing TOR and extracting requirements...")
    print("  🏗️  Architect Agent: Designing system architecture...")
    
    logger.info("Starting SA Agent - Extracting requirements from TOR...")
    logger.info(f"TOR length: {len(tor_text)} characters")
    
    logger.info("Building prompt template...")
    logger.info("Initializing LLM connection...")
    
    print("  ⏳ Generating Technical Specification...")
    logger.info("Sending request to LLM (this may take 1-3 minutes)...")
    
    try:
        architecture_spec = chain.invoke({"tor_text": tor_text})
        logger.info("✅ LLM response received successfully")
        logger.info(f"Generated specification length: {len(architecture_spec)} characters")
    except Exception as e:
        logger.error(f"❌ LLM invocation failed: {str(e)}")
        raise
    
    print("  ✅ Architecture design complete!")
    
    return architecture_spec
