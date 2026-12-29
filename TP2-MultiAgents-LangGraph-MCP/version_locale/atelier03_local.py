"""Atelier 03 - Systeme multi-agents LangGraph + MCP, 100 % local.

LLM : Ollama (local, defaut) ou Groq (cloud) via la variable LLM_PROVIDER.
Usage :
    python atelier03_local.py --scenario 3
    python atelier03_local.py --question "Quel est le CA global ?"
    python atelier03_local.py --scenario 2 --auto-approve
"""
import argparse
import asyncio
import os
import sys
from pathlib import Path
from typing import Literal, TypedDict
from uuid import uuid4

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent

# ----------------------------------------------------------------- LLM ----
PROVIDER = os.environ.get("LLM_PROVIDER", "ollama").lower()
MODEL = os.environ.get("LLM_MODEL", "qwen2.5:7b" if PROVIDER == "ollama" else "")


def build_llm():
    if PROVIDER == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=MODEL,
            temperature=0,
            base_url=os.environ.get("OLLAMA_HOST", "http://localhost:11434"),
        )
    if PROVIDER == "groq":
        from langchain_groq import ChatGroq

        if not MODEL:
            sys.exit("Definissez LLM_MODEL (ex: llama-3.3-70b-versatile).")
        return ChatGroq(model=MODEL, temperature=0)
    sys.exit(f"LLM_PROVIDER inconnu : {PROVIDER}")


llm = build_llm()

# ---------------------------------------------------------- Etat parent ----
class TeamState(TypedDict):
    question: str
    task: str
    data_report: str
    business_report: str
    quality_report: str
    data_evidence: list[str]
    quality_evidence: list[str]
    completed: list[str]
    route: list[str]
    steps: int
    final_report: str
    approved: bool
    status: str


def initial_state(question: str) -> TeamState:
    return {
        "question": question, "task": "", "data_report": "",
        "business_report": "", "quality_report": "", "data_evidence": [],
        "quality_evidence": [], "completed": [], "route": [], "steps": 0,
        "final_report": "", "approved": False, "status": "en_cours",
    }


def message_text(message) -> str:
    c = message.content
    return c if isinstance(c, str) else str(c)


# ---------------------------------------------------------- Agents --------
def creer_agent(instructions, tools):
    model = llm.bind_tools(tools) if tools else llm

    async def agent_node(state: MessagesState):
        msgs = [SystemMessage(content=instructions)] + state["messages"]
        return {"messages": [await model.ainvoke(msgs)]}

    b = StateGraph(MessagesState)
    b.add_node("agent", agent_node)
    b.add_edge(START, "agent")
    if tools:
        b.add_node("tools", ToolNode(tools))
        b.add_conditional_edges("agent", tools_condition,
                                {"tools": "tools", "__end__": END})
        b.add_edge("tools", "agent")
    else:
        b.add_edge("agent", END)
    return b.compile()


async def executer_agent(agent, prompt):
    result = await agent.ainvoke(
        {"messages": [HumanMessage(content=prompt)]},
        config={"recursion_limit": 15},
    )
    rapport = message_text(result["messages"][-1])
    preuves = [message_text(m) for m in result["messages"]
               if isinstance(m, ToolMessage)]
    return rapport, preuves


DATA_INSTR = """Tu es un Data Analyst specialise dans les donnees commerciales.
Utilise les outils MCP pour calculer les indicateurs demandes.
Ne fabrique aucune valeur. Distingue les quantites et le CA.
Presente les montants en MAD. Signale les donnees indisponibles.
Retourne des observations factuelles, sans recommandations strategiques."""

BUSINESS_INSTR = """Tu es un Business Analyst.
Interprete les resultats commerciaux transmis par le Data Agent.
Propose des recommandations concretes, justifiees par les informations disponibles.
Distingue les faits et les hypotheses. N'invente pas de chiffres.
Ne garantis pas les performances futures."""

QUALITY_INSTR = """Tu es un agent de controle qualite.
Verifie les valeurs importantes annoncees dans les rapports commerciaux.
Utilise verifier_indicateur via MCP.
Indique les valeurs annoncees, les references et leur validite.
Signale les chiffres non controles.
Ne declare jamais une valeur valide sans l'avoir controlee avec un outil.
Identifie les contradictions et recommandations non justifiees."""


