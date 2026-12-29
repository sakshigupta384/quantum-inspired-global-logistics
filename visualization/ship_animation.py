import plotly.graph_objects as go

from visualization.global_3d import PORTS, ROUTES


def create_ship_animation(route, frames_per_leg=30):

    if not route or len(route) < 2:
        raise ValueError("Route must contain at least two ports.")

    for port in route:
        if port not in PORTS:
            raise ValueError(f"Unknown port: {port}")

    if frames_per_leg < 2:
        raise ValueError("frames_per_leg must be at least 2.")

    # ----------------------------------------------
    # GENERATE SHIP POSITIONS FIRST
    # ----------------------------------------------

    positions = []

    for leg in range(len(route) - 1):

        start_port = route[leg]
        end_port = route[leg + 1]

        start_lat, start_lon = PORTS[start_port]
        end_lat, end_lon = PORTS[end_port]

        for step in range(frames_per_leg + 1):

            fraction = step / frames_per_leg

            current_lat = (
                start_lat + (end_lat - start_lat) * fraction
            )

            current_lon = (
                start_lon + (end_lon - start_lon) * fraction
            )

            positions.append({
                "lat": current_lat,
                "lon": current_lon,
                "from": start_port,
                "to": end_port,
                "progress": (
                    (leg + fraction) / (len(route) - 1)
                ) * 100,
            })

    fig = go.Figure()

    # ----------------------------------------------
    # BACKGROUND SHIPPING NETWORK
    # ----------------------------------------------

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
                    color="rgba(100,150,200,0.35)",
                ),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    # ----------------------------------------------
    # GREEN ROUTE USING EXACT SHIP COORDINATES
    # ----------------------------------------------

    fig.add_trace(
        go.Scattergeo(
            lon=[p["lon"] for p in positions],
            lat=[p["lat"] for p in positions],
            mode="lines",
            line=dict(
                width=4,
                color="#00FF99",
            ),
            name="Selected Route",
            hoverinfo="skip",
        )
    )

    # ----------------------------------------------
    # ALL PORTS
    # ----------------------------------------------

    fig.add_trace(
        go.Scattergeo(
            lon=[v[1] for v in PORTS.values()],
            lat=[v[0] for v in PORTS.values()],
            text=list(PORTS.keys()),
            mode="markers+text",
            textposition="top center",
            marker=dict(
                size=7,
                color="#FFB000",
                line=dict(width=1, color="white"),
            ),
            name="Global Ports",
            hovertemplate="<b>%{text}</b><extra></extra>",
        )
    )

    # ----------------------------------------------
    # INITIAL SHIP MARKER
    # ----------------------------------------------

    first = positions[0]

    ship_trace_index = len(fig.data)

    fig.add_trace(
        go.Scattergeo(
            lon=[first["lon"]],
            lat=[first["lat"]],
            mode="markers",
            marker=dict(
                size=17,
                color="#FF3333",
                symbol="circle",
                line=dict(width=2, color="white"),
            ),
            name="Moving Ship",
            text=[
                f"From: {first['from']}<br>"
                f"Next: {first['to']}<br>"
                f"Progress: {first['progress']:.1f}%"
            ],
            hovertemplate="%{text}<extra></extra>",
        )
    )

    # ----------------------------------------------
    # ANIMATION FRAMES
    # ----------------------------------------------

    frames = []
    slider_steps = []

    for index, position in enumerate(positions):

        ship = go.Scattergeo(
            lon=[position["lon"]],
            lat=[position["lat"]],
            mode="markers",
            marker=dict(
                size=17,
                color="#FF3333",
                symbol="circle",
                line=dict(width=2, color="white"),
            ),
            text=[
                f"From: {position['from']}<br>"
                f"Next: {position['to']}<br>"
                f"Progress: {position['progress']:.1f}%"
            ],
            hovertemplate="%{text}<extra></extra>",
        )

        frames.append(
            go.Frame(
                name=str(index),
                data=[ship],
                traces=[ship_trace_index],
            )
        )

        slider_steps.append({
            "args": [
                [str(index)],
                {
                    "frame": {
                        "duration": 0,
                        "redraw": True,
                    },
                    "mode": "immediate",
                    "transition": {"duration": 0},
                },
            ],
            "label": f"{position['progress']:.0f}%",
            "method": "animate",
        })

    fig.frames = frames

    # ----------------------------------------------
    # GLOBE AND ANIMATION CONTROLS
    # ----------------------------------------------

    fig.update_layout(
        title=dict(
            text="Animated Global Ship Tracking",
            x=0.5,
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
        height=750,
        margin=dict(l=10, r=10, t=80, b=60),
        updatemenus=[
            {
                "type": "buttons",
                "showactive": False,
                "x": 0.05,
                "y": 0,
                "buttons": [
                    {
                        "label": "▶ Play",
                        "method": "animate",
                        "args": [
                            None,
                            {
                                "frame": {
                                    "duration": 100,
                                    "redraw": True,
                                },
                                "fromcurrent": True,
                                "transition": {"duration": 0},
                            },
                        ],
                    },
                    {
                        "label": "⏸ Pause",
                        "method": "animate",
                        "args": [
                            [None],
                            {
                                "frame": {
                                    "duration": 0,
                                    "redraw": False,
                                },
                                "mode": "immediate",
                                "transition": {"duration": 0},
                            },
                        ],
                    },
                ],
            }
        ],
        sliders=[
            {
                "active": 0,
                "steps": slider_steps,
                "x": 0.20,
                "len": 0.75,
                "y": 0,
                "currentvalue": {
                    "prefix": "Journey Progress: ",
                    "visible": True,
                },
            }
        ],
    )

    return fig


if __name__ == "__main__":

    demo_route = [
        "Singapore",
        "Mumbai",
        "Dubai",
        "Rotterdam",
    ]

    create_ship_animation(demo_route).show()
