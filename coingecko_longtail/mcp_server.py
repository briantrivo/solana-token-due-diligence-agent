"""MCP server wrapper (stdio JSON-RPC, zero third-party dependencies).

Exposes the due-diligence agent as MCP tools so any MCP-capable agent
(Claude, Cursor, ...) can call it — the agent is both the product and a
tool other agents can use.

Tools: due_diligence, compare_tokens, scan_new_pools, server_info
"""
from __future__ import annotations

import json
import sys

from .agent import DueDiligenceAgent
from .report import render_markdown

TOOLS = [
    {"name": "due_diligence",
     "description": "Run a full Solana token due-diligence report (CoinGecko market + onchain pools + Solana mint/holder checks) with a scored risk verdict and cited evidence. Input: coin id, symbol, or mint address.",
     "inputSchema": {"type": "object", "properties": {
         "token": {"type": "string"}, "days": {"type": "integer", "default": 30}},
         "required": ["token"]}},
    {"name": "compare_tokens",
     "description": "Run due diligence on several tokens and return their risk scores side by side.",
     "inputSchema": {"type": "object", "properties": {
         "tokens": {"type": "array", "items": {"type": "string"}}}, "required": ["tokens"]}},
    {"name": "scan_new_pools",
     "description": "Screen the newest Solana DEX pools and run due diligence on their base tokens.",
     "inputSchema": {"type": "object", "properties": {
         "limit": {"type": "integer", "default": 3}}}},
    {"name": "server_info",
     "description": "Describe this MCP server, its data sources and scoring model.",
     "inputSchema": {"type": "object", "properties": {}}},
]


class MCPServer:
    def __init__(self):
        self.agent = DueDiligenceAgent()

    def call_tool(self, name: str, args: dict) -> str:
        if name == "due_diligence":
            report = self.agent.analyze(args["token"], days=int(args.get("days", 30)))
            return render_markdown(report)
        if name == "compare_tokens":
            rows = []
            for r in self.agent.compare(args["tokens"]):
                a = r["assessment"]
                rows.append({"token": r["query"], "name": r["resolved"].get("name"),
                             "risk_score": a["risk_score"], "verdict": a["verdict"],
                             "flags": a["flags"]})
            return json.dumps(rows, indent=2)
        if name == "scan_new_pools":
            out = []
            for e in self.agent.scan_new_pools(limit=int(args.get("limit", 3))):
                rep = e.get("report") or {}
                out.append({"pool": e.get("pool"), "reserve_usd": e.get("reserve_usd"),
                            "base_mint": e.get("base_mint"),
                            "risk_score": (rep.get("assessment") or {}).get("risk_score"),
                            "verdict": (rep.get("assessment") or {}).get("verdict"),
                            "error": e.get("error")})
            return json.dumps(out, indent=2, default=str)
        if name == "server_info":
            return json.dumps({
                "server": "solana-token-due-diligence", "version": "1.0.0",
                "data_sources": ["CoinGecko API (coins, market_chart, onchain pools/tokens, categories)",
                                 "Solana mainnet JSON-RPC (mint authority, largest accounts)"],
                "scoring": "Transparent rule-based 0-100 risk score; every point cites a data point. "
                           "Missing data is reported as a gap, never guessed.",
                "tools": [t["name"] for t in TOOLS]}, indent=2)
        raise ValueError(f"Unknown tool: {name}")

    def handle(self, msg: dict) -> dict | None:
        method = msg.get("method")
        mid = msg.get("id")
        if method == "initialize":
            return {"jsonrpc": "2.0", "id": mid, "result": {
                "protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                "serverInfo": {"name": "solana-token-due-diligence", "version": "1.0.0"}}}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
        if method == "tools/call":
            params = msg.get("params") or {}
            try:
                text = self.call_tool(params.get("name"), params.get("arguments") or {})
                return {"jsonrpc": "2.0", "id": mid,
                        "result": {"content": [{"type": "text", "text": text}], "isError": False}}
            except Exception as e:
                return {"jsonrpc": "2.0", "id": mid,
                        "result": {"content": [{"type": "text", "text": f"Error: {e}"}], "isError": True}}
        if method and method.startswith("notifications/"):
            return None
        return {"jsonrpc": "2.0", "id": mid,
                "error": {"code": -32601, "message": f"Method not found: {method}"}}

    def serve(self):
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            resp = self.handle(msg)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()


if __name__ == "__main__":
    MCPServer().serve()
