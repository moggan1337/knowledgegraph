# KnowledgeGraph - Claude Code Instructions

## Project Overview
KnowledgeGraph is a graph-based knowledge base API supporting entities and typed relationships.

## Architecture
- FastAPI application with in-memory graph store
- Entity and Relationship Pydantic models
- KnowledgeGraph class manages all graph operations
- Sample data auto-initialized on startup

## Key Files
- `src/main.py` - Application, models, and business logic
- `requirements.txt` - Dependencies

## Commands
```bash
# Run server on port 8001
python -m uvicorn src.main:app --reload --port 8001

# Type check
mypy src/
```

## Data Model
- **Entity**: id, name, entity_type (enum), properties (dict), timestamps
- **Relationship**: id, source_id, target_id, relationship_type (enum), properties

## Entity Types
Person, Concept, Project, Document, Event, Location, Organization

## Relationship Types
knows, works_on, related_to, part_of, located_at, created, references
