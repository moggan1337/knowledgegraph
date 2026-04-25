# KnowledgeGraph

A personal knowledge graph API that allows you to create entities, define relationships, and query your knowledge base.

## About

KnowledgeGraph provides a graph-based storage system for personal knowledge management. Create entities (people, concepts, projects), connect them with relationships, and query your interconnected data.

## Features

- **Entity Management**: Create, read, delete entities with custom properties
- **Entity Types**: Support for Person, Concept, Project, Document, Event, Location, Organization
- **Relationships**: Define typed connections between entities
- **Graph Traversal**: Query entities by type or relationship patterns
- **In-Memory Storage**: Fast, lightweight graph implementation
- **RESTful API**: Complete CRUD operations via HTTP

## Install

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Start the server

```bash
python -m uvicorn src.main:app --reload --port 8001
```

### API Examples

#### Create an Entity
```bash
curl -X POST http://localhost:8001/entities \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Doe",
    "entity_type": "person",
    "properties": {"role": "Manager"}
  }'
```

#### List All Entities
```bash
curl http://localhost:8001/entities
```

#### Create a Relationship
```bash
curl -X POST http://localhost:8001/relationships \
  -H "Content-Type: application/json" \
  -d '{
    "source_id": "<entity1-id>",
    "target_id": "<entity2-id>",
    "relationship_type": "knows"
  }'
```

#### Query by Type
```bash
curl "http://localhost:8001/query?entity_type=person"
```

### API Documentation

Visit http://localhost:8001/docs for Swagger UI.

## Project Structure

```
knowledgegraph/
├── src/
│   └── main.py          # Application with graph logic
├── requirements.txt
├── README.md
└── CLAUDE.md
```
