#!/usr/bin/env python3
"""
Mark42 - Document Ingestion Script
Scans a folder of .md / .txt files and ingests them into ChromaDB via the API.

Usage:
    python ingest_docs.py --docs-dir ../docs --api-url http://localhost:8000
    python ingest_docs.py --file ../docs/kubernetes-guide.md --doc-type kubernetes
"""

import argparse
import os
import sys
import json
import httpx
from pathlib import Path

def detect_doc_type(filename: str) -> str:
    """Infer doc_type from filename."""
    name = filename.lower()
    if "kubernetes" in name or "k8s" in name or "kubectl" in name:
        return "kubernetes"
    if "docker" in name or "compose" in name or "container" in name:
        return "docker"
    if "aws" in name or "ec2" in name or "s3" in name:
        return "aws"
    if "terraform" in name or "tf" in name:
        return "terraform"
    if "github" in name or "ci" in name or "cd" in name or "pipeline" in name:
        return "cicd"
    return "general"

def ingest_file(api_url: str, filepath: Path, doc_type: str = None) -> dict:
    """POST a file to the /api/ingest endpoint."""
    content = filepath.read_text(encoding="utf-8")
    title = filepath.stem.replace("-", " ").replace("_", " ").title()
    dtype = doc_type or detect_doc_type(filepath.name)

    payload = {
        "content": content,
        "title": title,
        "doc_type": dtype,
        "tags": [dtype, "devops"],
    }

    resp = httpx.post(f"{api_url}/api/ingest", json=payload, timeout=60.0)
    resp.raise_for_status()
    return resp.json()

def ingest_folder(api_url: str, folder: Path) -> None:
    """Ingest all .md and .txt files in a folder."""
    files = list(folder.glob("*.md")) + list(folder.glob("*.txt"))
    if not files:
        print(f"⚠️  No .md or .txt files found in {folder}")
        return

    print(f"📂 Found {len(files)} file(s) in {folder}")
    print(f"🔗 API: {api_url}\n")

    success, failed = 0, 0
    for f in files:
        try:
            result = ingest_file(api_url, f)
            print(f"  ✅ {f.name:40s} → {result['chunks_created']:3d} chunks  [id: {result['id'][:8]}...]")
            success += 1
        except Exception as e:
            print(f"  ❌ {f.name:40s} → FAILED: {e}")
            failed += 1

    print(f"\n{'─'*60}")
    print(f"Ingestion complete: {success} succeeded, {failed} failed")

def check_health(api_url: str) -> bool:
    try:
        resp = httpx.get(f"{api_url}/health", timeout=10.0)
        data = resp.json()
        print(f"✅ API health: {data['status']}")
        print(f"   Ollama: {data['services']['ollama']}")
        print(f"   ChromaDB: {data['services']['chromadb']}")
        return True
    except Exception as e:
        print(f"❌ Cannot reach API at {api_url}: {e}")
        return False

def list_documents(api_url: str) -> None:
    resp = httpx.get(f"{api_url}/api/documents", timeout=10.0)
    data = resp.json()
    docs = data.get("documents", [])
    print(f"\n📚 Ingested documents ({data.get('total', 0)} total):")
    for doc in docs:
        tags = ", ".join(doc.get("tags", []))
        print(f"  [{doc['doc_type']:12s}] {doc['title']:40s}  {doc['total_chunks']:3d} chunks  tags: {tags}")

def main():
    parser = argparse.ArgumentParser(description="Mark42 Document Ingestion Tool")
    parser.add_argument("--api-url",  default="http://localhost:8000", help="Backend API URL")
    parser.add_argument("--docs-dir", type=Path, default=None, help="Folder of docs to ingest")
    parser.add_argument("--file",     type=Path, default=None, help="Single file to ingest")
    parser.add_argument("--doc-type", default=None, help="Override doc type")
    parser.add_argument("--list",     action="store_true", help="List ingested documents")
    parser.add_argument("--no-health", action="store_true", help="Skip health check")
    args = parser.parse_args()

    if not args.no_health:
        print("─── Mark42 Ingestion Tool ───────────────────────────────\n")
        if not check_health(args.api_url):
            sys.exit(1)
        print()

    if args.list:
        list_documents(args.api_url)
        return

    if args.file:
        if not args.file.exists():
            print(f"❌ File not found: {args.file}")
            sys.exit(1)
        result = ingest_file(args.api_url, args.file, args.doc_type)
        print(json.dumps(result, indent=2))
    elif args.docs_dir:
        if not args.docs_dir.exists():
            print(f"❌ Folder not found: {args.docs_dir}")
            sys.exit(1)
        ingest_folder(args.api_url, args.docs_dir)
    else:
        # Default: ingest ../docs relative to this script
        default_dir = Path(__file__).parent.parent / "docs"
        if default_dir.exists():
            ingest_folder(args.api_url, default_dir)
        else:
            parser.print_help()

if __name__ == "__main__":
    main()
