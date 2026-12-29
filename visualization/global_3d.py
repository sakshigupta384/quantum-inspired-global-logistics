import plotly.graph_objects as go

PORTS = {
    "Shanghai": (31.2304, 121.4737),
    "Singapore": (1.3521, 103.8198),
    "Rotterdam": (51.9244, 4.4777),
    "Los Angeles": (34.0522, -118.2437),
    "New York": (40.7128, -74.0060),
    "Dubai": (25.2048, 55.2708),
    "Mumbai": (19.0760, 72.8777),
    "Durban": (-29.8587, 31.0218),
    "Santos": (-23.9608, -46.3331),
    "Sydney": (-33.8688, 151.2093),
    "Tokyo": (35.6762, 139.6503),
    "Busan": (35.1796, 129.0756),
    "Hong Kong": (22.3193, 114.1694),
    "Felixstowe": (51.9630, 1.3511),
    "Cape Town": (-33.9249, 18.4241),
}

ROUTES = [
    ("Shanghai", "Hong Kong"),
    ("Shanghai", "Tokyo"),
    ("Shanghai", "Busan"),
    ("Hong Kong", "Singapore"),
    ("Singapore", "Mumbai"),
    ("Singapore", "Sydney"),
    ("Mumbai", "Dubai"),
    ("Dubai", "Rotterdam"),
    ("Rotterdam", "Felixstowe"),
    ("Rotterdam", "New York"),
    ("Felixstowe", "New York"),
    ("New York", "Los Angeles"),
    ("Los Angeles", "Tokyo"),
    ("Los Angeles", "Sydney"),
    ("Dubai", "Durban"),
    ("Durban", "Cape Town"),
    ("Cape Town", "Santos"),
    ("Santos", "New York"),
]


def create_global_3d(selected_route=None):

    fig = go.Figure()

    # All shipping connections
    for start, end in ROUTES:

        lat1, lon1 = PORTS[start]
        lat2, lon2 = PORTS[end]

        fig.add_trace(
            go.Scattergeo(
                lon=[lon1, lon2],
                lat=[lat1, lat2],
                mode="lines",
                line=dict(
                    width=1,
                    color="rgba(100,150,200,0.45)",
                ),
                hoverinfo="text",
                text=[f"{start} to {end}"] * 2,
                showlegend=False,
            )
        )

    # Highlight selected route
    if selected_route:

        valid_route = [
            port for port in selected_route if port in PORTS
        ]

        if len(valid_route) >= 2:

            fig.add_trace(
                go.Scattergeo(
                    lon=[PORTS[p][1] for p in valid_route],
                    lat=[PORTS[p][0] for p in valid_route],
                    mode="lines+markers",
                    line=dict(width=4, color="#00FF99"),
                    marker=dict(size=8, color="#00FF99"),
                    name="Optimized Route",
                    text=valid_route,
                    hovertemplate="%{text}<extra></extra>",
                )
            )

    # Port markers
    fig.add_trace(
        go.Scattergeo(
            lon=[v[1] for v in PORTS.values()],
            lat=[v[0] for v in PORTS.values()],
            text=list(PORTS.keys()),
            mode="markers+text",
            textposition="top center",
            marker=dict(
                size=8,
                color="#FFB000",
                line=dict(width=1, color="white"),
            ),
            name="Global Ports",
            hovertemplate="<b>%{text}</b><extra></extra>",
        )
    )

    fig.update_layout(
        title=dict(
            text="3D Global Logistics Network",
            x=0.5,
            font=dict(size=22),
        ),
        geo=dict(
            projection_type="orthographic",
            showland=True,
            landcolor="#263746",
            showocean=True,
            oceancolor="#071B2C",
            showcoastlines=True,
            coastlinecolor="#8095A8",
            showcountries=True,
            countrycolor="#526779",
            bgcolor="#07111D",
        ),
        paper_bgcolor="#07111D",
        font=dict(color="white"),
        height=700,
        margin=dict(l=10, r=10, t=70, b=10),
    )

    return fig


if __name__ == "__main__":

    demo_route = [
        "Singapore",
        "Mumbai",
        "Dubai",
        "Rotterdam",
    ]

    create_global_3d(demo_route).show()
