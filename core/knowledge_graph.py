# core/knowledge_graph.py
import tempfile
import os
import networkx as nx
from pyvis.network import Network
import pandas as pd
from core.text_utils import normalize_text


def build_graph(
    recommendations: pd.DataFrame,
    minat_raw: str,
    user_label: str = "Kamu",
    score_threshold: float = 0.0,
) -> nx.Graph:
    """
    Build a NetworkX graph from recommendation results and user interest.

    Nodes:
      - Mahasiswa (blue)
      - Keyword Minat (red)
      - Mata Kuliah (yellow, filtered by score_threshold)

    Edges:
      - Mahasiswa → Keyword  (label: "Minat")
      - Keyword → Matkul     (label: "Relevan", if keyword in course data_gabungan)
    """
    G = nx.Graph()

    # Node: Mahasiswa
    G.add_node(
        user_label,
        label=user_label,
        color="#4A90D9",
        size=35,
        title="Mahasiswa",
        node_type="mahasiswa",
    )

    # Nodes: Keywords from user interest
    minat_norm = normalize_text(minat_raw)
    keywords = [w for w in minat_norm.split() if len(w) > 2]

    for kw in keywords:
        G.add_node(
            f"kw:{kw}",
            label=kw,
            color="#E74C3C",
            size=18,
            title=f"Keyword: {kw}",
            node_type="keyword",
        )
        G.add_edge(user_label, f"kw:{kw}", label="Minat", color="#E74C3C")

    # Nodes: Mata Kuliah (filtered by score)
    filtered = recommendations[recommendations["final_score"] >= score_threshold]
    for _, row in filtered.iterrows():
        node_id = f"mk:{row['kode']}"
        status_color = {"WAJIB": "#2ECC71", "PEMINATAN": "#3498DB", "PILIHAN": "#F39C12"}.get(
            row.get("status", "PILIHAN"), "#F39C12"
        )
        G.add_node(
            node_id,
            label=row["nama_matkul"],
            color=status_color,
            size=22,
            title=f"{row['kode']} | {row.get('jadwal_full', '')} | Score: {row['final_score']:.2f}",
            node_type="matkul",
        )
        # Edge: Keyword → Matkul if keyword appears in course text
        for kw in keywords:
            if kw in str(row.get("data_gabungan", "")).lower():
                G.add_edge(f"kw:{kw}", node_id, label="Relevan", color="#95A5A6")

    return G


def render_graph(G: nx.Graph, height: str = "600px") -> str:
    """Render NetworkX graph to pyvis HTML string."""
    net = Network(height=height, width="100%", bgcolor="#0E1117", font_color="white")
    net.from_nx(G)
    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "barnesHut": {
          "gravitationalConstant": -8000,
          "centralGravity": 0.3,
          "springLength": 120
        }
      },
      "edges": {
        "font": {"size": 10, "color": "#aaaaaa"},
        "smooth": {"type": "continuous"}
      },
      "nodes": {
        "font": {"size": 12}
      }
    }
    """)
    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
        net.save_graph(f.name)
        html_content = open(f.name, encoding="utf-8").read()
    os.unlink(f.name)
    return html_content
