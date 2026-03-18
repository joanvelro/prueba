import matplotlib.pyplot as plt
import networkx as nx


def dibujar_grafo_estratificado(
    grafo,
    grupos,          # diccionario: nombre_grupo -> lista de nodos
    alturas,         # diccionario: nombre_grupo -> altura vertical
    formas=None,     # diccionario: nombre_grupo -> 'circle' o 'square'
    orden_horizontal=None,  # diccionario: nombre_grupo -> lista de nodos en el orden deseado
    figsize=(10,5),
    nodo_color="lightblue",
    edge_alpha=0.5,
    spacing=1.5       # espacio horizontal entre grupos en la misma capa
):
    """
    Dibuja un grafo estratificado por capas con control de forma y orden horizontal.
    Soporta múltiples grupos en la misma altura sin solaparse.
    """
    G = nx.Graph(grafo)
    pos = {}

    if formas is None:
        formas = {g: 'circle' for g in grupos}

    # Si no hay orden horizontal, usar orden natural
    if orden_horizontal is None:
        orden_horizontal = {g: grupos[g] for g in grupos}

    # Agrupar los grupos por altura
    alturas_unicas = {}
    for grupo, h in alturas.items():
        alturas_unicas.setdefault(h, []).append(grupo)

    # Asignar posiciones
    for h, grupos_en_capa in alturas_unicas.items():
        x_offset = 0
        for grupo in grupos_en_capa:
            nodos = orden_horizontal.get(grupo, grupos[grupo])
            for i, n in enumerate(nodos):
                pos[n] = (x_offset + i, h)
            x_offset += len(nodos)  # dejar espacio entre grupos + spacing

    # Dibujar
    fig, ax = plt.subplots(figsize=figsize)
    for grupo, nodos in grupos.items():
        shape = formas.get(grupo, 'circle')
        nx.draw_networkx_nodes(
            G, pos, nodelist=nodos, ax=ax,
            node_shape='s' if shape=='square' else 'o',
            node_color=nodo_color,
            node_size=900
        )

    nx.draw_networkx_labels(G, pos, ax=ax, font_size=9)
    nx.draw_networkx_edges(G, pos, ax=ax, alpha=edge_alpha)

    # Ajustar límites
    ax.set_xlim(-1, max(x for x, _ in pos.values()) + 1)
    ax.set_ylim(-0.5, max(alturas.values()) + 0.5)
    ax.axis("off")
    plt.show()