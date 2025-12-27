import osmnx as ox
import networkx as nx
import folium
from folium import plugins

# --- 1. DONNÉES GÉOGRAPHIQUES (KINSHASA) ---
# Coordonnées approximatives des noeuds du graphe
etapes = {
    "Rond-point Victoire": (-4.3318, 15.3134),        # Noeud Départ
    "Rond-point Kimpwanza": (-4.3275, 15.3115),
    "Enseignement (Stade)": (-4.3220, 15.3090),
    "24 Novembre (Kasa-Vubu)": (-4.3165, 15.3060),
    "Grand Marché (Zando)": (-4.3090, 15.3065),
    "Gare Centrale": (-4.3015, 15.3085)               # Noeud Fin
}

ordre = list(etapes.keys())

def generer_graphe_sur_carte():
    print("1. Téléchargement des données OpenStreetMap pour Kinshasa...")
    # On télécharge le réseau autour du centre du trajet (rayon 4km)
    center = (-4.3165, 15.3060)
    G = ox.graph_from_point(center, dist=4000, network_type='drive')
    
    # Ajout des temps de trajet pour le calcul d'itinéraire
    G = ox.add_edge_speeds(G)
    G = ox.add_edge_travel_times(G)

    print("2. Calcul des arêtes (trajets) entre les nœuds...")
    
    # Création de la carte de base
    m = folium.Map(location=center, zoom_start=14, tiles="cartodbpositron")

    # Liste pour stocker toutes les coordonnées du chemin complet pour les flèches
    full_path_coords = []

    # Boucle pour relier chaque nœud au suivant (Arrêt A -> Arrêt B)
    for i in range(len(ordre) - 1):
        nom_depart = ordre[i]
        nom_arrivee = ordre[i+1]
        
        coords_depart = etapes[nom_depart]
        coords_arrivee = etapes[nom_arrivee]

        # Trouver les nœuds du réseau routier les plus proches (Snapping)
        node_start = ox.distance.nearest_nodes(G, X=coords_depart[1], Y=coords_depart[0])
        node_end = ox.distance.nearest_nodes(G, X=coords_arrivee[1], Y=coords_arrivee[0])

        try:
            # Calcul du plus court chemin (Dijkstra pondéré par la longueur)
            path_nodes = nx.shortest_path(G, node_start, node_end, weight='length')
            
            # Extraction des coordonnées lat/lon pour ce segment
            segment_coords = []
            for node_id in path_nodes:
                point = G.nodes[node_id]
                segment_coords.append([point['y'], point['x']])
            
            # Ajouter ce segment à la liste complète
            full_path_coords.extend(segment_coords)
            
            # Tracer l'ARÊTE (Ligne bleue) sur la carte
            folium.PolyLine(
                locations=segment_coords,
                color="blue",
                weight=5,
                opacity=0.8,
                tooltip=f"Arête: {nom_depart} -> {nom_arrivee}"
            ).add_to(m)

        except nx.NetworkXNoPath:
            print(f"Erreur: Impossible de relier {nom_depart} à {nom_arrivee}")

    # --- 3. DESSIN DES ÉLÉMENTS DU GRAPHE ---

    # A. AJOUT DE L'ORIENTATION (Flèches sur la ligne)
    # On utilise un plugin Folium pour dessiner des flèches le long du trajet
    plugins.PolyLineTextPath(
        folium.PolyLine(full_path_coords, color="none"), # Ligne invisible servant de guide
        "  ►  ",  # Symbole de flèche
        repeat=True,
        offset=7,
        attributes={'fill': 'black', 'font-weight': 'bold', 'font-size': '18'}
    ).add_to(m)

    # B. DESSIN DES NOEUDS (Cercles/Marqueurs)
    for index, nom in enumerate(ordre):
        lat, lon = etapes[nom]
        
        # Style spécifique selon si c'est Début, Fin ou Intermédiaire
        if index == 0:
            color = "green"
            radius = 10
            popup_txt = f"ÉTAT INITIAL: {nom}"
        elif index == len(ordre) - 1:
            color = "red"
            radius = 10
            popup_txt = f"ÉTAT FINAL: {nom}"
        else:
            color = "blue"
            radius = 6
            popup_txt = f"Noeud: {nom}"

        # On dessine un Cercle (Noeud du graphe)
        folium.CircleMarker(
            location=[lat, lon],
            radius=radius,
            color="black",      # Bordure
            weight=2,
            fill=True,
            fill_color=color,   # Intérieur
            fill_opacity=1,
            popup=popup_txt,
            tooltip=nom
        ).add_to(m)

    # Sauvegarde
    filename = "graphe_victoire_gare_osm.html"
    m.save(filename)
    print(f"\nSuccès ! Le graphe sur carte a été généré : {filename}")
    print("Ouvrez ce fichier dans votre navigateur pour voir le résultat.")

if __name__ == "__main__":
    generer_graphe_sur_carte()