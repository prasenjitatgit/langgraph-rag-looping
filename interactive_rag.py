"""Interactive console for RAG (LangGraph workflow with reflect-and-retry)."""

import asyncio
import sys
import traceback
from src.rag.chroma_client import ChromaRAGClient
from src.workflows.rag_workflow import RAGWorkflow


class InteractiveRAG:
    def __init__(self):
        self.rag_client = ChromaRAGClient()
        self.workflow = RAGWorkflow(rag_client=self.rag_client)

    def print_help(self):
        print("\nCommands: /help /context /stats /clear /quit (or /q, /exit)")
        print("Type a question to get an answer.\n")

    async def show_stats(self):
        try:
            results = self.rag_client.query("test", n_results=1)
            if results:
                print(f"\nKnowledge base: {len(results)} result(s) for sample query.")
            else:
                print("\nKnowledge base is empty. Run: python setup_knowledge_base.py")
        except Exception as e:
            print(f"\nCould not check knowledge base: {e}")

    async def process_query(self, query: str, show_context: bool = False):
        if not query.strip():
            return
        try:
            result = await self.workflow.arun(query)
            retrieved_count = len(result.get("retrieved_context", []))
            print(f"\n[{retrieved_count} doc(s)]")
            if show_context and retrieved_count > 0:
                for i, doc in enumerate(result["retrieved_context"][:3], 1):
                    content = doc.get("content", "")
                    preview = content[:150] + "..." if len(content) > 150 else content
                    print(f"  {i}. {preview}")
            response = result.get("response", "No response generated")
            print(f"\n{response}\n")
            self.last_result = result
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()

    async def run(self):
        print("\nRAG console. /help for commands, /quit to exit.\n")
        self.last_result = None
        try:
            while True:
                try:
                    user_input = input("You: ").strip()
                    if not user_input:
                        continue
                    if user_input.lower() in ["/quit", "/q", "/exit"]:
                        print("\nExiting. Goodbye.\n")
                        return
                    if user_input.lower() in ["/help", "/h"]:
                        self.print_help()
                        continue
                    if user_input.lower() in ["/context", "/c"]:
                        if self.last_result:
                            for i, doc in enumerate(self.last_result.get("retrieved_context", []), 1):
                                content = doc.get("content", "")
                                print(f"\n[{i}] {content}")
                                if doc.get("metadata"):
                                    print(f"    {doc['metadata']}")
                        else:
                            print("\nNo previous query.")
                        continue
                    if user_input.lower() in ["/stats", "/s"]:
                        await self.show_stats()
                        continue
                    if user_input.lower() == "/clear":
                        import os
                        os.system("clear" if os.name != "nt" else "cls")
                        continue
                    show_context = user_input.startswith("/verbose") or user_input.startswith("/v")
                    q = user_input.replace("/verbose", "").replace("/v", "").strip()
                    await self.process_query(q, show_context=show_context)
                except KeyboardInterrupt:
                    print("\nExiting. Goodbye.\n")
                    return
                except EOFError:
                    print("\nExiting. Goodbye.\n")
                    return
                except Exception as e:
                    print(f"\nError: {e}")
                    import traceback
                    traceback.print_exc()
        except Exception as e:
            print(f"\nFatal error: {e}")
            import traceback
            traceback.print_exc()


async def main():
    try:
        app = InteractiveRAG()
        await app.run()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Failed to start: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
