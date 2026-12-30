from html import escape as esc
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import HTMLResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
import schemas
import auth
from seed import seed_if_empty
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Create all tables
models.Base.metadata.create_all(bind=engine)
seed_if_empty()  # fills demo data when the database is empty

app = FastAPI(
    title="Cloud Resource Log API",
    description="Track simulated cloud deployments — CPU, RAM, cost and uptime with live charts",
    version="1.0.0"
)

# ── Dependency ────────────────────────────────────────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── ROOT ──────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "message": "Welcome to the Cloud Resource Log API",
        "developer": "Kelechukwu Innocent Ede",
        "endpoints": ["/instances", "/dashboard", "/docs"]
    }


# ── AUTH ROUTES ───────────────────────────────────────
@app.post("/auth/register")
def register(admin: schemas.AdminRegister, db: Session = Depends(get_db)):
    existing = db.query(models.Admin).filter(
        models.Admin.username == admin.username
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Username already registered"
        )
    new_admin = models.Admin(
        username=admin.username,
        email=admin.email,
        password=auth.hash_password(admin.password)
    )
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return {
        "message": f"Admin account created for {admin.username}",
        "username": admin.username
    }


@app.post("/auth/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    admin = db.query(models.Admin).filter(
        models.Admin.username == form_data.username
    ).first()
    if not admin or not auth.verify_password(
        form_data.password, admin.password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    access_token = auth.create_access_token(
        data={"sub": admin.username}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": admin.username,
        "message": "Login successful"
    }


# ── INSTANCE ROUTES ───────────────────────────────────
@app.get("/instances")
def get_instances(db: Session = Depends(get_db)):
    instances = db.query(models.Instance).all()
    return [
        {
            "id": i.id,
            "name": i.name,
            "type": i.type,
            "region": i.region,
            "cpu": i.cpu,
            "ram_gb": i.ram_gb,
            "cost_per_hr": i.cost_per_hr,
            "status": i.status,
            "uptime_hrs": i.uptime_hrs,
            "total_cost": round(i.cost_per_hr * i.uptime_hrs, 2)
        }
        for i in instances
    ]


@app.get("/instances/{instance_id}")
def get_instance(instance_id: int, db: Session = Depends(get_db)):
    instance = db.query(models.Instance).filter(
        models.Instance.id == instance_id
    ).first()
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    return {
        "id": instance.id,
        "name": instance.name,
        "type": instance.type,
        "region": instance.region,
        "cpu": instance.cpu,
        "ram_gb": instance.ram_gb,
        "cost_per_hr": instance.cost_per_hr,
        "status": instance.status,
        "uptime_hrs": instance.uptime_hrs,
        "total_cost": round(instance.cost_per_hr * instance.uptime_hrs, 2)
    }


@app.post("/instances")
def create_instance(
    instance: schemas.InstanceCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(auth.verify_token)
):
    new_instance = models.Instance(
        name=instance.name,
        type=instance.type,
        region=instance.region,
        cpu=instance.cpu,
        ram_gb=instance.ram_gb,
        cost_per_hr=instance.cost_per_hr,
        status=instance.status,
        uptime_hrs=instance.uptime_hrs
    )
    db.add(new_instance)
    db.commit()
    db.refresh(new_instance)
    return new_instance


@app.put("/instances/{instance_id}")
def update_instance(
    instance_id: int,
    updates: schemas.InstanceUpdate,
    db: Session = Depends(get_db),
    current_user: str = Depends(auth.verify_token)
):
    instance = db.query(models.Instance).filter(
        models.Instance.id == instance_id
    ).first()
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    if updates.name is not None:
        instance.name = updates.name
    if updates.type is not None:
        instance.type = updates.type
    if updates.region is not None:
        instance.region = updates.region
    if updates.cpu is not None:
        instance.cpu = updates.cpu
    if updates.ram_gb is not None:
        instance.ram_gb = updates.ram_gb
    if updates.cost_per_hr is not None:
        instance.cost_per_hr = updates.cost_per_hr
    if updates.status is not None:
        instance.status = updates.status
    if updates.uptime_hrs is not None:
        instance.uptime_hrs = updates.uptime_hrs
    db.commit()
    db.refresh(instance)
    return instance


@app.delete("/instances/{instance_id}")
def delete_instance(
    instance_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(auth.verify_token)
):
    instance = db.query(models.Instance).filter(
        models.Instance.id == instance_id
    ).first()
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    db.delete(instance)
    db.commit()
    return {"message": f"Instance '{instance.name}' terminated successfully"}


# ── DASHBOARD ROUTE ───────────────────────────────────
@app.get("/dashboard", response_class=HTMLResponse)
def get_dashboard(db: Session = Depends(get_db)):
    instances = db.query(models.Instance).all()

    names      = [i.name for i in instances]
    cpu_vals   = [i.cpu for i in instances]
    ram_vals   = [i.ram_gb for i in instances]
    costs      = [round(i.cost_per_hr * i.uptime_hrs, 2) for i in instances]
    uptime     = [i.uptime_hrs for i in instances]
    statuses   = [i.status for i in instances]
    regions    = [i.region for i in instances]

    status_colors = [
        "#2ecc71" if s == "running"
        else "#e74c3c" if s == "terminated"
        else "#f39c12"
        for s in statuses
    ]

    # Build 4-panel dashboard
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            "CPU Allocation (vCPUs)",
            "RAM Allocation (GB)",
            "Total Cost by Instance (CAD)",
            "Uptime Hours"
        ]
    )

    # Chart 1 — CPU bar chart
    fig.add_trace(
        go.Bar(
            x=names, y=cpu_vals,
            marker_color=status_colors,
            name="CPU"
        ),
        row=1, col=1
    )

    # Chart 2 — RAM bar chart
    fig.add_trace(
        go.Bar(
            x=names, y=ram_vals,
            marker_color="#3498db",
            name="RAM"
        ),
        row=1, col=2
    )

    # Chart 3 — Cost bar chart
    fig.add_trace(
        go.Bar(
            x=names, y=costs,
            marker_color="#9b59b6",
            name="Cost"
        ),
        row=2, col=1
    )

    # Chart 4 — Uptime line chart
    fig.add_trace(
        go.Scatter(
            x=names, y=uptime,
            mode="lines+markers",
            marker=dict(size=8, color="#e67e22"),
            line=dict(color="#e67e22", width=2),
            name="Uptime"
        ),
        row=2, col=2
    )

    fig.update_layout(
        title=dict(
            text="☁️ Cloud Resource Dashboard — Kelechukwu Ede",
            font=dict(size=20)
        ),
        height=700,
        showlegend=False,
        paper_bgcolor="#f8f9fa",
        plot_bgcolor="#ffffff"
    )

    chart_html = fig.to_html(full_html=False, include_plotlyjs="cdn")

    # Summary statistics
    total_cost    = sum(costs)
    running_count = sum(1 for s in statuses if s == "running")
    total_cpu     = sum(cpu_vals)
    total_ram     = sum(ram_vals)

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Cloud Resource Dashboard</title>
        <style>
            * {{ box-sizing: border-box; margin: 0; padding: 0; }}
            body {{
                font-family: 'Segoe UI', sans-serif;
                background: #f0f2f5;
                color: #2c3e50;
            }}
            header {{
                background: linear-gradient(135deg, #2c3e50, #3498db);
                color: white;
                padding: 2rem;
                text-align: center;
            }}
            header h1 {{ font-size: 1.8rem; margin-bottom: 0.5rem; }}
            header p {{ opacity: 0.85; font-size: 0.95rem; }}
            .stats {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
                gap: 1rem;
                padding: 1.5rem 2rem;
                max-width: 1100px;
                margin: 0 auto;
            }}
            .stat-card {{
                background: white;
                border-radius: 10px;
                padding: 1.2rem;
                text-align: center;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            }}
            .stat-num {{
                font-size: 2rem;
                font-weight: 700;
                color: #3498db;
            }}
            .stat-label {{
                font-size: 0.8rem;
                color: #7f8c8d;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                margin-top: 0.3rem;
            }}
            .chart-container {{
                max-width: 1100px;
                margin: 0 auto 2rem;
                padding: 0 2rem;
                background: white;
                border-radius: 12px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            }}
            .table-container {{
                max-width: 1100px;
                margin: 0 auto 2rem;
                padding: 1.5rem 2rem;
                background: white;
                border-radius: 12px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                font-size: 0.88rem;
            }}
            th {{
                background: #2c3e50;
                color: white;
                padding: 0.75rem 1rem;
                text-align: left;
            }}
            td {{ padding: 0.7rem 1rem; border-bottom: 1px solid #ecf0f1; }}
            tr:hover {{ background: #f8f9fa; }}
            .badge {{
                padding: 3px 10px;
                border-radius: 20px;
                font-size: 0.75rem;
                font-weight: 500;
            }}
            .running  {{ background: #d5f5e3; color: #1e8449; }}
            .stopped  {{ background: #fdebd0; color: #d35400; }}
            .terminated {{ background: #fadbd8; color: #c0392b; }}
            footer {{
                text-align: center;
                padding: 1.5rem;
                color: #95a5a6;
                font-size: 0.82rem;
            }}
            footer a {{ color: #3498db; text-decoration: none; }}
        </style>
    </head>
    <body>
        <header>
            <h1>☁️ Cloud Resource Dashboard</h1>
            <p>Kelechukwu Innocent Ede — 
               <a href="https://kelechiede.dev" 
                  style="color:#74b9ff">kelechiede.dev</a> |
               <a href="/docs" 
                  style="color:#74b9ff">API Docs</a>
            </p>
        </header>

        <div class="stats">
            <div class="stat-card">
                <div class="stat-num">{len(instances)}</div>
                <div class="stat-label">Total Instances</div>
            </div>
            <div class="stat-card">
                <div class="stat-num">{running_count}</div>
                <div class="stat-label">Running</div>
            </div>
            <div class="stat-card">
                <div class="stat-num">{total_cpu}</div>
                <div class="stat-label">Total vCPUs</div>
            </div>
            <div class="stat-card">
                <div class="stat-num">{total_ram} GB</div>
                <div class="stat-label">Total RAM</div>
            </div>
            <div class="stat-card">
                <div class="stat-num">${total_cost}</div>
                <div class="stat-label">Total Cost (CAD)</div>
            </div>
        </div>

        <div class="chart-container">
            {chart_html}
        </div>

        <div class="table-container">
            <h2 style="margin-bottom:1rem; font-size:1.1rem;">
                Instance Details
            </h2>
            <table>
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Type</th>
                        <th>Region</th>
                        <th>CPU</th>
                        <th>RAM</th>
                        <th>$/hr</th>
                        <th>Uptime</th>
                        <th>Total Cost</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(f'''
                    <tr>
                        <td>{esc(str(i.name))}</td>
                        <td>{esc(str(i.type))}</td>
                        <td>{esc(str(i.region))}</td>
                        <td>{i.cpu} vCPU</td>
                        <td>{i.ram_gb} GB</td>
                        <td>${i.cost_per_hr}</td>
                        <td>{i.uptime_hrs} hrs</td>
                        <td>${round(i.cost_per_hr * i.uptime_hrs, 2)}</td>
                        <td>
                          <span class="badge {esc(str(i.status))}">{esc(str(i.status))}</span>
                        </td>
                    </tr>
                    ''' for i in instances)}
                </tbody>
            </table>
        </div>

        <footer>
            <p>
                Cloud Resource Log API —
                <a href="/docs">Swagger Docs</a> |
                <a href="/instances">JSON Data</a> |
                <a href="https://kelechiede.dev">Portfolio</a> |
                <a href="https://github.com/Kelechiede">GitHub</a>
            </p>
        </footer>
    </body>
    </html>
    """
    return HTMLResponse(content=html)