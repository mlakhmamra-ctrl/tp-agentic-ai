from pathlib import Path
from typing import Literal
import math
import pandas as pd

try:  # mcp < 2 (version de l'atelier)
    from mcp.server.fastmcp import FastMCP
except ModuleNotFoundError:  # mcp >= 2
    from mcp.server.mcpserver import MCPServer as FastMCP

mcp = FastMCP("SalesAnalytics")

df = pd.read_csv(Path(__file__).resolve().parent / "ventes.csv")
df["ca"] = df["quantite"] * df["prix"]


@mcp.tool()
def indicateurs_globaux() -> dict:
    """Retourne le chiffre d'affaires et la quantite totale vendue."""
    return {
        "chiffre_affaires": float(df["ca"].sum()),
        "quantite": int(df["quantite"].sum()),
        "devise": "MAD",
    }


@mcp.tool()
def analyser_ville(ville: str) -> dict:
    """Analyse les ventes d'une ville."""
    data = df[df["ville"].str.lower() == ville.strip().lower()]
    if data.empty:
        return {"erreur": "Ville introuvable"}
    return {
        "ville": ville,
        "chiffre_affaires": float(data["ca"].sum()),
        "quantite": int(data["quantite"].sum()),
        "devise": "MAD",
    }


@mcp.tool()
def classement(
    dimension: Literal["ville", "produit"],
    critere: Literal["ca", "quantite"],
) -> dict:
    """Classe les villes ou les produits selon le CA ou la quantite."""
    valeurs = df.groupby(dimension)[critere].sum().sort_values(ascending=False)
    return {
        "dimension": dimension,
        "critere": critere,
        "classement": {k: float(v) for k, v in valeurs.items()},
    }


@mcp.tool()
def verifier_indicateur(
    valeur: float,
    indicateur: Literal["ca", "quantite"],
    dimension: Literal["global", "ville", "produit"] = "global",
    nom: str = "",
) -> dict:
    """Verifie une valeur commerciale annoncee par rapport au CSV."""
    data = df
    if dimension != "global":
        data = df[df[dimension].str.lower() == nom.strip().lower()]
        if data.empty:
            return {"valide": False, "erreur": "Donnees introuvables"}
    reference = float(data[indicateur].sum())
    return {
        "valeur_annoncee": valeur,
        "valeur_reference": reference,
        "indicateur": indicateur,
        "dimension": dimension,
        "nom": nom,
        "valide": math.isclose(valeur, reference, rel_tol=0, abs_tol=0.01),
    }


# Extension 1
@mcp.tool()
def contribution_ville(ville: str) -> dict:
    """Calcule la contribution d'une ville au chiffre d'affaires global."""
    data = df[df["ville"].str.lower() == ville.strip().lower()]
    if data.empty:
        return {"erreur": "Ville introuvable"}
    total = float(df["ca"].sum())
    if total == 0:
        return {"erreur": "CA global nul"}
    return {
        "ville": ville,
        "contribution": round(float(data["ca"].sum()) / total * 100, 2),
        "unite": "%",
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
