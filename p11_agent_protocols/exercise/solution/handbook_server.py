"""larkspur-handbook: the course retriever as an MCP server, served over stdio.

    uv run python handbook_server.py      # normally started by the exercise notebook's MCP client

The retriever is the course baseline: RecursiveCharacterTextSplitter (500 characters, 50 overlap) and
TF-IDF top-k from src/lab_kit.py, over ../data/larkspur/handbook. It runs offline and needs no keys.

Started with --fixed-k, the tool has no k argument and always returns 4 passages, so the client's
model cannot choose how many. If the client sets STARTS_LOG to a file path, the server appends one
line to it each time a process starts, so the notebook can count server starts.
"""
import os
import sys
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from mcp.server.fastmcp import FastMCP

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str((HERE / "../../../src").resolve()))
from lab_kit import load_handbook, tfidf_retriever  # noqa: E402

if os.environ.get("STARTS_LOG"):
    with open(os.environ["STARTS_LOG"], "a") as f:
        f.write(f"{os.getpid()}\n")

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
CHUNKS = [
    {"source": page["source"], "text": chunk}
    for page in load_handbook(HERE / "../data/larkspur/handbook")
    for chunk in splitter.split_text(page["text"])
]
SOURCE = {c["text"]: c["source"] for c in CHUNKS}
search = tfidf_retriever([c["text"] for c in CHUNKS], k=8)

mcp = FastMCP("larkspur-handbook")


def passages(query: str, k: int) -> list[dict]:
    return [{"source": SOURCE[t], "text": t} for t in search(query)[: max(1, min(k, 8))]]


if "--fixed-k" in sys.argv:
    @mcp.tool()
    def search_handbook(query: str) -> list[dict]:
        """Search the Larkspur Cloud customer handbook. Returns the top 4 passages, best first, each with its source file."""
        return passages(query, 4)
else:
    @mcp.tool()
    def search_handbook(query: str, k: int = 4) -> list[dict]:
        """Search the Larkspur Cloud customer handbook. Returns the top k passages (at most 8), best first, each with its source file."""
        return passages(query, k)


if __name__ == "__main__":
    mcp.run(transport="stdio")
