"""This module contains the tools for the Neo4j (Cypher) database."""

import asyncio
from typing import Any, Dict, List
from langchain.tools import StructuredTool
from app.schemas.tool import CypherToolInput
from neo4j import AsyncGraphDatabase
from app.core.config import settings
from langchain.tools import StructuredTool
from app.schemas.tool import CypherToolInput

class CypherTool:
    """A tool for executing Cypher queries and database operations on Neo4j."""

    @classmethod
    def get_db_connection(cls):
        """Get a Neo4j database connection."""
        return AsyncGraphDatabase.driver(settings.NEO4J_URI, auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD))

    @classmethod
    async def close_db_connection(cls, driver):
        """Close a Neo4j database connection."""
        await driver.close()

    @classmethod
    async def get_graph_schema(cls):
        """Retrieve the schema information for the Neo4j database (labels and relationship types)."""
        driver = cls.get_db_connection()
        async with driver.session() as session:
            labels = await session.run("CALL db.labels()")
            rel_types = await session.run("CALL db.relationshipTypes()")
            label_list = [record["label"] for record in await labels.to_list()]
            rel_type_list = [record["relationshipType"] for record in await rel_types.to_list()]
        await cls.close_db_connection(driver)
        return {"labels": label_list, "relationship_types": rel_type_list}

    @classmethod
    def _format_graph_schema(cls, schema: Dict[str, Any]) -> str:
        """Format graph schema as a concise markdown representation."""
        markdown = "### Node Labels\n"
        for label in schema.get("labels", []):
            markdown += f"- {label}\n"
        markdown += "\n### Relationship Types\n"
        for rel in schema.get("relationship_types", []):
            markdown += f"- {rel}\n"
        return markdown

    @classmethod
    async def execute_query(cls, query: str) -> str:
        """Execute a Cypher query and return the results."""
        if not query.strip().lower().startswith("match") and not query.strip().lower().startswith("call"):
            return "Error: Only MATCH or CALL queries are supported"
        driver = cls.get_db_connection()
        try:
            async with driver.session() as session:
                result = await session.run(query)
                records = await result.to_list()
                formatted_result = [str(record.data()) for record in records]
                if len(formatted_result) > 20:
                    formatted_result.append(f"The result is too long; truncated to 20 rows from a total of {len(formatted_result)} rows.")
                    return "\n".join(formatted_result[:20])
                return "\n".join(formatted_result)
        except Exception as e:
            schema = await cls.get_graph_schema()
            return f"""
            GRAPH SCHEMA:\n{schema}\n\n#Error: {e}
            """
        finally:
            await cls.close_db_connection(driver)

    @classmethod
    def tool(cls) -> StructuredTool:
        """Create a structured tool for executing Cypher queries."""
        def run_async_query(query: str) -> List[str] | str:
            try:
                return asyncio.run(cls.execute_query(query))
            except Exception as e:
                return f"Error executing query: {str(e)}"
        schema = asyncio.run(cls.get_graph_schema())
        return StructuredTool.from_function(
            func=run_async_query,
            name="execute_cypher_query",
            description="Powerful Cypher query execution tool for advanced graph data retrieval and analysis. Use this to perform complex graph operations such as: "
            "- Pattern matching and traversals "
            "- Aggregating and filtering node/relationship data "
            "- Retrieving specific subgraphs or properties "
            f"\n Graph schema:\nNEO4J CYPHER SYNTAX:\n{schema}",
            args_schema=CypherToolInput,
            handle_tool_error=True,
        )

    @classmethod
    def get_graph_schema_markdown(cls) -> str:
        """Get graph schema as concise markdown."""
        schema = asyncio.run(cls.get_graph_schema())
        return cls._format_graph_schema(schema)