# ------------------------------------------------------- Superviseur -------
class Decision(BaseModel):
    next: Literal["data_agent", "business_agent", "quality_agent", "synthese"]
    task: str = Field(description="Mission du prochain agent")


router_llm = llm.with_structured_output(Decision)


async def supervisor(state: TeamState) -> Command[
    Literal["data_agent", "business_agent", "quality_agent", "synthese"]
]:
    done = state["completed"]
    if "data_agent" not in done:
        allowed = ["data_agent"]
    elif "quality_agent" in done:
        allowed = ["synthese"]
    elif "business_agent" in done:
        allowed = ["quality_agent"]
    else:
        allowed = ["business_agent", "quality_agent"]

    if len(allowed) == 1:
        destination, task = allowed[0], state["question"]
    else:
        prompt = f"""Tu es le superviseur d'un systeme multi-agents commercial.
Agents disponibles :
data_agent : analyse des ventes.
business_agent : recommandations.
quality_agent : verification.
synthese : rapport final.

Question utilisateur : {state["question"]}
Agents deja executes : {done}
Rapport de donnees : {state["data_report"]}
Destinations autorisees : {allowed}

Si la demande necessite des conseils, choisis business_agent si disponible.
Pour une demande factuelle, choisis quality_agent.
Formule une mission precise."""
        decision = await router_llm.ainvoke(prompt)
        destination, task = decision.next, decision.task
        if destination not in allowed:  # garde-fou deterministe
            destination, task = allowed[0], state["question"]

    print(f"Supervisor -> {destination}")
    return Command(
        update={"task": task, "steps": state["steps"] + 1,
                "route": state["route"] + [destination]},
        goto=destination,
    )


# ------------------------------------------------- Noeuds d'adaptation ----
def make_nodes(data_agent, business_agent, quality_agent):
    async def data_node(state: TeamState):
        prompt = f"""Question :
{state["question"]}

Mission :
{state["task"]}

Calcule les indicateurs necessaires avec les outils MCP."""
        rapport, preuves = await executer_agent(data_agent, prompt)
        return {"data_report": rapport, "data_evidence": preuves,
                "completed": state["completed"] + ["data_agent"]}

    async def business_node(state: TeamState):
        prompt = f"""Question :
{state["question"]}

Mission :
{state["task"]}

Analyse commerciale :
{state["data_report"]}

Resultats MCP :
{state["data_evidence"]}

Propose des recommandations justifiees."""
        rapport, _ = await executer_agent(business_agent, prompt)
        return {"business_report": rapport,
                "completed": state["completed"] + ["business_agent"]}

    async def quality_node(state: TeamState):
        prompt = f"""Question :
{state["question"]}

Rapport commercial :
{state["data_report"]}

Resultats MCP :
{state["data_evidence"]}

Recommandations :
{state["business_report"]}

Verifie les valeurs importantes.
Signale les contradictions et les valeurs non controlees."""
        rapport, preuves = await executer_agent(quality_agent, prompt)
        return {"quality_report": rapport, "quality_evidence": preuves,
                "completed": state["completed"] + ["quality_agent"]}

    return data_node, business_node, quality_node


async def synthese(state: TeamState):
    prompt = f"""Produis un rapport commercial en francais.

Question :
{state["question"]}

Analyse :
{state["data_report"]}

Resultats MCP :
{state["data_evidence"]}

Recommandations :
{state["business_report"]}

Verification :
{state["quality_report"]}

Preuves de verification :
{state["quality_evidence"]}

Structure :
1. Resume executif.
2. Indicateurs commerciaux.
3. Analyse des performances.
4. Recommandations si demandees.
5. Resultats des controles.
6. Limites de l'analyse.

Respecte les valeurs obtenues via MCP.
Signale toute contradiction.
Ne presente pas comme valide une valeur qui n'a pas ete controlee.
N'invente aucune donnee."""
    response = await llm.ainvoke(prompt)
    return {"final_report": message_text(response), "status": "a_valider"}


