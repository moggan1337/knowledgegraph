"""
KnowledgeGraph - Personal Knowledge Graph
Build and query a graph-based knowledge base with entities and relationships.
"""
import os
import uuid
from datetime import datetime
from typing import Optional, Literal
from enum import Enum
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="KnowledgeGraph", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EntityType(str, Enum):
    PERSON = "person"
    CONCEPT = "concept"
    PROJECT = "project"
    DOCUMENT = "document"
    EVENT = "event"
    LOCATION = "location"
    ORGANIZATION = "organization"


class RelationshipType(str, Enum):
    KNOWS = "knows"
    WORKS_ON = "works_on"
    RELATED_TO = "related_to"
    PART_OF = "part_of"
    LOCATED_AT = "located_at"
    CREATED = "created"
    REFERENCES = "references"


class Entity(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    entity_type: EntityType
    properties: dict = Field(default_factory=dict)
    created_at: str = Field(default_factory=datetime.utcnow().isoformat)
    updated_at: str = Field(default_factory=datetime.utcnow().isoformat)


class Relationship(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_id: str
    target_id: str
    relationship_type: RelationshipType
    properties: dict = Field(default_factory=dict)
    created_at: str = Field(default_factory=datetime.utcnow().isoformat)


class KnowledgeGraph:
    """In-memory knowledge graph store."""
    
    def __init__(self):
        self.entities: dict[str, Entity] = {}
        self.relationships: dict[str, Relationship] = {}
    
    def add_entity(self, entity: Entity) -> Entity:
        self.entities[entity.id] = entity
        return entity
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        return self.entities.get(entity_id)
    
    def list_entities(self, entity_type: Optional[EntityType] = None) -> list[Entity]:
        entities = list(self.entities.values())
        if entity_type:
            entities = [e for e in entities if e.entity_type == entity_type]
        return sorted(entities, key=lambda x: x.name)
    
    def delete_entity(self, entity_id: str) -> bool:
        if entity_id not in self.entities:
            return False
        del self.entities[entity_id]
        # Remove related relationships
        self.relationships = {
            k: v for k, v in self.relationships.items()
            if v.source_id != entity_id and v.target_id != entity_id
        }
        return True
    
    def add_relationship(self, relationship: Relationship) -> Relationship:
        if relationship.source_id not in self.entities:
            raise ValueError(f"Source entity {relationship.source_id} not found")
        if relationship.target_id not in self.entities:
            raise ValueError(f"Target entity {relationship.target_id} not found")
        self.relationships[relationship.id] = relationship
        return relationship
    
    def get_relationships(self, entity_id: str) -> list[Relationship]:
        return [
            r for r in self.relationships.values()
            if r.source_id == entity_id or r.target_id == entity_id
        ]
    
    def query(self, entity_type: Optional[EntityType] = None,
              relationship_type: Optional[RelationshipType] = None) -> dict:
        entities = self.list_entities(entity_type)
        
        if relationship_type:
            relevant_rels = [r for r in self.relationships.values()
                           if r.relationship_type == relationship_type]
            entity_ids = set()
            for r in relevant_rels:
                entity_ids.add(r.source_id)
                entity_ids.add(r.target_id)
            entities = [e for e in entities if e.id in entity_ids]
        
        return {
            "entities": entities,
            "total": len(entities)
        }


# Global knowledge graph instance
kg = KnowledgeGraph()


# Initialize with sample data
def init_sample_data():
    alice = kg.add_entity(Entity(
        name="Alice Johnson",
        entity_type=EntityType.PERSON,
        properties={"role": "Engineer", "email": "alice@example.com"}
    ))
    
    bob = kg.add_entity(Entity(
        name="Bob Smith",
        entity_type=EntityType.PERSON,
        properties={"role": "Designer", "email": "bob@example.com"}
    ))
    
    project = kg.add_entity(Entity(
        name="Project Phoenix",
        entity_type=EntityType.PROJECT,
        properties={"status": "active", "deadline": "2024-12-31"}
    ))
    
    ai = kg.add_entity(Entity(
        name="Artificial Intelligence",
        entity_type=EntityType.CONCEPT,
        properties={"field": "Computer Science"}
    ))
    
    kg.add_relationship(Relationship(
        source_id=alice.id, target_id=bob.id,
        relationship_type=RelationshipType.KNOWS
    ))
    
    kg.add_relationship(Relationship(
        source_id=alice.id, target_id=project.id,
        relationship_type=RelationshipType.WORKS_ON
    ))
    
    kg.add_relationship(Relationship(
        source_id=project.id, target_id=ai.id,
        relationship_type=RelationshipType.RELATED_TO
    ))


init_sample_data()


@app.get("/")
async def root():
    return {"message": "KnowledgeGraph API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy", "entities": len(kg.entities), "relationships": len(kg.relationships)}


# Entity endpoints
@app.post("/entities", response_model=Entity)
async def create_entity(entity: Entity):
    return kg.add_entity(entity)


@app.get("/entities", response_model=list[Entity])
async def list_entities(entity_type: Optional[EntityType] = None):
    return kg.list_entities(entity_type)


@app.get("/entities/{entity_id}", response_model=Entity)
async def get_entity(entity_id: str):
    entity = kg.get_entity(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity


@app.delete("/entities/{entity_id}")
async def delete_entity(entity_id: str):
    if not kg.delete_entity(entity_id):
        raise HTTPException(status_code=404, detail="Entity not found")
    return {"message": "Entity deleted"}


# Relationship endpoints
@app.post("/relationships", response_model=Relationship)
async def create_relationship(relationship: Relationship):
    try:
        return kg.add_relationship(relationship)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/entities/{entity_id}/relationships", response_model=list[Relationship])
async def get_entity_relationships(entity_id: str):
    if entity_id not in kg.entities:
        raise HTTPException(status_code=404, detail="Entity not found")
    return kg.get_relationships(entity_id)


# Query endpoint
@app.get("/query")
async def query_knowledge_graph(
    entity_type: Optional[EntityType] = None,
    relationship_type: Optional[RelationshipType] = None
):
    return kg.query(entity_type, relationship_type)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)