def validation_humaine(state: TeamState):
    decision = interrupt({
        "action": "Valider le rapport",
        "rapport": state["final_report"],
        "controle": state["quality_report"],
        "preuves": state["quality_evidence"],
    })
    return {"approved": decision is True}


def finalisation(state: TeamState):
    return {"status": "approuve" if state["approved"] else "rejete"}


# ------------------------------------------------------- Assemblage -------
async def build_team():
    client = MultiServerMCPClient({
        "sales": {
            "command": sys.executable,
            "args": [str(HERE / "sales_mcp_server.py")],
            "transport": "stdio",
        }
    })
    tools = {t.name: t for t in await client.get_tools()}
    print("Outils MCP :", list(tools))

    data_agent = creer_agent(DATA_INSTR, [
        tools["indicateurs_globaux"], tools["analyser_ville"],
        tools["classement"], tools["contribution_ville"],
    ])
    business_agent = creer_agent(BUSINESS_INSTR, [])
    quality_agent = creer_agent(QUALITY_INSTR, [tools["verifier_indicateur"]])
    data_node, business_node, quality_node = make_nodes(
        data_agent, business_agent, quality_agent)

    b = StateGraph(TeamState)
    b.add_node("supervisor", supervisor)
    b.add_node("data_agent", data_node)
    b.add_node("business_agent", business_node)
    b.add_node("quality_agent", quality_node)
    b.add_node("synthese", synthese)
    b.add_node("validation", validation_humaine)
    b.add_node("finalisation", finalisation)
    b.add_edge(START, "supervisor")
    b.add_edge("data_agent", "supervisor")
    b.add_edge("business_agent", "supervisor")
    b.add_edge("quality_agent", "supervisor")
    b.add_edge("synthese", "validation")
    b.add_edge("validation", "finalisation")
    b.add_edge("finalisation", END)
    return b.compile(checkpointer=InMemorySaver())


SCENARIOS = {
    1: "Quel est le chiffre d'affaires global ?",
    2: "Compare Casablanca et Rabat. Propose trois recommandations pour ameliorer les performances.",
    3: "Un responsable affirme que le chiffre d'affaires global est de 500000 MAD. Verifie cette affirmation.",
    4: "Analyse les ventes de Paris.",
    5: """Analyse les performances commerciales.
Calcule le chiffre d'affaires global.
Compare Casablanca et Rabat.
Identifie le produit le plus vendu.
Propose trois recommandations commerciales.
Verifie les indicateurs annonces.""",
}


async def run(question: str, auto_approve: bool | None):
    team = await build_team()
    config = {"configurable": {"thread_id": str(uuid4())}, "recursion_limit": 25}

    async for event in team.astream(initial_state(question), config=config,
                                    stream_mode="updates"):
        for node, update in event.items():
            if node == "__interrupt__":
                continue
            print(f"\n{'=' * 40}\nNOEUD : {node}\n{'=' * 40}")
            print(update)

    snap = await team.aget_state(config)
    print("\nProchains noeuds :", snap.next)
    print("\nRAPPORT COMMERCIAL\n", snap.values["final_report"])
    print("\nVERIFICATION\n", snap.values["quality_report"])
    print("\nAGENTS EXECUTES :", snap.values["completed"])

    if auto_approve is None:
        approved = input("\nApprouver le rapport ? (oui/non) : ").strip().lower() == "oui"
    else:
        approved = auto_approve
    result = await team.ainvoke(Command(resume=approved), config=config)
    print("\nStatut :", result["status"])
    print("Routage :", result["route"], "| decisions :", result["steps"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--question")
    ap.add_argument("--scenario", type=int, choices=SCENARIOS)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--auto-approve", dest="approve", action="store_const", const=True)
    g.add_argument("--auto-reject", dest="approve", action="store_const", const=False)
    ap.set_defaults(approve=None)
    a = ap.parse_args()
    q = a.question or SCENARIOS.get(a.scenario) or SCENARIOS[5]
    asyncio.run(run(q, a.approve))


if __name__ == "__main__":
    main()
